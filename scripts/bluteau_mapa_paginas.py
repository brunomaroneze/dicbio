"""
Etapa 1 da conversão do Bluteau (Vocabulario Portuguez e Latino) para TEI:
mapa de páginas.

O texto-base é corpus_digital/obras/bluteauintegral.txt (um verbete por linha), que não
traz paginação. As imagens e o OCR estão no Internet Archive (itens 002994-NN-completo).
Este script localiza no TXT o ponto em que começa cada página (folha) do OCR:

  1. normaliza o TXT e o OCR em "tokens" (minúsculas, sem acentos, ſ/f, u/v, i/j/y fundidos,
     sem pontuação), juntando no OCR as palavras partidas por hífen de fim de linha;
  2. para cada folha, os trigramas das primeiras palavras do OCR votam na posição do TXT
     (deslocamento) em que a página começa, numa janela adiante da página anterior;
  3. recua palavra a palavra enquanto o OCR e o TXT coincidirem (aproximadamente), para
     pegar o início real da página; se a 1.ª palavra do OCR for o fim de uma palavra
     partida entre páginas, o <pb/> fica antes da palavra inteira (critério do projeto).

Saída: CSV com volume, folha (índice n do Internet Archive), número de página impresso,
linha do TXT (1-based), deslocamento do caractere na linha, votos e método. As folhas sem
âncora segura ficam com linha vazia, para conferência.

Uso:
  python scripts/bluteau_mapa_paginas.py --volume 1 --linhas 1-4349 --folha-inicial 118 \
      --saida corpus_digital/obras/bluteau01_paginas.csv
O OCR baixado fica em corpus_digital/obras/bluteau_ia/ (ignorado pelo git).
"""
import argparse
import bisect
import csv
import difflib
import gzip
import json
import re
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
OBRAS = RAIZ / "corpus_digital" / "obras"
CACHE = OBRAS / "bluteau_ia"


def item_id(vol):
    return f"002994-{vol:02d}-completo"


def baixar(vol, sufixo):
    """Baixa (uma vez) um arquivo do item do Internet Archive para o cache."""
    CACHE.mkdir(exist_ok=True)
    destino = CACHE / f"v{vol:02d}{sufixo}"
    if not destino.exists():
        # o nome do arquivo no item usa "002994-NN_COMPLETO"
        url = f"https://archive.org/download/{item_id(vol)}/002994-{vol:02d}_COMPLETO{sufixo}"
        print("baixando", url)
        with urllib.request.urlopen(url) as r:
            destino.write_bytes(r.read())
    return destino


def ler(caminho):
    dados = caminho.read_bytes()
    if caminho.suffix == ".gz":
        dados = gzip.decompress(dados)
    return dados.decode("utf-8")


def norm(palavra):
    s = unicodedata.normalize("NFD", palavra)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    for a, b in (("ſ", "s"), ("f", "s"), ("v", "u"), ("j", "i"), ("y", "i")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z]", "", s)


def tokens_txt(linhas, numeros):
    """Tokens do TXT com a posição (n.º da linha, deslocamento) de cada um."""
    toks, pos = [], []
    for n, linha in zip(numeros, linhas):
        for m in re.finditer(r"[^\s§{}]+", linha):
            t = norm(m.group())
            if t:
                toks.append(t)
                pos.append((n, m.start()))
    return toks, pos


def tokens_ocr(texto):
    texto = re.sub(r"(\w)[-¬]\s+(\w)", r"\1\2", texto)  # palavra partida no fim da linha
    return [t for t in (norm(w) for w in texto.split()) if t]


def numeros_lidos(texto):
    """Números de 1 a 3 algarismos nas duas primeiras linhas do OCR da página (onde fica o
    número impresso, junto ao título corrente)."""
    linhas = [l.split() for l in texto.split("\n")[:2] if l.split()]
    pontas = [w for l in linhas for w in (l[0], l[-1])]
    return {int(m.group()) for w in pontas for m in [re.fullmatch(r"\d{1,3}", w.strip(".,;:'\"“”»«|()"))] if m}


def numerar(saida, leituras):
    """Número impresso de cada página. O page_numbers.json do Internet Archive não é confiável
    (no vol. 1, a folha 430 traz impresso 323 e o Archive dá 313). Regra: segue a sequência
    (anterior + 1); aceita a leitura do OCR que confirma a sequência; aceita um salto só se a
    leitura do OCR for confirmada (mesmo deslocamento número - folha) numa das 25 páginas
    seguintes. A coluna origem_pagina
    diz de onde veio o número; os números devem ser conferidos nas imagens."""
    ant = None
    for i, linha in enumerate(saida):
        f = linha["folha"]
        lidos = leituras.get(f, set())
        esperado = ant + 1 if ant is not None else (min(lidos) if lidos else 1)
        n, origem = esperado, "sequência"
        if esperado in lidos:
            origem = "OCR"
        else:
            for r in sorted(lidos):
                if r == esperado or r < 10 or abs(r - esperado) > 40:
                    continue
                # mesmo deslocamento (número - folha) lido de novo numa das 25 páginas seguintes
                if any((r + k) in leituras.get(f + k, set()) for k in range(1, 26)):
                    n, origem = r, "OCR (salto confirmado)"
                    break
        linha["pagina"], linha["origem_pagina"] = n, origem
        ant = n


def parecido(a, b, minimo=0.7):
    return difflib.SequenceMatcher(None, a, b).ratio() >= minimo


def semelhante(o, t):
    """Token do OCR ~ token do TXT; aceita o fim de palavra partida (OCR "lepno" ~ "calepino")."""
    if parecido(o, t):
        return True
    return len(o) >= 2 and len(t) > len(o) and parecido(o, t[-len(o):], 0.6)


def inicio_pagina(O, T, i, k, letras):
    """Sabendo que O[i] corresponde a T[k], acha o token do TXT correspondente ao 1.º token
    do corpo da página no OCR. Alinhamento de edição dos dois trechos lidos de trás para
    a frente: o TXT anterior pode sobrar (é a página anterior) e os primeiros tokens do OCR
    podem ser pulados a custo baixo (cabeçalho: "A", número da página, reclamo)."""
    X = O[:i][::-1]                       # OCR, do token i-1 para trás
    Y = T[max(0, k - i - 40):k][::-1]     # TXT, do token k-1 para trás
    SUB, GAP, GAPX, PULO = 0.5, 1.0, 0.45, 0.6
    n, m = len(X), len(Y)
    INF = float("inf")
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0.0
    for a in range(n + 1):
        for b in range(m + 1):
            v = D[a][b]
            if v == INF:
                continue
            if a < n and b < m:
                c = 0.0 if semelhante(X[a], Y[b]) else SUB
                if v + c < D[a + 1][b + 1]:
                    D[a + 1][b + 1] = v + c
            # token do OCR sem par no TXT: o impresso repete a entrada ("ANTEPARO, Antepâro.")
            # e o TXT só traz uma forma; e o OCR tem ruído ("»"); por isso custa pouco
            if a < n and v + GAPX < D[a + 1][b]:
                D[a + 1][b] = v + GAPX
            if b < m:
                # palavra do TXT ausente no OCR: barato se curta ("ou", "a"), que o OCR cola
                g = 0.3 if len(Y[b]) <= 2 else GAP
                if v + g < D[a][b + 1]:
                    D[a][b + 1] = v + g
    # fim: todo o OCR consumido, ou o resto dele (início da página) pulado como cabeçalho;
    # o TXT restante é texto da página anterior (grátis)
    # custo de pular os j primeiros tokens do OCR: o título corrente (até 3 letras, com a
    # inicial das palavras do volume, p. ex. "ARC", "A A") é barato; o resto, não
    pulo = [0.0]
    for j, t in enumerate(O[:i]):
        cabecalho = j < 3 and len(t) <= 3 and t[0] in letras
        pulo.append(pulo[-1] + (0.1 if cabecalho else PULO))
    melhor = None
    for a in range(n + 1):
        for b in range(m + 1):
            custo = D[a][b] + pulo[n - a]
            if melhor is None or custo < melhor[0] - 1e-9:
                melhor = (custo, a, b)
    _, a, b = melhor
    # b = n.º de tokens do TXT consumidos para trás a partir de k
    return k - b


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--txt", default=str(OBRAS / "bluteauintegral.txt"))
    ap.add_argument("--volume", type=int, required=True)
    ap.add_argument("--linhas", required=True, help="intervalo de linhas do TXT (ex.: 1-4349)")
    ap.add_argument("--suplemento", action="store_true",
                    help="usar só as linhas com * (vols. 9-10); por padrão elas são excluídas")
    ap.add_argument("--folha-inicial", type=int, required=True, help="folha da 1.ª página do dicionário")
    ap.add_argument("--folha-final", type=int, default=None)
    ap.add_argument("--excluir", nargs="*", default=[],
                    help="intervalos de linhas que não são texto da obra (ex.: 3201-3212)")
    ap.add_argument("--janela", type=int, default=6000, help="tokens adiante da página anterior")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()

    ini, fim = (int(x) for x in a.linhas.split("-"))
    todas = Path(a.txt).read_text(encoding="utf-8").splitlines()
    fora = set()
    for intervalo in a.excluir:
        i0, i1 = (int(x) for x in intervalo.split("-"))
        fora.update(range(i0, i1 + 1))
    sel = [(n, l) for n, l in enumerate(todas[ini - 1:fim], ini)
           if l.strip() and n not in fora and (l.lstrip().startswith("*") == a.suplemento)]
    numeros, linhas = zip(*sel)
    # iniciais das entradas do volume (para reconhecer o título corrente no OCR)
    letras = {norm(l.lstrip("* ")[:1]) for l in linhas} - {""}
    T, P = tokens_txt(linhas, numeros)

    tri = defaultdict(list)
    for i in range(len(T) - 2):
        tri[(T[i], T[i + 1], T[i + 2])].append(i)

    ocr = ler(baixar(a.volume, "_hocr_searchtext.txt.gz"))
    indice = json.loads(ler(baixar(a.volume, "_hocr_pageindex.json.gz")))
    paginas = json.loads(ler(baixar(a.volume, "_page_numbers.json")))["pages"]
    num_impresso = {p["leafNum"]: p.get("pageNumber") or "" for p in paginas}
    ultima = a.folha_final if a.folha_final is not None else len(indice) - 1

    saida = []
    leituras = {}
    anterior = 0
    for folha in range(a.folha_inicial, ultima + 1):
        ini_c, fim_c = indice[folha][0], indice[folha][1]
        O = tokens_ocr(ocr[ini_c:fim_c])[:120]
        votos = Counter()
        primeiro = {}
        for i in range(len(O) - 2):
            for p in tri.get((O[i], O[i + 1], O[i + 2]), ()):
                if anterior - 20 <= p <= anterior + a.janela:
                    d = p - i
                    votos[d] += 1
                    primeiro.setdefault(d, i)
        leituras[folha] = numeros_lidos(ocr[ini_c:fim_c])
        linha = {"volume": a.volume, "folha": folha, "pagina": "", "origem_pagina": "",
                 "pagina_ia": num_impresso.get(folha, ""),
                 "linha_txt": "", "desloc": "", "votos": 0, "metodo": "sem âncora", "confianca": "", "ocr_inicio": " ".join(O[:6])}
        if votos:
            d, v = votos.most_common(1)[0]
            if v >= 3 or (v == 2 and folha == a.folha_inicial):
                i = primeiro[d]
                k = inicio_pagina(O, T, i, d + i, letras)
                metodo = "trigramas"
                if k < anterior:  # nunca andar para trás
                    metodo = "rejeitado (recuo)"
                else:
                    anterior = k
                    n_linha, desl = P[k]
                    # confiança: fração das 15 primeiras palavras do OCR (após o título corrente)
                    # que aparecem logo depois do ponto escolhido no TXT
                    corpo = [t for j, t in enumerate(O) if not (j < 3 and len(t) <= 3 and t[0] in letras)][:15]
                    janela = T[k:k + 25]
                    conf = sum(1 for t in corpo if any(semelhante(t, u) for u in janela)) / max(1, len(corpo))
                    linha.update(linha_txt=n_linha, desloc=desl, votos=v, metodo=metodo,
                                 confianca=f"{conf:.2f}")
        saida.append(linha)

    numerar(saida, leituras)
    with open(a.saida, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(saida[0]))
        w.writeheader()
        w.writerows(saida)
    ok = sum(1 for s in saida if s["linha_txt"] != "")
    print(f"folhas {a.folha_inicial}-{ultima}: {ok}/{len(saida)} ancoradas; ver {a.saida}")


if __name__ == "__main__":
    main()
