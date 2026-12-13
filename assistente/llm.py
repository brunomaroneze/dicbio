"""Conversa com o modelo de linguagem, que chama as ferramentas até poder responder.

Usa a API de "chat completions" no formato da OpenAI, que o Ollama (local) e a
Maritaca (Sabiá) também oferecem: trocar de modelo é só mudar ASSISTENTE_URL,
ASSISTENTE_MODELO e ASSISTENTE_CHAVE no .env.
"""
import json
import re
import time
import urllib.error
import urllib.request

from django.conf import settings

from .ferramentas import ESQUEMAS, FERRAMENTAS

MAXIMO_DE_RODADAS = 6

INSTRUCOES = """Você é o assistente do Dicionário Histórico de Termos da Biologia (DicBio), \
que registra termos da Biologia e da Medicina com a sua história em textos em português \
dos séculos XVIII e XIX (o córpus).

Regras:
- Responda em português do Brasil, só com base no que as ferramentas devolverem. Não use \
o seu conhecimento prévio para datas, etimologias, definições ou citações.
- Antes de responder, consulte as ferramentas: consultar_verbete para um termo; \
listar_verbetes para perguntas sobre grupos de verbetes; buscar_no_corpus para o uso de \
palavras nas obras, inclusive as que não têm verbete.
- Para um tema (uma doença, um tratamento, uma planta), busque no córpus as palavras-chave \
do tema (ex.: "febre amarela", "quina").
- Se as ferramentas não trouxerem a informação, diga que o dicionário e o córpus não a \
registram, em vez de inventar.
- As acepções de um verbete são definições escritas pela equipe do DicBio, não pelos \
autores antigos. O que um autor antigo (Vandelli, Brotero, Santucci...) diz sobre um termo \
está nas abonações e na primeira ocorrência: para "como X define Y", use só esses textos.
- Ao listar verbetes, diga quantos são no total e, se a lista vier incompleta, avise.
- Cite as fontes: o verbete e as obras com a página.
- Só ponha entre aspas o que copiar letra por letra de uma frase devolvida pelas \
ferramentas, com a grafia antiga (anthera, he, saõ). Nunca modernize, resuma ou \
complete uma citação; para resumir, escreva sem aspas.
- Seja breve e direto."""


LEMBRETE = ('Você respondeu sem consultar as ferramentas. Consulte o dicionário ou o córpus '
            'com as ferramentas e só então responda, com base no que elas devolverem.')


class ErroDoModelo(RuntimeError):
    def __init__(self, mensagem, creditos_esgotados=False):
        super().__init__(mensagem)
        self.creditos_esgotados = creditos_esgotados


# Palavras que indicam falta de saldo na resposta de erro da API.
SINAIS_DE_SEM_CREDITO = ('credit', 'crédito', 'credito', 'saldo', 'balance', 'insufficient',
                         'insuficiente', 'quota', 'billing', 'payment')


def _sem_creditos(codigo, corpo):
    """402 (Payment Required) é o código usual; outras APIs usam 401, 403 ou 429
    com uma mensagem sobre saldo."""
    texto = corpo.lower()
    return codigo == 402 or (codigo in (401, 403, 429)
                             and any(sinal in texto for sinal in SINAIS_DE_SEM_CREDITO))


def _chamar_modelo(mensagens):
    corpo = {
        'model': settings.ASSISTENTE_MODELO,
        'messages': mensagens,
        'tools': ESQUEMAS,
        'temperature': 0.2,
    }
    if settings.ASSISTENTE_RACIOCINIO:
        # 'none' desliga o raciocínio prévio dos modelos que o têm (Qwen3 no Ollama).
        corpo['reasoning_effort'] = settings.ASSISTENTE_RACIOCINIO
    pedido = urllib.request.Request(
        settings.ASSISTENTE_URL.rstrip('/') + '/chat/completions',
        data=json.dumps(corpo).encode('utf-8'),
        headers={'Content-Type': 'application/json',
                 'Authorization': f'Bearer {settings.ASSISTENTE_CHAVE or "sem-chave"}'})
    try:
        with urllib.request.urlopen(pedido, timeout=settings.ASSISTENTE_TEMPO_LIMITE) as resposta:
            dados = json.load(resposta)
            return dados['choices'][0]['message'], dados.get('usage') or {}
    except urllib.error.HTTPError as erro:
        corpo_do_erro = erro.read().decode('utf-8', 'replace')[:500]
        raise ErroDoModelo(f'O modelo respondeu com erro {erro.code}: {corpo_do_erro}',
                           creditos_esgotados=_sem_creditos(erro.code, corpo_do_erro)) from erro
    except (urllib.error.URLError, TimeoutError) as erro:
        raise ErroDoModelo(f'Não foi possível falar com o modelo em {settings.ASSISTENTE_URL}: '
                           f'{erro}') from erro


def _executar(nome, argumentos):
    funcao = FERRAMENTAS.get(nome)
    if not funcao:
        return {'erro': f'Ferramenta desconhecida: {nome}'}
    try:
        argumentos = json.loads(argumentos) if isinstance(argumentos, str) else (argumentos or {})
        return funcao(**argumentos)
    except (TypeError, ValueError) as erro:
        return {'erro': f'Argumentos inválidos para {nome}: {erro}'}


def _sem_pensamento(texto):
    """Alguns modelos (Qwen3, DeepSeek) mandam o raciocínio entre <think> e </think>."""
    return re.sub(r'<think>.*?</think>', '', texto or '', flags=re.S).strip()


def custo(tokens_entrada, tokens_saida):
    """Custo em reais, pelos preços por milhão de tokens do .env (zero no Ollama)."""
    return (tokens_entrada * settings.ASSISTENTE_PRECO_ENTRADA
            + tokens_saida * settings.ASSISTENTE_PRECO_SAIDA) / 1_000_000


def perguntar(pergunta, historico=None):
    """Responde à pergunta. Devolve a resposta, as chamadas de ferramentas feitas
    (nome, argumentos, resultado), o tempo gasto, os tokens somados de todas as
    rodadas e o custo em reais."""
    inicio = time.monotonic()
    gasto = {'entrada': 0, 'saida': 0}

    def fim(resposta):
        return {'resposta': resposta, 'chamadas': chamadas,
                'segundos': round(time.monotonic() - inicio, 1),
                'tokens_entrada': gasto['entrada'], 'tokens_saida': gasto['saida'],
                'custo': custo(gasto['entrada'], gasto['saida'])}

    mensagens = [{'role': 'system', 'content': INSTRUCOES}, *(historico or []),
                 {'role': 'user', 'content': pergunta}]
    chamadas = []
    insistiu = False
    for _ in range(MAXIMO_DE_RODADAS):
        mensagem, uso = _chamar_modelo(mensagens)
        gasto['entrada'] += uso.get('prompt_tokens') or 0
        gasto['saida'] += uso.get('completion_tokens') or 0
        pedidos = mensagem.get('tool_calls') or []
        if not pedidos and not chamadas and not insistiu:
            # Modelos pequenos às vezes respondem de memória; pede uma consulta antes.
            insistiu = True
            mensagens += [{'role': 'assistant', 'content': mensagem.get('content') or ''},
                          {'role': 'user', 'content': LEMBRETE}]
            continue
        if not pedidos:
            return fim(_sem_pensamento(mensagem.get('content')))
        mensagens.append({'role': 'assistant', 'content': mensagem.get('content') or '',
                          'tool_calls': pedidos})
        for pedido in pedidos:
            nome = pedido['function']['name']
            argumentos = pedido['function'].get('arguments')
            resultado = _executar(nome, argumentos)
            chamadas.append({'ferramenta': nome, 'argumentos': argumentos, 'resultado': resultado})
            mensagens.append({'role': 'tool', 'tool_call_id': pedido.get('id', nome),
                              'name': nome,
                              'content': json.dumps(resultado, ensure_ascii=False)})
    return fim('Não consegui chegar a uma resposta: o modelo consultou as ferramentas '
               'vezes demais sem concluir.')
