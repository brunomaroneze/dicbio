"""Converte uma obra TEI em HTML.

Um <p> que contenha nota ou outro bloco vira <div class="tei-p">: o navegador
fecha o <p> ao encontrar um <div> dentro dele.
"""
import sys
from pathlib import Path

from django.conf import settings
from django.utils.text import slugify
from lxml import etree

from .enderecos import url_dicionario

sys.path.append(str(settings.CORPUS_DIR / 'revisao'))
from nucleo import paginas  # noqa: E402  (identificadores das imagens da conferência)

TEI = '{http://www.tei-c.org/ns/1.0}'
XML_ID = '{http://www.w3.org/XML/1998/namespace}id'
XML_LANG = '{http://www.w3.org/XML/1998/namespace}lang'

MAPA = {
    'text': 'div', 'front': 'div', 'body': 'div', 'back': 'div', 'div': 'div',
    'p': 'p', 's': 'span', 'note': 'div', 'a': 'a',
    'item': 'li', 'table': 'table', 'row': 'tr', 'cell': 'td',
    'lg': 'div', 'l': 'div',
    'entry': 'div', 'form': 'span', 'sense': 'span', 'dictScrap': 'span',
    'titlePage': 'div', 'docTitle': 'div', 'titlePart': 'div', 'byline': 'div',
    'docImprint': 'div', 'epigraph': 'blockquote', 'salute': 'div',
    'signed': 'div', 'closer': 'div', 'trailer': 'div',
}  # os demais elementos viram <span>
CLASSE_FIXA = {'s': 'tei-sentence', 'note': 'nota-tei',
               'titlePage': 'title-page-content', 'a': 'tei-term-link'}
BLOCOS = {'div', 'p', 'ul', 'li', 'table', 'blockquote', 'h3', 'h4', 'h5', 'h6'}


def nome(el):
    return el.tag.rsplit('}', 1)[-1]


def imagens(caminho_xml):
    """Endereço da imagem de cada <pb> e <titlePage facs>, na ordem do texto.

    Só nas OBRAS_COM_IMAGENS há imagem no próprio site (local ou copiada por
    revisao/baixar_imagens.py). Nas outras, e onde não há cópia, fica o endereço
    original, que o site oferece apenas como link.
    """
    with open(caminho_xml, encoding='utf-8', newline='') as f:
        lista = paginas(f.read())
    raiz, obra = Path(settings.IMAGENS_ROOT), Path(caminho_xml).stem
    urls = []
    for p in lista:
        if p.n == 'sem indicação':  # texto antes da primeira página marcada
            continue
        url = p.facs
        liberada = obra in settings.OBRAS_COM_IMAGENS
        if url.startswith(('http://', 'https://')):
            copia = f'{obra}_imagens/{p.id}.jpg'
            if liberada and (raiz / copia).exists():
                url = settings.IMAGENS_URL + copia
        elif url:
            url = settings.IMAGENS_URL + url if liberada else ''
        urls.append(url)
    return urls


def marca_pagina(el, url):
    """Põe o marcador no lugar do <pb> ou, na folha de rosto, antes do <titlePage>."""
    rosto = nome(el) == 'titlePage'
    n = 'folha de rosto' if rosto else el.get('n', '?')
    caixa = etree.Element('span', {'class': 'page-break-indicator'})
    etree.SubElement(caixa, 'span', {'class': 'page-separator'})
    marca = etree.SubElement(caixa, 'span', {
        'id': (not rosto and el.get(XML_ID)) or 'pagina_' + n.replace(' ', '_'),
        'class': 'marcador-pagina', 'data-pagina-numero': n})
    if url:
        marca.set('data-origem' if url.startswith('http') else 'data-facs', url)
    if rosto:
        marca.text = f'[{n}] '
        el.addprevious(caixa)
        return
    real = el.get('nReal')
    if real:
        marca.set('data-pagina-real', real)
    marca.text = f'[p. {n}, recte {real}] ' if real else f'[p. {n}] '
    pai = nome(el.getparent())
    if pai == 'list':
        fora = etree.Element('li', {'class': 'quebra-pagina'})
        fora.append(caixa)
    elif pai == 'table':
        fora = etree.Element('tr', {'class': 'quebra-pagina'})
        etree.SubElement(fora, 'td', {'colspan': '99'}).append(caixa)
    else:
        fora = caixa
    fora.tail = el.tail
    el.tail = None
    el.getparent().replace(el, fora)


def slug_do_termo(term):
    ref = term.get('ref')
    if ref:
        return ref.split('/')[-1].replace('entry_', '').split('_sense')[0]
    return slugify(term.get('lemma') or (term.text or '').strip())


def texto_do_titulo(head):
    """Texto do <head>, sem as notas e com os espaços normalizados."""
    partes = []

    def coletar(el):
        if el.text:
            partes.append(el.text)
        for filho in el:
            if nome(filho) != 'note':
                coletar(filho)
            if filho.tail:
                partes.append(filho.tail)

    coletar(head)
    return ' '.join(''.join(partes).split())


def rotulo_da_secao(div):
    titulos = [t for t in (texto_do_titulo(h) for h in div.findall(f'{TEI}head')) if t]
    if titulos:
        return ' — '.join(titulos)
    rotulo = (div.get('type') or 'seção').replace('_', ' ')
    rotulo = rotulo[:1].upper() + rotulo[1:]
    return f"{rotulo} {div.get('n')}" if div.get('n') else rotulo


def sumario(texto):
    """Árvore das <div> do texto, com o id de cada uma no HTML.

    A <div> sem xml:id recebe um id posicional (sec-1, sec-1-2...), que só existe
    no HTML: os XML não são alterados. Esse id muda se a estrutura do XML mudar.
    """
    def percorrer(el, nos, prefixo):
        for filho in el.iterchildren(etree.Element):
            if nome(filho) == 'div':
                ident = filho.get(XML_ID)
                numero = f'{prefixo}-{len(nos) + 1}'
                if not ident:
                    ident = 'sec' + numero
                    filho.set(XML_ID, ident)
                no = {'id': ident, 'rotulo': rotulo_da_secao(filho), 'filhos': []}
                nos.append(no)
                percorrer(filho, no['filhos'], numero)
            elif nome(filho) not in ('note', 'head'):
                percorrer(filho, nos, prefixo)

    raiz = []
    percorrer(texto, raiz, '')
    return raiz


# Elementos que formam um trecho da busca. Cada texto pertence ao trecho mais
# interno que o contém: num <p> com <s>, o trecho é a frase; a nota é um trecho
# à parte, fora do parágrafo em que está.
UNIDADES = {
    'p', 's', 'head', 'note', 'item', 'entry', 'cell', 'l',
    'titlePart', 'byline', 'docAuthor', 'docImprint', 'docDate', 'docEdition',
    'signed', 'salute', 'dateline', 'trailer', 'argument',
}


def trechos(texto, secoes):
    """Lista os trechos do texto, na ordem, para o índice da busca.

    Cada trecho é um dicionário com ancora, tipo, pagina, secao e texto. O trecho
    sem xml:id recebe um id posicional (tr-1, tr-2...), que vai para o HTML.
    Chamar antes de converter os <pb> e depois de sumario(), que dá id às <div>.
    """
    rotulos = {}

    def guardar(nos):
        for no in nos:
            rotulos[no['id']] = no['rotulo']
            guardar(no['filhos'])

    guardar(secoes)

    lista, pagina = [], ['']

    def visitar(el, atual, secao):
        n = nome(el)
        if n == 'pb':
            pagina[0] = el.get('n', '?')
            # Página marcada no começo do trecho: o trecho é da página nova.
            if atual is not None and not ''.join(atual['partes']).strip():
                atual['pagina'] = pagina[0]
        elif n == 'titlePage':
            pagina[0] = 'folha de rosto'
        elif n == 'div':
            secao = el.get(XML_ID) or secao
        if n in UNIDADES:
            atual = {'el': el, 'tipo': n, 'pagina': pagina[0],
                     'secao': rotulos.get(secao, ''), 'partes': []}
            lista.append(atual)
        if el.text and atual is not None:
            atual['partes'].append(el.text)
        for filho in el.iterchildren(etree.Element):
            visitar(filho, atual, secao)
            if filho.tail and atual is not None:
                atual['partes'].append(filho.tail)

    visitar(texto, None, None)

    resultado = []
    for item in lista:
        conteudo = ' '.join(''.join(item.pop('partes')).split())
        el = item.pop('el')
        if not conteudo:
            continue
        if not el.get(XML_ID):
            el.set(XML_ID, f'tr-{len(resultado) + 1}')
        resultado.append({'ancora': el.get(XML_ID), 'texto': conteudo, **item})
    return resultado


def converter(caminho_xml, slugs_verbetes):
    """Devolve o HTML da obra, o sumário (seções aninhadas) e os trechos da busca."""
    arvore = etree.parse(str(caminho_xml))
    etree.strip_tags(arvore, etree.Comment, etree.ProcessingInstruction)
    texto = arvore.find(f'.//{TEI}text')
    if texto is None:
        return '<p>(Sem conteúdo na seção TEI text)</p>', [], []

    secoes = sumario(texto)
    lista_trechos = trechos(texto, secoes)

    pags = [el for el in texto.iter(f'{TEI}pb', f'{TEI}titlePage')
            if nome(el) == 'pb' or el.get('facs')]
    urls = imagens(caminho_xml)
    if len(pags) != len(urls):
        raise ValueError(f'{len(pags)} páginas marcadas, mas {len(urls)} imagens')
    for el, url in zip(pags, urls):
        marca_pagina(el, url)

    # Só há link quando o verbete existe.
    for term in list(texto.iter(f'{TEI}term')):
        slug = slug_do_termo(term)
        if slug in slugs_verbetes:
            term.tag = f'{TEI}a'
            term.set('href', url_dicionario('verbetes:detalhe', slug))

    # Títulos: o nível depende de quantos <div> os contêm.
    for head in list(texto.iter(f'{TEI}head')):
        pai = nome(head.getparent())
        if pai == 'list':
            head.tag = 'div'
        elif pai == 'table':
            head.tag = 'caption'
        else:
            nivel = sum(1 for _ in head.iterancestors(f'{TEI}div'))
            head.tag = f'h{min(6, 2 + max(1, nivel))}'
        for a in list(head.attrib):
            if a != XML_ID:
                del head.attrib[a]
        head.set('class', 'tei-head')

    # <list>: o título fica fora do <ul>.
    for lista in list(texto.iter(f'{TEI}list')):
        tipo, lid = lista.get('type'), lista.get(XML_ID)
        ul = etree.Element('ul', {'class': 'tei-list'})
        ul.text = '\n'
        for filho in list(lista):
            if not (filho.tag == 'div' and filho.get('class') == 'tei-head'):
                ul.append(filho)
        lista.append(ul)
        lista.tag = 'div'
        lista.attrib.clear()
        lista.set('class', f'tei-lista tei-lista-{slugify(tipo)}' if tipo else 'tei-lista')
        if lid:
            lista.set('id', lid)

    for el in list(texto.iter(etree.Element)):
        if not el.tag.startswith(TEI):
            if XML_ID in el.attrib:
                el.set('id', el.attrib.pop(XML_ID))
            continue
        n, attrs = nome(el), dict(el.attrib)
        el.attrib.clear()
        el.tag = MAPA.get(n, 'span')
        if n == 'row' and attrs.get('role'):
            el.set('data-role', attrs['role'])
        if n == 'cell':
            if 'label' in (attrs.get('role'), el.getparent().get('data-role')):
                el.tag = 'th'
            for a, b in (('rows', 'rowspan'), ('cols', 'colspan')):
                if attrs.get(a):
                    el.set(b, attrs[a])
        el.set('class', CLASSE_FIXA.get(n, f'tei-{n}'))
        if XML_ID in attrs:
            el.set('id', attrs[XML_ID])
        if XML_LANG in attrs:
            el.set('lang', {'lat': 'la'}.get(attrs[XML_LANG], attrs[XML_LANG]))
        if 'href' in attrs:
            el.set('href', attrs['href'])

    for p in list(texto.iter('p')):
        if any(d is not p and d.tag in BLOCOS for d in p.iter(etree.Element)):
            p.tag = 'div'
    etree.cleanup_namespaces(texto)
    # Sem pretty_print, que poderia inserir espaços no texto.
    html = etree.tostring(texto, method='html', encoding='unicode', with_tail=False)
    return html, secoes, lista_trechos
