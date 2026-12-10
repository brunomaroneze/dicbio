"""Busca no córpus: normalização do texto e tradução da expressão de busca.

A busca não distingue maiúsculas nem acentos. Uma expressão é uma palavra ou uma
sequência de palavras (buscada como frase); * vale qualquer sequência de letras,
inclusive nenhuma, e ? vale uma letra: anatom*, *phis*, hu?. Na busca pela
grafia atual, cada palavra vale também pelas grafias antigas da tabela de
grafias (grafia.py).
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


def _escapar(c):
    """Escapa só os caracteres especiais das expressões regulares: o JavaScript, com
    a opção u, recusa escapes desnecessários como o \\- do re.escape."""
    return '\\' + c if c in '\\^$.|?*+()[]{}/' else c


def _escapar_palavra(palavra):
    return ''.join(_escapar(c) for c in palavra)


MAXIMO_DE_GRAFIAS = 300  # grafias antigas por palavra, numa busca pela grafia atual


def grafias_antigas(palavra):
    """Formas antigas, segundo a tabela de grafias, de uma palavra na grafia atual
    (sem acentos); com * ou ?, de todas as palavras atuais que casam com ela."""
    from .grafia import formas_antigas  # grafia importa este módulo
    tabela = formas_antigas()
    if '*' not in palavra and '?' not in palavra:
        return sorted(tabela.get(palavra, ()))
    modelo = re.compile(''.join(r'\w*' if c == '*' else r'\w' if c == '?' else _escapar(c)
                                for c in palavra))
    antigas = set()
    for atual, formas in tabela.items():
        if modelo.fullmatch(atual):
            antigas |= formas
    return sorted(antigas)[:MAXIMO_DE_GRAFIAS]


def _montar(palavras, letra, nao_letra, atual):
    def palavra(p):
        modelo = ''.join(f'{letra}*' if c == '*' else letra if c == '?' else _escapar(c)
                         for c in p)
        antigas = grafias_antigas(p) if atual else []
        return f"(?:{'|'.join([modelo] + [_escapar_palavra(a) for a in antigas])})" if antigas else modelo

    if atual:
        from .grafia import formas_antigas_de_expressoes
        compostas = formas_antigas_de_expressoes()
    else:
        compostas = {}
    separador = f'{nao_letra}+'
    total = len(palavras)

    @lru_cache(maxsize=None)
    def a_partir_de(i):
        """As palavras de i em diante; uma sequência delas que seja a forma atual de
        uma forma antiga junta (ainda que: aindaque) vale também por esta."""
        caminhos = [(palavra(palavras[i]), i + 1)]
        for fim in range(i + 2, total + 1):
            antigas = compostas.get(tuple(palavras[i:fim]))
            if antigas:
                caminhos.append((f"(?:{'|'.join(_escapar_palavra(a) for a in sorted(antigas))})", fim))
        partes = [inicio + (separador + a_partir_de(fim) if fim < total else '')
                  for inicio, fim in caminhos]
        return partes[0] if len(partes) == 1 else f"(?:{'|'.join(partes)})"

    return f'(?<!{letra}){a_partir_de(0)}(?!{letra})'


def expressao(consulta, atual=False):
    """Expressão regular (Python) para buscar em texto_busca. Com atual, cada
    palavra vale também pelas suas grafias antigas (amarela acha amarella)."""
    return _montar(_palavras(consulta), r'\w', r'\W', atual)


def expressao_js(consulta, atual=False):
    """A mesma expressão, para o JavaScript (com a opção u), que destaca o trecho na obra."""
    return _montar(_palavras(consulta), r'[\p{L}\p{N}_]', r'[^\p{L}\p{N}_]', atual)
