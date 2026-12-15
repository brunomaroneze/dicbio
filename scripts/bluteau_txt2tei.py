"""
Etapa 2 da conversão do Bluteau (Vocabulario Portuguez e Latino) para TEI: TXT -> TEI.

Entrada: corpus_digital/obras/bluteauintegral.txt (um verbete por linha) e o mapa de páginas
gerado por scripts/bluteau_mapa_paginas.py. Saída: um XML por volume.

Marcação (só estrutura; a transcrição não é alterada):
  - cada linha do TXT -> <entry>; a cabeça (até o primeiro ".", "(", "," ou ":", aceitando
    variantes ligadas por "ou") -> <form>;
  - o resto do verbete é dividido nos "§" (quebras de parágrafo do TXT) -> um <sense> por trecho,
    como no Vandelli ("mesmo que não seja de fato uma segunda acepção");
  - "{ ... }" (abonações de autores portugueses) -> <cit type="abonacao"><quote>...</quote></cit>;
    um "§" dentro da abonação (versos) -> <lb/>;
  - <pb n facs/> no ponto indicado pelo mapa; páginas sem âncora ou de baixa confiança recebem
    <!-- REVISAR --> (as sem âncora ficam numa posição estimada).
  - As linhas iniciadas por "* " (verbetes do Supplemento, vols. 9-10) são excluídas dos vols. 1-8.
Não atribui xml:id (isso é feito depois da conferência).

Uso:
  python scripts/bluteau_txt2tei.py --volume 1 --linhas 1-4349 \
      --mapa corpus_digital/obras/bluteau01_paginas.csv \
      --saida corpus_digital/obras/bluteau01.xml
"""
import argparse
import csv
import re
import unicodedata
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
OBRAS = RAIZ / "corpus_digital" / "obras"
CACHE = OBRAS / "bluteau_ia"
PB = ""  # marcador provisório da posição de um <pb/>

# volume: (letras, ano). Só entram aqui volumes cuja folha de rosto foi conferida na imagem;
# local e oficina mudam nos vols. 5-10 (o cabeçalho precisará de ajuste).
VOLUMES = {
    1: ("A", "1712"),
}

PALAVRA = r"[^\s.,(:;{§*]+(?: [^\s.,(:;{§*]+){0,7}"
# palavras que abrem a definição quando a cabeça não termina em ponto no TXT
INICIO_DEFINICAO = {"He", "Derivase", "Deriva-se", "Cousa", "Val", "Termo", "Tomase", "Toma-se",
                    "Diz-se", "Dizse", "Chamaõ", "Chamão", "Assim", "Nome", "Lugar", "Especie"}
FORMA = re.compile(rf"^({PALAVRA}(?:,? ou {PALAVRA})*)(?=[.,(:;]|$)")


def esc(s):
    return escape(s, quote=False)


def facs(vol, folha):
    return f"https://archive.org/download/002994-{vol:02d}-completo/page/n{folha}.jpg"


def ler_mapa(caminho):
    with open(caminho, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def posicoes_pb(mapa, linhas_txt):
    """Lista de (linha, deslocamento, folha, revisar) em ordem; estima as folhas sem âncora
    no meio do texto entre as âncoras vizinhas."""
    ancoradas = [r for r in mapa if r["linha_txt"]]
    ultima = int(ancoradas[-1]["folha"])
    linhas_ord = sorted(linhas_txt)
    res = []
    for idx, r in enumerate(mapa):
        folha = int(r["folha"])
        if folha > ultima:
            break
        if r["linha_txt"]:
            conf = float(r["confianca"] or 0)
            rev = "posição do pb incerta (confiança %.2f)" % conf if conf < 0.5 else ""
            res.append([int(r["linha_txt"]), int(r["desloc"]), folha, rev])
            continue
        # sem âncora: ponto médio entre a âncora anterior e a seguinte
        a = res[-1] if res else [linhas_ord[0], 0]
        b = next(x for x in mapa[idx + 1:] if x["linha_txt"])
        la, lb = a[0], int(b["linha_txt"])
        entre = [n for n in linhas_ord if la <= n <= lb]
        n = entre[len(entre) // 2]
        desl = 0 if n != la else a[1] + 1
        res.append([n, desl, folha, "pb sem âncora no OCR; posição estimada"])
    return res


def inserir_marcadores(linha, desls):
    """Insere PB nos deslocamentos (em ordem decrescente para não alterar os anteriores).
    Ajusta para o início da palavra, se cair no meio de uma."""
    for d in sorted(desls, reverse=True):
        while 0 < d < len(linha) and not linha[d - 1].isspace() and linha[d - 1] not in "§{}":
            d -= 1
        linha = linha[:d] + PB + linha[d:]
    return linha


class Saida:
    def __init__(self, pbs):
        self.pbs = iter(pbs)

    def texto(self, s):
        out = []
        for i, parte in enumerate(s.split(PB)):
            if i:
                out.append(self.pb_xml(next(self.pbs)))
            out.append(esc(parte))
        return "".join(out)

    @staticmethod
    def pb_xml(pb):
        folha, n, vol, rev = pb
        r = f'<!-- REVISAR: {rev} -->' if rev else ""
        return f'{r}<pb n="{n}" facs="{facs(vol, folha)}"/>'


# Rótulos de uso: "(Termo de Medico.)", "(Termos de Medicos, Cirurgioens, & c.)" e, sem
# parênteses, "Termo de navio." (só com maiúscula e preposição, para não pegar "termo" comum).
USG_PAR = r"(?<=\()(?:Termos?|termos?) [^()§{}]{2,60}?(?=\))"
USG_SEM = r"(?<![(\w])Termos? (?:de|da|do|dos|das) [^.()§{}]{2,40}?\."
# Remissões: "Vid." + alvo até o ponto (o ponto final fica fora do <xr>).
XR = r"Vid\.\s*[^.§{}]{1,70}?(?=\.|§|\{|$)"
MARCAS = re.compile(rf"(?P<usg>{USG_PAR}|{USG_SEM})|(?P<xr>{XR})")
XR_FIXAS = ("no seu lugar", "nos seus lugares", "no seo lugar", "nos seos lugares", "na palavra ",
            "no seu proprio lugar", "em seu lugar")
ENTRADAS = set()  # cabeças de todo o TXT, normalizadas (preenchido em main)


def sem_acento(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def remissao_valida(texto):
    """"Vid. Abrigo" é remissão a outro verbete; "Vid. Mon. Lusit." é referência bibliográfica.
    Aceita alvo que começa com maiúscula e é cabeça de algum verbete, ou fórmula fixa."""
    alvo = texto[4:].strip().replace(PB, "")
    if alvo.startswith(XR_FIXAS):
        return True
    m = re.match(r"[^\s,;:&]+", alvo)
    return bool(m) and m.group()[:1].isupper() and sem_acento(m.group()) in ENTRADAS


def marcar(t, out):
    """Texto de um trecho com <usg type="dom"> e <xr type="see"> marcados."""
    partes, cursor = [], 0
    for m in MARCAS.finditer(t):
        if m.group("xr") and not remissao_valida(m.group()):
            continue
        fim = m.end()
        while fim > m.start() and t[fim - 1] in " ,;:":  # "Vid. Destra, ..." -> sem a vírgula
            fim -= 1
        partes.append(out.texto(t[cursor:m.start()]))
        if m.group("usg"):
            partes.append(f'<usg type="dom">{out.texto(t[m.start():fim])}</usg>')
        else:
            partes.append(f'<xr type="see">{out.texto(t[m.start():fim])}</xr>')
        cursor = fim
    partes.append(out.texto(t[cursor:]))
    return "".join(partes)


def segmentos(corpo, log, nlinha):
    """Divide o corpo do verbete em trechos de <sense>; cada trecho é uma lista de
    ("txt", s) e ("cit", s). Os "§" dentro de { } não dividem."""
    # pares de chaves equilibrados
    pares, pilha = {}, []
    for i, c in enumerate(corpo):
        if c == "{":
            pilha.append(i)
        elif c == "}" and pilha:
            pares[pilha.pop()] = i
    if pilha or corpo.count("}") != len(pares):
        log.append(f"linha {nlinha}: chaves desequilibradas (mantidas como texto)")
    sens, atual, buf, i = [], [], [], 0
    while i < len(corpo):
        c = corpo[i]
        if c == "{" and i in pares:
            if buf:
                atual.append(("txt", "".join(buf))); buf = []
            atual.append(("cit", corpo[i + 1:pares[i]]))
            i = pares[i] + 1
            continue
        if c == "§":
            if buf:
                atual.append(("txt", "".join(buf))); buf = []
            sens.append(atual); atual = []
        else:
            buf.append(c)
        i += 1
    if buf:
        atual.append(("txt", "".join(buf)))
    sens.append(atual)
    # trechos vazios (p. ex. "§§") somem; o marcador de página não pode sumir
    return [s for s in sens if any(t.strip() or PB in t for _, t in s)]


def verbete_xml(linha, nlinha, out, log):
    pb_antes = ""
    while linha.startswith(PB):
        pb_antes += out.texto(PB)
        linha = linha[1:]
    m = FORMA.match(linha)
    if m:
        fim = m.end()
        palavras = m.group(1).split()
        corte = next((i for i, w in enumerate(palavras) if i and w in INICIO_DEFINICAO), None)
        if corte is None and len(palavras) > 1 and palavras[0][:1].islower() and palavras[1][:1].isupper():
            corte = 1  # "abanîco Leque." -> cabeça "abanîco" (falta o ponto no TXT)
        if corte is not None:  # "aragonès Cousa de Aragaõ" -> cabeça "aragonès"
            fim = len(" ".join(palavras[:corte]))
        elif len(palavras) > 3 and not linha[fim:fim + 1] == ".":
            fim = len(palavras[0])  # frase longa sem ponto: provavelmente já é a definição
        if fim < len(linha) and linha[fim] == ".":
            fim += 1
        forma, corpo = linha[:fim], linha[fim:]
    else:
        log.append(f"linha {nlinha}: cabeça não reconhecida: {linha[:40]!r}")
        forma, corpo = linha.split(" ", 1)[0], " " + linha.split(" ", 1)[1] if " " in linha else ""
    partes = [f"{pb_antes}<entry>", f"<form>{out.texto(forma.strip())}</form>"]
    for sen in segmentos(corpo, log, nlinha):
        xml = []
        for tipo, t in sen:
            if tipo == "txt":
                xml.append(marcar(t, out))
            else:
                q = "<lb/>".join(out.texto(v) for v in t.strip().split("§"))
                xml.append(f'<cit type="abonacao"><quote>{q}</quote></cit>')
        partes.append("<sense>" + "".join(xml).strip() + "</sense>")
    partes.append("</entry>")
    return "\n            ".join(partes)


CABECALHO = """<?xml version='1.0' encoding='UTF-8'?>
<?xml-model href="tei_dhtb.rng" schematypens="http://relaxng.org/ns/structure/1.0" type="application/xml"?>
<TEI xmlns="http://www.tei-c.org/ns/1.0">
  <teiHeader>
    <fileDesc>
      <titleStmt>
        <title>"Vocabulario Portuguez e Latino" de Bluteau, volume {vol} ({letras}): Transcrição
          digital</title>
      </titleStmt>
      <publicationStmt>
        <p>Transcrito para uso do projeto Dicionário Histórico de Termos da Biologia
          (https://dicbio.org/), coordenado pelo Prof. Dr. Bruno Oliveira Maroneze.</p>
      </publicationStmt>
      <sourceDesc>
        <bibl><author>BLUTEAU, Raphael</author>. <title>Vocabulario Portuguez e Latino</title>.
          <biblScope unit="volume">{vol}</biblScope> ({letras}). <pubPlace>Coimbra</pubPlace>: No
          Collegio das Artes da Companhia de Jesu, <date when="{ano}">{ano}</date>. Disponível em:
          https://archive.org/details/002994-{vol:02d}-completo.</bibl>
      </sourceDesc>
    </fileDesc>
    <encodingDesc>
      <editorialDecl>
        <p>O texto dos verbetes provém da transcrição integral da obra publicada no Corpus
          Lexicográfico do Português (DICIweb), copiada do site em formato TXT (arquivo
          bluteauintegral.txt) e cedida ao projeto. O site não é atualizado desde 2011 e não traz
          informação sobre licença de uso. A transcrição já substituía o s longo (ſ) por s e não
          registra itálicos, versaletes nem a paginação. A ortografia foi mantida como está no TXT.
          Alguns trechos de navegação do site que ficaram no meio do texto copiado foram
          excluídos; num desses pontos, o fim do verbete "arma" foi perdido na cópia.</p>
        <p>No TXT, cada verbete ocupa uma linha. Cada um foi marcado com o elemento
            <gi>entry</gi>, com a cabeça no elemento <gi>form</gi> (incluídas as variantes ligadas
          por "ou"). O texto do verbete foi dividido nas quebras de parágrafo do TXT (sinal §); cada
          trecho foi marcado com o elemento <gi>sense</gi>, mesmo quando não se trata de uma nova
          acepção (frases, exemplos e subentradas também começam novo parágrafo). As abonações de
          autores portugueses, que no TXT vêm entre chaves, foram marcadas com os elementos
            <gi>cit</gi> (com <att>type</att> "abonacao") e <gi>quote</gi>; a referência
          bibliográfica ainda está dentro de <gi>quote</gi>. Dentro das abonações, o sinal § (quebra
          de verso) foi marcado com <gi>lb</gi>. Essa marcação foi feita automaticamente (script
          scripts/bluteau_txt2tei.py) e ainda não foi conferida.</p>
        <p>Também foram marcados automaticamente: os rótulos de domínio ("Termo de Medico", "Termo
          Forense" etc.), com o elemento <gi>usg</gi> e o atributo <att>type</att> "dom"; e as
          remissões a outros verbetes ("Vid. Abrigo", "Vid. no seu lugar"), com o elemento
            <gi>xr</gi> e o atributo <att>type</att> "see". Só se marcou como remissão o "Vid." seguido
          de uma palavra com maiúscula que é cabeça de algum verbete, ou de uma fórmula como "no seu
          lugar"; as remissões a obras ("Vid. Mon. Lusit.") ficaram sem marcação.</p>
        <p>Em alguns verbetes, o TXT traz duas formas da cabeça separadas por ".*" (por exemplo,
          "abbâde.* abbade"), correspondentes à cabeça em versal e à sua repetição com acento no
          impresso ("ABBADE, Abbâde."). O asterisco foi mantido como está no TXT.</p>
        <p>Os verbetes do Supplemento (volumes 9 e 10), que no TXT aparecem intercalados na ordem
          alfabética e marcados com asterisco, não fazem parte deste arquivo.</p>
        <p>As quebras de página (<gi>pb</gi>) foram localizadas automaticamente, alinhando o TXT
          com o OCR das imagens do Internet Archive (script scripts/bluteau_mapa_paginas.py); a
          posição pode variar em uma ou duas palavras. As quebras de posição incerta estão
          precedidas do comentário "REVISAR". Quando uma palavra se divide entre duas páginas, o
          elemento <gi>pb</gi> foi incluído antes da palavra, de modo a não quebrá-la.</p>
        <p>O atributo <att>n</att> de <gi>pb</gi> traz o número impresso da página, mas por ora
          esse número é provisório: foi lido automaticamente no OCR e completado pela sequência
          (arquivo bluteau{vol:02d}_paginas.csv, coluna "origem_pagina"). A paginação impressa
          deste volume é irregular (por exemplo, a imagem n430 traz o número 323 e a n621, o 547),
          e os números ainda devem ser conferidos nas imagens.</p>
        <p>As imagens (fac-símiles) das páginas são as da Biblioteca Brasiliana Guita e José
          Mindlin (USP), reproduzidas no repositório digital Internet Archive (item
          002994-{vol:02d}-completo), com a marca de domínio público. O URL de cada imagem segue o padrão
            <code>https://archive.org/download/002994-{vol:02d}-completo/page/nXXX.jpg</code>, onde
            <code>XXX</code> é o número sequencial da imagem no item, a partir de 0. Cada elemento
            <gi>pb</gi>, bem como o elemento <gi>titlePage</gi>, contém o atributo <att>facs</att>
          com o URL da imagem correspondente.</p>
        <p>Os textos preliminares do volume (dedicatória, poemas, licenças, prólogo, catálogos de
          autores e abreviaturas) foram incluídos a partir do OCR do Internet Archive, sem revisão:
          o s longo aparece quase sempre como f, há muitas palavras estropiadas, as vinhetas e
          capitulares viraram sequências de letras sem sentido, e as páginas em que o OCR é quase
          todo ilegível estão precedidas do comentário "REVISAR". Cada linha do OCR foi
          marcada como <gi>p</gi>, e as palavras partidas no fim da linha foram juntadas. As
          páginas sem numeração impressa têm, no atributo <att>n</att>, a indicação "não numerada"
          seguida de um número sequencial. Esses textos devem ser revistos na conferência.</p>
      </editorialDecl>
      <projectDesc>
        <p>Este arquivo foi produzido para uso no projeto "Dicionário Histórico de Termos da
          Biologia", acessível pelo site https://dicbio.org/.</p>
      </projectDesc>
    </encodingDesc>
  </teiHeader>
  <text>
"""

ROSTO_V1 = """    <front>
      <titlePage facs="{facs}">
        <docTitle>
          <titlePart type="main">VOCABULARIO PORTUGUEZ, E LATINO,</titlePart>
          <titlePart type="desc">AULICO, ANATOMICO, ARCHITECTONICO, BELLICO, BOTANICO, Brasilico,
            Comico, Critico, Chimico, Dogmatico, Dialectico, Dendrologico, Ecclesiastico,
            Etymologico, Economico, Florifero, Forense, Fructifero, Geographico, Geometrico,
            Gnomonico, Hydrographico, Homonymico, Hierologico, Ichtyologico, Indico, Isagogico,
            Laconico, Liturgico, Lithologico, Medico, Musico, Meteorologico, Nautico, Numerico,
            Neoterico, Ortographico, Optico, Ornithologico, Poetico, Philologico, Pharmaceutico,
            Quidditativo, Qualitativo, Quantitativo, Rethorico, Rustico, Romano; Symbolico,
            Synonimico, Syllabico, Theologico, Terapteutico, Technologico, Uranologico,
            Xenophonico, Zoologico, AUTORIZADO COM EXEMPLOS DOS MELHORES ESCRITORES PORTUGUEZES, E
            LATINOS; E OFFERECIDO A ELREY DE PORTUGUAL, D. JOAÕ V.</titlePart>
        </docTitle>
        <byline>PELO PADRE <docAuthor>D. RAPHAEL BLUTEAU</docAuthor> CLERIGO REGULAR, DOUTOR NA
          SAGRADA Theologia, Prêgador da Raynha de Inglaterra, Henriqueta Maria de França, &amp;
          Calificador no sagrado Tribunal da Inquisiçaõ de Lisboa.</byline>
        <docImprint><pubPlace>COIMBRA</pubPlace> No Collegio das Artes da Companhia de JESU Anno de
            <docDate when="1712">1712</docDate>. Com todas as licenças necessarias.</docImprint>
      </titlePage>
{preliminares}
    </front>
"""


# Textos preliminares: (primeira folha, última folha, div/@type), conferidos nas imagens.
PRELIMINARES = {
    # o "_" vira espaço no sumário do site
    1: [(5, 11, "dedicatória"), (12, 21, "elogios"), (22, 25, "licenças"), (26, 29, "outros_elogios"),
        (30, 73, "prólogo"), (74, 92, "catálogo_dos_autores_portugueses"),
        (93, 97, "catálogo_por_matérias"), (98, 105, "abreviaturas_dos_livros_portugueses"),
        (106, 116, "notícia_dos_autores_latinos"), (117, 117, "abreviaturas_dos_autores_latinos")],
}


def ocr_paginas(vol):
    import gzip
    texto = gzip.decompress((CACHE / f"v{vol:02d}_hocr_searchtext.txt.gz").read_bytes()).decode("utf-8")
    indice = __import__("json").loads(
        gzip.decompress((CACHE / f"v{vol:02d}_hocr_pageindex.json.gz").read_bytes()).decode("utf-8"))
    return texto, indice


VOCABULARIO = set()  # palavras do TXT, normalizadas (preenchido em main)


def norm_ocr(w):
    s = sem_acento(w)
    for x, y in (("ſ", "s"), ("f", "s"), ("v", "u"), ("j", "i"), ("y", "i")):
        s = s.replace(x, y)
    return re.sub(r"[^a-z]", "", s)


def ilegivel(linhas):
    """Página cujo OCR é quase todo lixo (vinhetas, capitulares, falhas): menos da metade das
    palavras existe no vocabulário do próprio TXT."""
    palavras = [n for n in (norm_ocr(w) for w in " ".join(linhas).split()) if len(n) >= 3]
    boas = sum(1 for w in palavras if w in VOCABULARIO)
    return not palavras or boas < 0.5 * len(palavras)


def preliminares(vol, log):
    """<div>s dos textos preliminares, com o OCR do Internet Archive (sem revisão)."""
    if vol not in PRELIMINARES:
        return ""
    texto, indice = ocr_paginas(vol)
    saida, k = [], 0
    for ini, fim, tipo in PRELIMINARES[vol]:
        saida.append(f'      <div type="{tipo}">')
        for folha in range(ini, fim + 1):
            k += 1
            a, b = indice[folha][0], indice[folha][1]
            linhas = []
            for l in texto[a:b].split("\n"):
                l = re.sub(r"(\w)[-¬]\s+(\w)", r"\1\2", l).strip()  # palavra partida na linha
                if l:
                    linhas.append(l)
            saida.append(f'        <pb n="não numerada {k}" facs="{facs(vol, folha)}"/>')
            if linhas and ilegivel(linhas):
                saida.append("        <!-- REVISAR: OCR ilegível nesta página -->")
                log.append(f"folha {folha}: OCR ilegível")
            for l in linhas:
                saida.append(f"        <p>{esc(l)}</p>")
        saida.append("      </div>")
    return "\n".join(saida)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--txt", default=str(OBRAS / "bluteauintegral.txt"))
    ap.add_argument("--volume", type=int, required=True)
    ap.add_argument("--linhas", required=True)
    ap.add_argument("--mapa", required=True)
    ap.add_argument("--folha-rosto", type=int, default=4)
    ap.add_argument("--excluir", nargs="*", default=[],
                    help="intervalos de linhas que não são texto da obra (ex.: 3201-3212)")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    vol = a.volume
    letras, ano = VOLUMES[vol]

    ini, fim = (int(x) for x in a.linhas.split("-"))
    todas = Path(a.txt).read_text(encoding="utf-8").splitlines()
    linhas = {n: todas[n - 1].rstrip() for n in range(ini, fim + 1)
              if todas[n - 1].strip() and not todas[n - 1].lstrip().startswith("*")}
    for intervalo in a.excluir:
        i0, i1 = (int(x) for x in intervalo.split("-"))
        for n in range(i0, i1 + 1):
            linhas.pop(n, None)

    mapa = ler_mapa(a.mapa)
    pbs = posicoes_pb(mapa, linhas.keys())
    nums = {int(r["folha"]): r["pagina"] for r in mapa}
    por_linha = {}
    for n, d, folha, rev in pbs:
        por_linha.setdefault(n, []).append(d)
    for n, ds in por_linha.items():
        linhas[n] = inserir_marcadores(linhas[n], ds)
    out = Saida([(folha, nums[folha], vol, rev) for _, _, folha, rev in pbs])

    for l in todas:
        VOCABULARIO.update(norm_ocr(w) for w in l.split())
    for l in todas:  # cabeças de todos os volumes, para validar as remissões "Vid."
        m = re.match(r"\*?\s*([^\s.,(:;{§*]+)", l)
        if m:
            ENTRADAS.add(sem_acento(m.group(1)))
    log = []
    corpo = []
    for n in sorted(linhas):
        corpo.append("          " + verbete_xml(linhas[n], n, out, log))

    xml = CABECALHO.format(vol=vol, letras=letras, ano=ano)
    if vol == 1:
        xml += ROSTO_V1.format(facs=facs(vol, a.folha_rosto), preliminares=preliminares(vol, log))
    xml += "    <body>\n"
    xml += f'      <div type="letra" n="{letras}">\n'
    xml += "\n".join(corpo) + "\n"
    xml += "      </div>\n    </body>\n  </text>\n</TEI>\n"
    restantes = sum(1 for _ in out.pbs)
    if restantes:
        log.append(f"ATENÇÃO: {restantes} <pb> não inseridos")
    Path(a.saida).write_text(xml, encoding="utf-8")
    print(f"{len(linhas)} verbetes, {len(pbs)} <pb> -> {a.saida}")
    for l in log:
        print(" ", l)


if __name__ == "__main__":
    main()
