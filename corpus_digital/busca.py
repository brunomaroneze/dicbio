"""Busca no córpus: normalização do texto e tradução da expressão de busca.

A busca não distingue maiúsculas nem acentos. Uma expressão é uma palavra ou uma
sequência de palavras (buscada como frase); * vale qualquer sequência de letras,
inclusive nenhuma, e ? vale uma letra: anatom*, *phis*, hu?.
"""
import re
import unicodedata
from functools import lru_cache

MINIMO_DE_LETRAS = 2


class ExpressaoInvalida(ValueError):
    pass


@lru_cache(maxsize=4096)
def _caractere(c):
    return unicodedata.normalize('NFD', c.lower())[0]


def normalizar(texto):
    """Minúsculas e sem acentos, caractere por caractere: o resultado tem o mesmo
    comprimento do texto, e as posições de um valem para o outro."""
    return ''.join(_caractere(c) for c in texto)


def _palavras(consulta):
    palavras = normalizar(consulta.replace('"', ' ').replace('“', ' ').replace('”', ' ')).split()
    letras = sum(1 for p in palavras for c in p if c not in '*?')
    if not palavras or letras < MINIMO_DE_LETRAS:
        raise ExpressaoInvalida(f'Digite ao menos {MINIMO_DE_LETRAS} letras.')
    return palavras


def _montar(palavras, letra, nao_letra):
    def palavra(p):
        return ''.join(f'{letra}*' if c == '*' else letra if c == '?' else re.escape(c)
                       for c in p)
    corpo = f'{nao_letra}+'.join(palavra(p) for p in palavras)
    return f'(?<!{letra}){corpo}(?!{letra})'


def expressao(consulta):
    """Expressão regular (Python) para buscar em texto_busca."""
    return _montar(_palavras(consulta), r'\w', r'\W')


def expressao_js(consulta):
    """A mesma expressão, para o JavaScript (com a opção u), que destaca o trecho na obra."""
    return _montar(_palavras(consulta), r'[\p{L}\p{N}_]', r'[^\p{L}\p{N}_]')
