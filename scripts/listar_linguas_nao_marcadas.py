"""Lista trechos que parecem estar em latim, francês ou grego e não estão marcados com xml:lang.

Heurístico: uma palavra conta como estrangeira se não está no português (VERO + tabela
de grafias) e está no latim já marcado no córpus, numa lista de palavras gramaticais
latinas ou francesas, tem letras gregas, æ/œ, ou terminação latina típica.

Uso (na raiz do projeto, com o venv): python scripts/listar_linguas_nao_marcadas.py . SAIDA.csv
"""
import csv
import os
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

RAIZ = Path(sys.argv[1])
SAIDA = Path(sys.argv[2])
sys.path.insert(0, str(RAIZ))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dicbio.settings')
import django  # noqa: E402
django.setup()
from lxml import etree  # noqa: E402
from corpus_digital.grafia import formas_do_lexico, ler_tabela  # noqa: E402

TEI = '{http://www.tei-c.org/ns/1.0}'
XML_LANG = '{http://www.w3.org/XML/1998/namespace}lang'
from django.conf import settings  # noqa: E402
OBRAS = settings.CORPUS_XML_ROOT
BLOCOS = {'p', 'head', 'note', 'item', 'cell', 'l', 'quote', 'epigraph', 'label', 'entry',
          'sense', 'def', 'titlePart', 'docTitle', 'byline', 'trailer', 'closer', 'opener', 'ab'}
PALAVRA = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")
GREGO = re.compile(r'[Ͱ-Ͽἀ-῿]')


def sem_acento(p):
    return ''.join(c for c in unicodedata.normalize('NFD', p.lower()) if not unicodedata.combining(c))


# --- Léxicos ---
vero = RAIZ / 'data' / 'grafia' / 'vero'
PT = {sem_acento(f) for f in formas_do_lexico(vero / 'pt_BR.dic', vero / 'pt_BR.aff')}
for linha in ler_tabela():
    if linha['atual'].strip():
        PT.add(linha['forma'])

LATIM_FUNCAO = set('''et est sunt in cum ad non quae quæ qui quod vel seu sive ut sed enim nec neque
autem quoque vero ergo ita sic etiam atque ac ab ex sub per pro inter apud post ante quam quia
quibus quorum quarum cujus cuius eius ejus hoc haec hæc hic illa ille ipse ipsa esse erat fuit
omnis omnes omnia nihil nisi tamen idem eadem eodem foliis floribus caule radice'''.split())
FRANCES_FUNCAO = set('''le la les des du au aux une un est sont et ou dans pour avec par sur qui que
ce cette ces il ils elle elles nous vous leur leurs son sa ses mon ma mes pas plus très tres
être etre avoir été ete fait faire comme mais aussi bien tout tous toute toutes même meme
lorsque quelque chose'''.split())
# Palavras que também são portuguesas e não bastam, sozinhas, como indício.
FRACAS = {'a', 'e', 'o', 'os', 'as', 'de', 'do', 'da', 'em', 'que', 'se', 'ou', 'no', 'na',
          'por', 'com', 'um', 'uma', 'le', 'la', 'sub', 'ex', 'per', 'pro', 'post', 'ante',
          'inter', 'ad', 'in', 'et', 'est', 'non', 'qui', 'cum', 'ac', 'ab', 'sic', 'vel',
          'ut', 'sed', 'quam', 'hic', 'ille', 'idem', 'des', 'du', 'au', 'sur', 'pour',
          'son', 'sa', 'ces', 'ce', 'il', 'tout', 'plus', 'bien', 'mais', 'fait', 'comme',
          'nos', 'vos', 'tres', 'pas', 'une', 'un', 'les', 'it', 's', 'c', 'qu', 'vej', 'fig', 'cap'}
TERMINACAO_LATINA = re.compile(r'(?:orum|arum|ibus|ium|ius|us|um|ae|æ|œ|ii|iis|itur|atur|untur|antur|unt|ant|ent|que)$')
TERMINACAO_FRANCESA = re.compile(r"(?:eaux?|eux|ement|tion|ions|aient|oit|oient|ée|ées|é|è|ère|ière)$")

latim_marcado, frances_marcado = Counter(), Counter()


def tokens_da_obra(arquivo):
    """(palavra, língua marcada, página, nº do bloco, id do bloco) em ordem."""
    arvore = etree.parse(str(arquivo))
    corpo = arvore.find(f'.//{TEI}body')
    if corpo is None:
        return []
    saida, pagina, bloco = [], '', 0

    # Percurso iterativo simples: eventos start/end.
    pilha = [('pt', (0, ''))]
    for evento, el in etree.iterwalk(corpo, events=('start', 'end')):
        if not isinstance(el.tag, str):
            continue
        nome = etree.QName(el).localname
        if evento == 'start':
            lang_pai, bl = pilha[-1]
            lang = (el.get(XML_LANG) or lang_pai).lower()
            if nome == 'pb':
                pagina = el.get('n') or ''
            if nome in BLOCOS:
                bloco += 1
                bl = (bloco, el.get('{http://www.w3.org/XML/1998/namespace}id') or '')
            pilha.append((lang, bl))
            if nome != 'fw':
                for m in PALAVRA.finditer(el.text or ''):
                    saida.append((m.group(), lang, pagina, bl))
        else:
            pilha.pop()
            lang_pai, bl = pilha[-1]
            for m in PALAVRA.finditer(el.tail or ''):
                saida.append((m.group(), lang_pai, pagina, bl))
    return saida


obras = {f.stem: tokens_da_obra(f) for f in sorted(OBRAS.glob('*.xml'))}
for toks in obras.values():
    for p, lang, *_ in toks:
        if lang.startswith('la'):
            latim_marcado[sem_acento(p)] += 1
        elif lang.startswith('fr'):
            frances_marcado[sem_acento(p)] += 1
LATIM = {p for p in latim_marcado if p not in PT} | (LATIM_FUNCAO - PT)
FRANCES = {p for p in frances_marcado if p not in PT} | (FRANCES_FUNCAO - PT)


# Formas que, numa obra, não são estrangeiras: em Santucci, "Est." é "Estampa"
# (o "est" latino, em minúscula, continua contando).
IGNORAR = {'anatomiasantucci': {'Est'}}


def classificar(p, obra=''):
    """('grego'|'latim'|'francês'|None, forte?)"""
    if p in IGNORAR.get(obra, ()):
        return None, False
    if GREGO.search(p):
        return 'grego', True
    s = sem_acento(p)
    elisao = re.match(r"^(?:[dlnsj]|qu)['’](.+)$", s)
    if elisao and elisao.group(1) in PT and not elisao.group(1) in FRANCES_FUNCAO:
        return None, False  # n'huma, d'agoa: elisão portuguesa
    if s in FRACAS:
        if s in PT:
            return None, False
        if s in LATIM_FUNCAO:
            return 'latim', False
        if s in FRANCES_FUNCAO:
            return 'francês', False
        return None, False
    if 'æ' in p.lower() or 'œ' in p.lower():
        return ('francês' if 'œ' in p.lower() and s.startswith(('oeu', 'coeur', 'soeur', 'voeu')) else 'latim'), True
    if s in PT:
        return None, False
    if s in LATIM_FUNCAO or s in LATIM:
        return 'latim', True
    if s in FRANCES_FUNCAO or s in FRANCES or re.search(r"^(?:[dlnsj]|qu)['’][a-zàâéèêîôûœ]", s):
        return 'francês', True
    if len(s) > 3 and TERMINACAO_LATINA.search(s):
        return 'latim', False
    if TERMINACAO_FRANCESA.search(p.lower()) and re.search('[èêëœ]|eaux?$|eux$', p.lower()):
        return 'francês', False
    return None, False


linhas = []
for obra, toks in obras.items():
    i = 0
    while i < len(toks):
        p, lang, pag, bl = toks[i]
        if lang != 'pt':
            i += 1
            continue
        lng, forte = classificar(p, obra)
        if not lng:
            i += 1
            continue
        # Estende o trecho no mesmo bloco, tolerando uma palavra portuguesa no meio.
        j, fim, votos, fortes, lacuna = i, i, Counter(), 0, 0
        while j < len(toks) and toks[j][3] == bl and toks[j][1] == 'pt':
            l2, f2 = classificar(toks[j][0], obra)
            if l2:
                votos[l2] += 2 if f2 else 1
                fortes += f2
                fim, lacuna = j, 0
            else:
                lacuna += 1
                if lacuna > 1:
                    break
            j += 1
        trecho = toks[i:fim + 1]
        n = len(trecho)
        lng = votos.most_common(1)[0][0]
        if fortes >= 1:
            ctx_ini = max(0, i - 6)
            contexto = ' '.join(t[0] for t in toks[ctx_ini:i]) + ' [[' + ' '.join(t[0] for t in trecho) + ']] ' + \
                ' '.join(t[0] for t in toks[fim + 1:fim + 7] if t[3] == bl)
            funcao = LATIM_FUNCAO if lng == 'latim' else FRANCES_FUNCAO if lng == 'francês' else set()
            frase = n >= 4 or n >= 2 and any(sem_acento(t[0]) in funcao and sem_acento(t[0]) not in PT for t in trecho)
            linhas.append({'obra': obra, 'pagina': pag, 'bloco': bl[1], 'lingua': lng,
                           'categoria': 'frase' if frase else 'termo/nome',
                           'palavras': n, 'fortes': fortes, 'trecho': ' '.join(t[0] for t in trecho),
                           'contexto': contexto})
        i = fim + 1

linhas.sort(key=lambda l: (l['categoria'] != 'frase', l['obra']))
with open(SAIDA, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0]))
    w.writeheader()
    w.writerows(linhas)

resumo = Counter((l['obra'], l['lingua'], l['categoria']) for l in linhas)
for k, v in sorted(resumo.items()):
    print(*k, v, sep='\t')
print('total', len(linhas))
print('latim marcado:', len(latim_marcado), 'formas; francês marcado:', len(frances_marcado))
