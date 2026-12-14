"""Registro das perguntas feitas pela página do assistente.

Cada pergunta vira uma linha JSON num arquivo (ASSISTENTE_REGISTRO). O arquivo
fica fora do repositório e, na VPS, fora das pastas de versão, que são recriadas
a cada implantação: por isso não se usa o banco do site. Sem ASSISTENTE_REGISTRO,
nada é gravado.

Cada pergunta recebe um id. A avaliação que o testador dá à resposta entra como
outra linha (tipo "avaliacao"), com o id da pergunta: o arquivo só cresce, e
uma avaliação nova da mesma pergunta vale no lugar da anterior.
"""
import json
import logging
import uuid
from datetime import datetime
from pathlib import Path

from django.conf import settings

try:  # Linux (VPS): trava o arquivo, porque o gunicorn roda mais de um processo
    import fcntl
except ImportError:  # Windows
    fcntl = None

logger = logging.getLogger(__name__)


def arquivo_de_registro():
    caminho = settings.ASSISTENTE_REGISTRO
    return Path(caminho) if caminho else None


AVALIACOES = {'boa': 'Boa', 'ruim': 'Ruim'}
MAXIMO_DO_COMENTARIO = 1000


def _agora():
    return datetime.now().astimezone().isoformat(timespec='seconds')


def registrar(testador, pergunta, resultado=None, erro=None):
    """Acrescenta uma linha ao registro e devolve o id da pergunta. Das
    ferramentas guarda só o nome e os argumentos: os resultados podem ser
    refeitos com o comando perguntar."""
    id_pergunta = uuid.uuid4().hex[:12]
    linha = {
        'id': id_pergunta,
        'data_hora': _agora(),
        'testador': testador,
        'modelo': settings.ASSISTENTE_MODELO,
        'pergunta': pergunta,
    }
    if resultado:
        linha.update({
            'resposta': resultado['resposta'],
            'ferramentas': [{'ferramenta': c['ferramenta'], 'argumentos': c['argumentos']}
                            for c in resultado['chamadas']],
            'segundos': resultado['segundos'],
            'tokens_entrada': resultado['tokens_entrada'],
            'tokens_saida': resultado['tokens_saida'],
            'custo': round(resultado['custo'], 6),
        })
    if erro:
        linha['erro'] = erro
    _gravar(linha)
    return id_pergunta


def avaliar(testador, id_pergunta, avaliacao, comentario=''):
    """Registra a avaliação do testador (boa ou ruim) para uma pergunta."""
    _gravar({
        'tipo': 'avaliacao',
        'id_pergunta': id_pergunta,
        'data_hora': _agora(),
        'testador': testador,
        'avaliacao': avaliacao,
        'comentario': comentario,
    })


def _gravar(linha):
    caminho = arquivo_de_registro()
    if not caminho:
        return
    try:
        with open(caminho, 'a', encoding='utf-8') as arquivo:
            if fcntl:
                fcntl.flock(arquivo, fcntl.LOCK_EX)
            arquivo.write(json.dumps(linha, ensure_ascii=False) + '\n')
    except OSError:
        # Uma falha no registro não deve impedir o testador de ver a resposta.
        logger.exception('Não foi possível gravar o registro em %s', caminho)


def ler_registro(caminho=None):
    caminho = Path(caminho) if caminho else arquivo_de_registro()
    with open(caminho, encoding='utf-8') as arquivo:
        return [json.loads(linha) for linha in arquivo if linha.strip()]


def juntar_avaliacoes(linhas):
    """Devolve só as perguntas, cada uma com a última avaliação do testador
    (avaliacao_testador, comentario_testador), se houver."""
    avaliacoes = {}
    perguntas = []
    for linha in linhas:
        if linha.get('tipo') == 'avaliacao':
            avaliacoes[linha['id_pergunta']] = linha
        else:
            perguntas.append(dict(linha))
    for pergunta in perguntas:
        avaliacao = avaliacoes.get(pergunta.get('id'))
        if avaliacao:
            pergunta['avaliacao_testador'] = AVALIACOES.get(avaliacao['avaliacao'], avaliacao['avaliacao'])
            pergunta['comentario_testador'] = avaliacao.get('comentario', '')
    return perguntas
