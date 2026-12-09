"""Correspondência entre as grafias antigas do córpus e a grafia atual.

A tabela (data/grafia/formas.csv) liga cada forma antiga, sem acentos e em
minúsculas (como no índice da busca), à forma atual. É gerada pelo comando
gerar_tabela_grafia:

1. as formas do córpus que não existem no português atual recebem candidatas,
   produzidas por regras de modernização (ph > f, th > t, y > i...);
2. vale a candidata que existe no léxico do VERO, o corretor ortográfico do
   LibreOffice (pt_BR), com o menor número de regras aplicadas;
3. as linhas conferidas à mão (coluna conferida preenchida) e as exceções de
   EXCECOES nunca são substituídas.

A tabela não altera os XML: pode servir, depois, para gerar <choice><orig/><reg/>
ou @norm nas obras.
"""
import csv
import re
from functools import lru_cache
from itertools import combinations
from pathlib import Path

from django.conf import settings

from .busca import normalizar

CAMPOS = ['forma', 'atual', 'frequencia', 'metodo', 'conferida']

# Formas antigas que coincidem com palavras de hoje (hum é interjeição; dous está
# no VERO como arcaísmo) e que as regras, por isso, não alcançariam.
EXCECOES = {
    'hum': 'um', 'huma': 'uma', 'humas': 'umas', 'huns': 'uns',
    'dous': 'dois', 'cousa': 'coisa', 'cousas': 'coisas',
    'taobem': 'também',
}

# Regras de modernização: (nome, padrão, substituição), sobre a forma sem acentos,
# da mais segura à mais arriscada. Cada regra vale para todas as ocorrências na
# palavra, ou para nenhuma; testam-se as combinações das regras aplicáveis, e
# ganha a que usa menos regras e, no empate, as mais seguras.
REGRAS = [
    ('ph>f', r'ph', 'f'),
    ('th>t', r'th', 't'),
    ('rh>r', r'rh', 'r'),
    ('y>i', r'y', 'i'),
    ('dobradas', r'([bcdfglmnpt])\1', r'\1'),
    ('ct>t', r'ct', 't'),
    ('p mudo', r'p(?=[ct])', ''),
    ('mn>n', r'mn', 'n'),
    ('aes>ais', r'ae(?=s?$)', 'ai'),
    ('h medial', r'(?<=[aeiou])h(?=[aeiou])', ''),
    ('h inicial', r'^h', ''),
    ('ao>am', r'ao$', 'am'),
    ('am>ao', r'am$', 'ao'),
    ('eo>eu', r'eo(?=s?$)', 'eu'),
    ('io>iu', r'io$', 'iu'),
    ('ue>ui', r'ue$', 'ui'),
    ('ea>eia', r'ea(?=s?$)', 'eia'),
    ('ea>ia', r'ea', 'ia'),
    ('oens>oes', r'oens$', 'oes'),
    ('ee>e', r'ee', 'e'),
    ('oa>ua', r'oa', 'ua'),
    ('m>n', r'm(?=[^aeiouyhpb])', 'n'),
    ('gm>m', r'g(?=m)', ''),
    ('ax>aix', r'ax(?=o)', 'aix'),
    ('sc>c', r'sc(?=[ei])', 'c'),
    ('ss>c', r'ss(?=[aou])', 'c'),
    ('z>s', r'(?<=[aeiou])z(?=[aeiou])|z$', 's'),
    ('s>z', r'(?<=[aeiou])s(?=[aeiou])', 'z'),
    ('ch>qu', r'ch(?=[ei])', 'qu'),
    ('ch>c', r'ch(?=[aoulr])', 'c'),
    ('ou>oi', r'ou', 'oi'),
    ('ge>je', r'g(?=e)', 'j'),
    ('ex>es', r'^ex(?=[ct])', 'es'),
    ('i>e final', r'i$', 'e'),
    ('k>c', r'k', 'c'),
    ('ll>lh', r'll', 'lh'),
    # O "s longo" (ſ) que o OCR leu como f: não se corrige o texto, mas a busca acha.
    ('f>s (ſ)', r'f', 's'),
]
_REGRAS = [(n, re.compile(p), s) for n, p, s in REGRAS]
MAXIMO_DE_REGRAS = 4


def candidatas(forma):
    """Formas que as regras produzem a partir de uma forma antiga, das que usam
    menos regras às que usam mais: [(forma, nomes das regras), ...]."""
    # Uma regra pode passar a valer depois de outra (em symptomas, o m vira n
    # depois que cai o p): as aplicáveis incluem as que valem na forma já mudada.
    aplicaveis, mudada = set(), forma
    for _ in range(2):
        novas = {i for i, r in enumerate(_REGRAS) if r[1].search(mudada)}
        aplicaveis |= novas
        for i in sorted(aplicaveis):
            mudada = _REGRAS[i][1].sub(_REGRAS[i][2], mudada)
    aplicaveis = [(i, *_REGRAS[i]) for i in sorted(aplicaveis)]
    melhores = {}
    for quantas in range(1, min(len(aplicaveis), MAXIMO_DE_REGRAS) + 1):
        for grupo in combinations(aplicaveis, quantas):
            nova = forma
            for _ in range(2):  # de novo, pela mesma razão
                for _, _, padrao, substituicao in grupo:
                    nova = padrao.sub(substituicao, nova)
            custo = (quantas, sum(g[0] for g in grupo))
            if nova and nova != forma and (nova not in melhores or custo < melhores[nova][0]):
                melhores[nova] = (custo, [g[1] for g in grupo])
    ordem = sorted(melhores.items(), key=lambda item: item[1][0])
    return [(nova, regras) for nova, (_, regras) in ordem]


# --- Léxico do VERO (Hunspell) ---

def _afixos(caminho_aff):
    """Regras de sufixo e prefixo do .aff: {marca: (tipo, combina, [(retira, acrescenta, continuação, condição)])}."""
    afixos, forbidden = {}, None
    with open(caminho_aff, encoding='utf-8-sig') as f:
        for linha in f:
            partes = linha.split()
            if not partes:
                continue
            if partes[0] == 'FORBIDDENWORD':
                forbidden = partes[1]
            if partes[0] not in ('SFX', 'PFX') or len(partes) < 4:
                continue
            tipo, marca = partes[0], partes[1]
            if marca not in afixos:  # cabeçalho: SFX A Y 3
                afixos[marca] = (tipo, partes[2] == 'Y', [])
                continue
            retira = '' if partes[2] == '0' else partes[2]
            acrescenta, _, continuacao = partes[3].partition('/')
            acrescenta = '' if acrescenta == '0' else acrescenta
            condicao = partes[4] if len(partes) > 4 else '.'
            ancora = f'(?:{condicao})$' if tipo == 'SFX' else f'^(?:{condicao})'
            afixos[marca][2].append((retira, acrescenta, continuacao, re.compile(ancora)))
    return afixos, forbidden


def _aplicar(palavra, afixo):
    tipo, _, regras = afixo
    for retira, acrescenta, continuacao, condicao in regras:
        if not condicao.search(palavra):
            continue
        if tipo == 'SFX':
            if retira and not palavra.endswith(retira):
                continue
            yield palavra[:len(palavra) - len(retira)] + acrescenta, continuacao
        else:
            if retira and not palavra.startswith(retira):
                continue
            yield acrescenta + palavra[len(retira):], continuacao


def formas_do_lexico(caminho_dic, caminho_aff):
    """Todas as formas do VERO (palavras do .dic com seus afixos), uma por vez."""
    afixos, proibida = _afixos(caminho_aff)
    with open(caminho_dic, encoding='utf-8-sig') as f:
        next(f)  # número de entradas
        for linha in f:
            entrada = linha.split('\t')[0].strip()
            palavra, _, marcas = entrada.partition('/')
            if not palavra or (proibida and proibida in marcas):
                continue
            yield palavra
            sufixadas = []
            for marca in marcas:
                afixo = afixos.get(marca)
                if not afixo or afixo[0] != 'SFX':
                    continue
                for forma, continuacao in _aplicar(palavra, afixo):
                    yield forma
                    sufixadas.append((forma, afixo[1]))
                    for marca2 in continuacao:  # segundo nível de sufixos
                        afixo2 = afixos.get(marca2)
                        if afixo2 and afixo2[0] == 'SFX':
                            for forma2, _ in _aplicar(forma, afixo2):
                                yield forma2
            for marca in marcas:
                afixo = afixos.get(marca)
                if not afixo or afixo[0] != 'PFX':
                    continue
                bases = [palavra] + ([f for f, combina in sufixadas if combina] if afixo[1] else [])
                for base in bases:
                    for forma, _ in _aplicar(base, afixo):
                        yield forma


# --- Tabela ---

def caminho_da_tabela():
    return Path(getattr(settings, 'GRAFIA_TABELA', settings.BASE_DIR / 'data' / 'grafia' / 'formas.csv'))


def ler_tabela(caminho=None):
    caminho = caminho or caminho_da_tabela()
    if not caminho.exists():
        return []
    with open(caminho, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def gravar_tabela(linhas, caminho=None):
    caminho = caminho or caminho_da_tabela()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, 'w', encoding='utf-8', newline='') as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS, lineterminator='\n')
        escritor.writeheader()
        escritor.writerows(linhas)


@lru_cache(maxsize=1)
def _formas_antigas(caminho, _versao):
    """({palavra atual: {formas antigas}}, {(palavras atuais,): {formas antigas}}):
    a forma atual de várias palavras (aindaque > ainda que) vai para o segundo."""
    simples, compostas = {}, {}
    for linha in ler_tabela(Path(caminho)):
        palavras = tuple(normalizar(linha['atual']).split())
        if len(palavras) == 1 and palavras[0] != linha['forma']:
            simples.setdefault(palavras[0], set()).add(linha['forma'])
        elif len(palavras) > 1:
            compostas.setdefault(palavras, set()).add(linha['forma'])
    return simples, compostas


def _tabela_lida():
    caminho = caminho_da_tabela()
    versao = caminho.stat().st_mtime_ns if caminho.exists() else 0
    return _formas_antigas(str(caminho), versao)


def formas_antigas():
    """{forma atual (sem acentos): {formas antigas}}; relida quando o arquivo muda."""
    return _tabela_lida()[0]


def formas_antigas_de_expressoes():
    """{(palavras atuais, sem acentos): {formas antigas}}, para as formas antigas que
    hoje se escrevem em mais de uma palavra (aindaque > ainda que)."""
    return _tabela_lida()[1]
