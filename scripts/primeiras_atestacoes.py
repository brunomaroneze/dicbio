"""Gera relatorios/primeiras_atestacoes.csv: a ocorrência mais antiga de cada verbete no córpus.

Uso (na raiz do projeto, com o venv; leva cerca de meio minuto):
    python scripts/primeiras_atestacoes.py                 # refaz a tabela
    python scripts/primeiras_atestacoes.py --saida X.csv   # grava em outro arquivo

O que o script faz:
1. Lê os verbetes de data/DadosDoDicionario.csv e as formas de data/entries/*.ttl.
2. Procura essas formas em todos os obras/*.xml do córpus (a data vem do <docDate> ou
   <date>) e, para os volumes de Bluteau que ainda não têm XML, em bluteauintegral.txt.
   As grafias antigas são reconhecidas por uma chave simplificada (ph > f, ct > t...).
3. Escolhe a primeira ocorrência que não parece estar em latim.
4. Aplica as decisões manuais de data/primeiras_atestacoes_decisoes.csv.

Decisões (colunas verbete, tipo, obra, valor):
    primeira        a primeira atestação é a do trecho indicado (as anteriores foram
                    descartadas: latim, homógrafo, nome próprio...)
    acepcao         primeira atestação na acepção do verbete, quando a primeira é de outra
    excluir_forma   formas (separadas por espaço) que não são do verbete
    forma_extra     forma a procurar além das previstas (uma por linha)
    sem_abonacoes   não listar as abonações de Bluteau (homógrafos)
    sem_atestacao   a ocorrência achada não vale como atestação em português
    nota            texto da coluna observacao
    obra_revista    obra (coluna obra) cujas ocorrências já foram conferidas
Os trechos têm as palavras vizinhas, em minúsculas e sem acentos, com a forma entre « ».

Ao entrar uma obra nova no córpus, o script lista no fim os verbetes "a conferir": aqueles
em que ela traz ocorrência mais antiga. Conferidos esses, acrescente a linha obra_revista.

As colunas preenchidas à mão (datacao_houaiss e outras que forem criadas) e as observações
alteradas na tabela são mantidas.
"""
import argparse
import csv
import os
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DECISOES = RAIZ / 'data' / 'primeiras_atestacoes_decisoes.csv'
SAIDA = RAIZ / 'relatorios' / 'primeiras_atestacoes.csv'
TXT_BLUTEAU = 'bluteauintegral.txt'

NOMES = {
    'observSemmedo': 'SEMEDO, Observaçoens medicas doutrinaes',
    'anatomiasantucci': 'SANTUCCI, Anatomia do corpo humano',
    'compendio1brotero': 'BROTERO, Compendio de Botanica, t. 1',
    'compendio2brotero': 'BROTERO, Compendio de Botanica, t. 2',
    'diciovandelli': 'VANDELLI, Diccionario dos termos technicos',
    'carvalhoaviso': "MAURAN/CARVALHO, Aviso a' gente do mar",
    'fazendeiroimbert': 'IMBERT, Manual do fazendeiro',
    'novaesfebreamarela': 'NOVAES, Febre amarela',
}  # obra sem nome aqui aparece com o nome do arquivo

# Volumes de Bluteau: letras iniciais e data (dos vols. 3 a 10, conferir na folha de rosto).
VOLUMES = {1: ('a', 1712), 2: ('bc', 1712), 3: ('de', 1713), 4: ('fghij', 1713), 5: ('klmn', 1716),
           6: ('op', 1720), 7: ('qrs', 1720), 8: ('tuvwxyz', 1721)}
SUPLEMENTO = {9: ('abcdefghijkl', 1727), 10: ('mnopqrstuvwxyz', 1728)}
LINHA_DO_B, LINHA_DO_D = 4350, 10151  # primeiras linhas do TXT nas letras B e D

PALAVRA = re.compile(r'[A-Za-zÀ-ÖØ-öø-ÿĀ-ſ\u0300-\u036f\u1e00-\u1eff]+')
MARCACAO = re.compile(r'<!--.*?-->|<\?.*?\?>|<[^>]*>|[^<]+', re.S)
CONTEXTO = 130  # caracteres de cada lado


# --- Formas e grafias ---

def normalizar(texto):
    texto = unicodedata.normalize('NFD', texto.lower().replace('ſ', 's'))
    return ''.join(c for c in texto if not unicodedata.combining(c))


REGRAS = [(re.compile(p), s) for p, s in [
    (r'ph', 'f'), (r'th', 't'), (r'rh', 'r'), (r'ch(?=[aoulr])', 'c'), (r'ch(?=[iey])', 'qu'),
    (r'y', 'i'), (r'k', 'c'), (r'([a-z])\1', r'\1'), (r'c(?=[ct])', ''), (r'p(?=[tc])', ''),
    (r'mn', 'n'), (r'gm', 'm'), (r'(?<![cln])h', ''), (r'sc(?=[ei])', 'c'), (r'z', 's'),
    (r'qu(?=a)', 'cu'), (r'm(?=[^aeiou])', 'n'), (r'ae(s?)$', r'ai\1'), (r'oe(s?)$', r'oi\1'),
    (r'eo(s?)$', r'eu\1'), (r'am$', 'ao'), (r'an$', 'ao'), (r'j(?=[ei])', 'g'),
    (r'([a-z])\1', r'\1')]]
_chaves = {}


def chave(palavra):
    """Forma simplificada, igual para as grafias antiga e atual (thorax e tórax)."""
    if palavra not in _chaves:
        c = normalizar(palavra)
        for padrao, substituicao in REGRAS:
            c = padrao.sub(substituicao, c)
        _chaves[palavra] = c
    return _chaves[palavra]


def flexoes(palavra, com_feminino):
    formas = set()
    for p in [palavra] + ([palavra[:-1] + 'a'] if com_feminino and palavra.endswith('o') else []):
        formas.add(p)
        if p.endswith('ão'):
            formas |= {p[:-2] + 'ões', p[:-2] + 'ãos', p[:-2] + 'oens'}
        elif re.search('[aeiouáéíóúâêô]$', p):
            formas.add(p + 's')
        elif p.endswith('m'):
            formas.add(p[:-1] + 'ns')
        elif p.endswith('l'):
            formas |= {p[:-1] + 'is', p[:-2] + 'eis', p[:-2] + 'is'}
        elif p[-1] in 'rzn':
            formas.add(p + 'es')
    return formas


def dividir(expressao):
    return [p for p in re.split(r'[\s-]+', expressao) if p]


def formas_procuradas(verbetes, extras):
    """{(chaves das palavras,): {verbetes}}."""
    alvos = defaultdict(set)
    lemas = {normalizar(v['Headword'].strip()): v['Headword'].strip() for v in verbetes}
    for v in verbetes:
        lema, classe = v['Headword'].strip(), v['WClass']
        palavras = dividir(lema)
        feminino = 'adjetivo' in classe or not classe.strip() or len(palavras) > 1
        combinacoes = [()]
        for p in palavras:
            chaves = {chave(f) for f in flexoes(p, feminino)}
            combinacoes = [c + (k,) for c in combinacoes for k in chaves]
        for c in combinacoes:
            alvos[c].add(lema)
    # Formas registradas no RDF. Estes arquivos têm mais de uma entrada, e ficam de fora.
    for ttl in sorted((RAIZ / 'data' / 'entries').glob('*.ttl')):
        nome = normalizar(ttl.stem.replace('_', ' '))
        if nome not in lemas or nome in ('auricula', 'balano', 'adiposo', 'angulado'):
            continue
        for lista in re.findall(r'writtenRep\s+((?:"[^"]+"@pt[,\s]*)+)', ttl.read_text(encoding='utf-8')):
            for forma in re.findall(r'"([^"]+)"@pt', lista):
                alvos[tuple(chave(p) for p in dividir(forma))].add(lemas[nome])
    for lema, forma in extras:
        alvos[tuple(chave(p) for p in dividir(forma))].add(lema)
    return alvos, lemas


# --- Leitura das obras ---

def atributo(etiqueta, nome):
    m = re.search(r'(?<![\w:])' + nome + r'\s*=\s*"([^"]*)"', etiqueta)
    return m[1] if m else None


def ler_xml(caminho):
    """(ano, texto, palavras) do <text>. Cada palavra é (forma, posição, linha, página,
    em língua estrangeira, term). Lê o arquivo por etiquetas para ter a linha exata."""
    bruto = caminho.read_bytes().decode('utf-8')
    m = (re.search(r'<docDate\b[^>]*\bwhen="(\d{4})', bruto)
         or re.search(r'<date\b[^>]*\bwhen="(\d{4})', bruto))
    if not m:
        return None, '', []
    ano = int(m[1])
    inicio = re.search(r'<text[\s>]', bruto).start()
    linha, pagina = bruto.count('\n', 0, inicio) + 1, ''
    partes, palavras, tamanho, pilha = [], [], 0, []
    for m in MARCACAO.finditer(bruto, inicio):
        trecho = m[0]
        if trecho.startswith('<'):
            if trecho[1] not in '!?':
                nome = re.match(r'</?([\w:]+)', trecho)[1]
                if trecho[1] == '/':
                    if pilha:
                        aberto = pilha.pop()
                        if aberto[2]:
                            aberto[2]['fim'] = tamanho
                elif nome == 'pb':
                    pagina = atributo(trecho, 'n') or '?'
                elif not trecho.endswith('/>'):
                    term = {'lemma': atributo(trecho, 'lemma'), 'ini': tamanho} if nome == 'term' else None
                    pilha.append((nome, atributo(trecho, 'xml:lang'), term))
                if nome in ('p', 'entry', 'sense', 'div', 'head', 'note', 'cell', 'item', 'form', 'cit'):
                    partes.append(' ')
                    tamanho += 1
        else:
            texto = trecho.replace('&amp;', '&').replace('&lt;', '‹').replace('&gt;', '›')
            estrangeiro = any(p[1] and p[1] != 'pt' for p in pilha)
            term = next((p[2] for p in reversed(pilha) if p[2]), None)
            anterior, linha_palavra = 0, linha
            for p in PALAVRA.finditer(texto):
                linha_palavra += texto.count('\n', anterior, p.start())
                anterior = p.start()
                palavras.append((p[0], tamanho + p.start(), linha_palavra, pagina, estrangeiro, term))
            partes.append(texto)
            tamanho += len(texto)
        linha += trecho.count('\n')
    return ano, ''.join(partes), palavras


def volume_do_txt(numero, linha):
    """(volume, ano) de uma linha (um verbete) de bluteauintegral.txt."""
    letra = normalizar(re.sub(r'^[^A-Za-zÀ-ÿ]*', '', linha))[:1]
    if linha.startswith('*'):  # verbete do Suplemento
        grupo = SUPLEMENTO
    elif numero < LINHA_DO_B:
        return 1, VOLUMES[1][1]
    elif numero < LINHA_DO_D:
        return 2, VOLUMES[2][1]
    else:
        grupo = VOLUMES
    return next(((v, ano) for v, (letras, ano) in grupo.items() if letra and letra in letras), (10, 1728))


def recortar(texto, inicio, fim):
    return re.sub(r'\s+', ' ', texto[max(0, inicio - CONTEXTO):inicio] + '«' + texto[inicio:fim]
                  + '»' + texto[fim:fim + CONTEXTO]).strip()


def procurar(alvos, lemas, pasta, linhas_txt):
    """{verbete: [ocorrências]}, da mais antiga à mais nova, e o conjunto de obras lidas."""
    tamanhos = defaultdict(set)
    for a in alvos:
        tamanhos[a[0]].add(len(a))
    achados, obras = defaultdict(list), set()

    def buscar(texto, palavras, base):
        chaves = [chave(p[0]) for p in palavras]
        for i, p in enumerate(palavras):
            for n in tamanhos.get(chaves[i], ()):
                if i + n > len(chaves):
                    continue
                for lema in alvos.get(tuple(chaves[i:i + n]), ()):
                    ultima = palavras[i + n - 1]
                    fim = ultima[1] + len(ultima[0])
                    achados[lema].append(dict(
                        base, inicio=p[1], fim=fim, linha=p[2], pagina=p[3], estrangeiro=p[4],
                        term=bool(p[5]), forma=texto[p[1]:fim], contexto=recortar(texto, p[1], fim)))

    for caminho in sorted(pasta.glob('*.xml')):
        ano, texto, palavras = ler_xml(caminho)
        if not ano:
            print(f'AVISO: {caminho.name} sem <docDate when> nem <date when>; ficou de fora.')
            continue
        obra = caminho.stem
        obras.add(obra)
        base = {'obra': obra, 'ano': ano, 'arquivo': caminho.name, 'cabeca': ''}
        buscar(texto, palavras, base)
        # Termos marcados cujo @lemma é um verbete, em formas que a chave não alcança.
        vistos = set()
        for p in palavras:
            term = p[5]
            if not term or term['ini'] in vistos:
                continue
            vistos.add(term['ini'])
            forma = texto[term['ini']:term['fim']]
            lema = lemas.get(normalizar((term['lemma'] or forma).strip()))
            if lema and not any(x['obra'] == obra and x['inicio'] < term['fim'] and x['fim'] > term['ini']
                                for x in achados[lema][-60:]):
                achados[lema].append(dict(
                    base, inicio=term['ini'], fim=term['fim'], linha=p[2], pagina=p[3], estrangeiro=p[4],
                    term=True, forma=forma, contexto=recortar(texto, term['ini'], term['fim'])))

    com_xml = set(obras)
    for numero, linha in enumerate(linhas_txt, 1):
        volume, ano = volume_do_txt(numero, linha)
        obra = f'bluteau{volume:02d}'
        if obra in com_xml:
            continue
        obras.add(obra)
        buscar(linha, [(p[0], p.start(), numero, '', False, None) for p in PALAVRA.finditer(linha)],
               {'obra': obra, 'ano': ano, 'arquivo': TXT_BLUTEAU, 'cabeca': linha[:40]})
    for lista in achados.values():
        for x in lista:
            x['forma'] = re.sub(r'\s+', ' ', x['forma']).strip()
        lista.sort(key=lambda x: x['ano'])
    return achados, obras


# --- Latim não marcado (sobretudo em Bluteau) ---

LATIM = set('''et est in ad cum sive vel seu quod quae qui aut ex ab per sunt non hujus ejus cic plin
neut fem masc ae is um us orum arum ibus cels virg ovid colum adj gen dat apud quam inter sub pro
dicitur esse habens aliquid alicujus'''.split())
PORTUGUES = set('''de do da dos das que e o os as em no na nos nas com he huma hum por se para ou ao
seu sua como mais naõ nao saõ lhe quando pelo pela'''.split())
NAO_LATIM = PORTUGUES | set('mais tem bem quem pois depois em com sem'.split())
FIM_LATINO = re.compile(r'(um|us|ae|is|orum|ibus|tur|nt|am|em|it)$')


def parece_latim(contexto):
    antes, resto = contexto.split('«', 1)
    depois = resto.split('»', 1)[1]
    vizinhas = ([normalizar(p) for p in PALAVRA.findall(antes)][-7:]
                + [normalizar(p) for p in PALAVRA.findall(depois)][:7])
    latinas = sum(p in LATIM or bool(FIM_LATINO.search(p)) and p not in NAO_LATIM for p in vizinhas)
    return latinas >= 3 and latinas > sum(p in PORTUGUES for p in vizinhas) + 1


# --- Decisões ---

def ancora(contexto, vizinhas=4):
    """'a b c d «forma» e f g h': identifica a ocorrência sem depender do número da linha."""
    antes, resto = contexto.split('«', 1)
    forma, depois = resto.split('»', 1)

    def palavras(t):
        return [normalizar(p) for p in PALAVRA.findall(t)]
    return ' '.join(palavras(antes)[-vizinhas:] + ['«' + ' '.join(palavras(forma)) + '»']
                    + palavras(depois)[:vizinhas])


def ler_decisoes():
    decisoes = defaultdict(lambda: defaultdict(list))
    with open(DECISOES, encoding='utf-8-sig', newline='') as f:
        for d in csv.DictReader(f):
            decisoes[d['tipo']][d['verbete']].append((d['obra'], d['valor']))
    return decisoes


def localizar(ocorrencias, decisao):
    obra, trecho = decisao
    return next((x for x in ocorrencias if x['obra'] == obra and ancora(x['contexto']) == trecho), None)


# --- Tabela ---

def localizacao(x):
    volume = re.fullmatch(r'bluteau(\d\d)', x['obra'])
    if volume:
        n = int(volume[1])
        nome = f'BLUTEAU, Vocabulario, v. {n}' + (' (Suplemento)' if n in SUPLEMENTO else '')
    else:
        nome = NOMES.get(x['obra'], x['obra'])
    if x['arquivo'] == TXT_BLUTEAU:
        return nome, 's.v. ' + re.split(r'[.,(§]', x['cabeca'].lstrip('*\ufeff '))[0].strip()
    return nome, x['pagina']


def anos(data):
    """(primeiro, último) ano de uma data do dicionário: 1739, a1566, 1524-1585, sXVI, Século XIII."""
    m = re.search(r'\d{3,4}', data)
    if m:
        return int(m[0]), int(m[0])
    m = re.search(r'(?:\bs|S[eé]c(?:ulo|\.)) ?([IVX]+)', data)
    if not m:
        return None
    valores = [{'I': 1, 'V': 5, 'X': 10}[c] for c in m[1]]
    seculo = sum(-v if v < max(valores[i:]) else v for i, v in enumerate(valores))
    return seculo * 100 - 99, seculo * 100


def comparar(data, ano, ano_acepcao):
    limites = anos(data)
    if not limites:
        return ''
    if ano_acepcao < limites[0]:
        return 'córpus mais antigo'
    if ano < limites[0]:
        return 'córpus mais antigo só em outra acepção'
    return 'mesma data' if ano <= limites[1] else 'dicionário mais antigo'


def abonacoes(linhas_txt, ocorrencias, ignorar):
    """{verbete: [referências]} das abonações ({...}) de Bluteau que têm a palavra."""
    formas = defaultdict(set)
    for lema, lista in ocorrencias.items():
        if ' ' not in lema and lema not in ignorar:
            for x in lista:
                if not x['latim']:
                    formas[normalizar(x['forma'])].add(lema)
    refs = defaultdict(list)
    for linha in linhas_txt:
        for m in re.finditer(r'\{([^{}]*)\}', linha):
            texto = m[1].strip('() ')
            for p in PALAVRA.finditer(texto):
                for lema in formas.get(normalizar(p[0]), ()):
                    ref = texto[p.end():].partition('. ')[2]
                    ref = re.sub(r'\s+', ' ', ref).strip(' .)*')[-90:]
                    if len(ref) > 5 and re.search(r'\d', ref) and ref not in refs[lema]:
                        refs[lema].append(ref)
    return refs


def ler_tabela_anterior(caminho):
    if not caminho.exists():
        return [], {}
    texto = caminho.read_bytes().decode('utf-8-sig')
    separador = ';' if texto.split('\n', 1)[0].count(';') > texto.split('\n', 1)[0].count(',') else ','
    leitor = csv.DictReader(texto.splitlines(keepends=True), delimiter=separador)
    linhas = {linha['verbete']: linha for linha in leitor}
    return leitor.fieldnames, linhas


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    argumentos = argparse.ArgumentParser(description='Primeiras atestações dos verbetes no córpus.')
    argumentos.add_argument('--corpus', type=Path, help='pasta do repositório do córpus')
    argumentos.add_argument('--saida', type=Path, default=SAIDA)
    args = argumentos.parse_args()
    corpus = args.corpus or next(
        (p for p in (Path(os.environ.get('CORPUS_DIR') or RAIZ / 'corpus'), RAIZ / 'corpus')
         if (p / 'obras').is_dir()), RAIZ.parent / 'corpusHistoricoMedicina')
    pasta = corpus / 'obras'
    if not pasta.is_dir():
        sys.exit(f'Não achei a pasta das obras: {pasta} (use --corpus)')

    with open(RAIZ / 'data' / 'DadosDoDicionario.csv', encoding='utf-8-sig', newline='') as f:
        verbetes = list(csv.DictReader(f))
    decisoes = ler_decisoes()
    extras = [(lema, v) for lema, lista in decisoes['forma_extra'].items() for _, v in lista]
    linhas_txt = (pasta / TXT_BLUTEAU).read_bytes().decode('utf-8', 'replace').split('\n')

    alvos, lemas = formas_procuradas(verbetes, extras)
    achados, obras = procurar(alvos, lemas, pasta, linhas_txt)
    for lema, lista in achados.items():
        fora = {f for _, v in decisoes['excluir_forma'][lema] for f in v.split()}
        achados[lema] = [x for x in lista if not x['estrangeiro'] and normalizar(x['forma']) not in fora]
        for x in achados[lema]:
            x['latim'] = parece_latim(x['contexto'])
    refs = abonacoes(linhas_txt, achados, set(decisoes['sem_abonacoes']))
    revistas = {obra for obra, _ in decisoes['obra_revista']['']}

    colunas_antes, antes = ler_tabela_anterior(args.saida if args.saida.exists() else SAIDA)
    tabela, conferir = [], []
    for v in verbetes:
        lema, lista = v['Headword'].strip(), achados.get(v['Headword'].strip(), [])
        escolhidas = {}
        for tipo in ('primeira', 'acepcao'):
            if decisoes[tipo][lema]:
                escolhidas[tipo] = localizar(lista, decisoes[tipo][lema][0])
                if not escolhidas[tipo]:
                    conferir.append(f'{lema}: não achei mais o trecho da decisão "{tipo}" ({decisoes[tipo][lema][0]})')
        x = escolhidas.get('primeira') or next((o for o in lista if not o['latim']), None)
        y = escolhidas.get('acepcao')
        nova = next((o for o in lista if not o['latim'] and o['obra'] not in revistas
                     and (not x or o['ano'] <= x['ano'])), None)
        if nova:
            conferir.append(f"{lema}: {nova['ano']}, {nova['obra']}, linha {nova['linha']}: "
                            f"{nova['contexto'][70:-70]}")
        data = v['FirstAttestationDate'].strip()
        linha = {
            'verbete': lema,
            'situacao': 'provisório' if 'provisório' in v['Credits'].lower() or not (data or v['Etymology']) else 'redigido',
            'data_corpus': '', 'obra': '', 'pagina': '', 'forma': '', 'contexto': '', 'marcada_no_xml': '',
            'arquivo': '', 'linha': '', 'data_acepcao': '', 'obra_acepcao': '', 'pagina_acepcao': '',
            'contexto_acepcao': '', 'linha_acepcao': '', 'data_no_dicionario': data,
            'fonte_da_data': '', 'comparacao': '', 'abonacoes_em_bluteau': ' | '.join(refs[lema][:5]),
            'observacao': ' '.join(t for _, t in decisoes['nota'][lema]), 'datacao_houaiss': '',
            'comparacao_houaiss': ''}
        if data:
            linha['fonte_da_data'] = 'Houaiss' if 'Houaiss' in v['FirstAttestationExampleMD'] else 'outra (ver verbete)'
        if x:
            obra, pagina = localizacao(x)
            linha.update(
                data_corpus=x['ano'], obra=obra, pagina=pagina, forma=x['forma'], contexto=x['contexto'],
                marcada_no_xml='ainda sem XML' if x['arquivo'] == TXT_BLUTEAU else 'sim' if x['term'] else 'não',
                arquivo=x['arquivo'], linha=x['linha'],
                comparacao=comparar(data, x['ano'], y['ano'] if y else x['ano']))
        else:
            conferir.append(f'{lema}: nenhuma ocorrência no córpus')
        if lema in decisoes['sem_atestacao']:
            linha['comparacao'] = 'sem atestação segura em português'
        if y:
            obra, pagina = localizacao(y)
            linha.update(data_acepcao=y['ano'], obra_acepcao=obra, pagina_acepcao=pagina,
                         contexto_acepcao=y['contexto'], linha_acepcao=f"{y['arquivo']}:{y['linha']}")
        velha = antes.get(lema)
        if velha:  # o que foi preenchido à mão não se perde
            for coluna in colunas_antes:
                if coluna == 'datacao_houaiss' or coluna not in linha:
                    linha[coluna] = velha[coluna]
            if velha.get('observacao') and velha['observacao'] != linha['observacao']:
                linha['observacao'] = velha['observacao']
        if linha['datacao_houaiss'] and x and lema not in decisoes['sem_atestacao']:
            linha['comparacao_houaiss'] = comparar(linha['datacao_houaiss'], x['ano'], y['ano'] if y else x['ano'])
        tabela.append(linha)

    colunas = list(tabela[0])
    colunas += [c for c in colunas_antes if c not in colunas]
    provisorio = args.saida.with_suffix('.tmp')
    with open(provisorio, 'w', encoding='utf-8-sig', newline='') as f:
        escritor = csv.DictWriter(f, fieldnames=colunas, lineterminator='\n', restval='')
        escritor.writeheader()
        escritor.writerows(tabela)
    try:
        provisorio.replace(args.saida)
    except PermissionError:
        sys.exit(f'{args.saida} está aberto em outro programa; a tabela nova ficou em {provisorio}')

    print(f'{len(tabela)} verbetes, {len(obras)} obras ou volumes: {args.saida}')
    mudou = [f"{t['verbete']}: {antes[t['verbete']]['data_corpus']} > {t['data_corpus']}" for t in tabela
             if t['verbete'] in antes and str(t['data_corpus']) != antes[t['verbete']]['data_corpus']]
    print(f'Datas alteradas em relação à tabela anterior: {len(mudou)}', *mudou, sep='\n  ')
    print(f'A conferir: {len(conferir)}', *conferir, sep='\n  ')


if __name__ == '__main__':
    main()
