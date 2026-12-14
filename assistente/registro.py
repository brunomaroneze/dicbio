"""Registro das perguntas feitas pela página do assistente.

Cada pergunta vira uma linha JSON num arquivo (ASSISTENTE_REGISTRO). O arquivo
fica fora do repositório e, na VPS, fora das pastas de versão, que são recriadas
a cada implantação: por isso não se usa o banco do site. Sem ASSISTENTE_REGISTRO,
nada é gravado.
"""
import json
import logging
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


def registrar(testador, pergunta, resultado=None, erro=None):
    """Acrescenta uma linha ao registro. Das ferramentas guarda só o nome e os
    argumentos: os resultados podem ser refeitos com o comando perguntar."""
    caminho = arquivo_de_registro()
    if not caminho:
        return
    linha = {
        'data_hora': datetime.now().astimezone().isoformat(timespec='seconds'),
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
