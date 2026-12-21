"""Gera o índice do córpus em RDF (data/corpus_index.ttl) a partir dos <term> dos XML TEI.

Para cada <term> com xml:id:
  - cria a ocorrência (nif:Word), com o texto, o lema e o contexto (sentença,
    acepção, nota ou parágrafo com xml:id);
  - liga a ocorrência à acepção (dicbio:realizesSense), pelo @ref ou pelo
    @lemma + @senseNumber;
  - liga a ocorrência à forma (dicbio:realizesForm), procurando o texto da
    ocorrência entre os ontolex:writtenRep das formas do verbete (sem
    distinguir maiúsculas). Se a forma não está no verbete, a ligação não é
    feita e o caso vai para o relatório de revisão.

Para cada par (acepção, obra), gera uma atestação (dicbio:Attestation) ligada
por dicbio:attestedByOccurrence à ocorrência que melhor ilustra o uso (ver
escolher_ocorrencia). Se o verbete já tem uma atestação com dcterms:source
nessa obra (ou na obra de que ela é volume), é essa que recebe a ligação; se
não, uma nova é criada (attestation_TERMO_senseN_OBRA). A data
(dicbio:attestationDate) vem do dcterms:issued da obra em sources.ttl.

Os problemas encontrados (formas fora do verbete, acepções inexistentes,
ocorrências sem contexto, <term> sem xml:id, obras fora de sources.ttl) vão
para relatorios/indice_corpus_revisao.csv (';', UTF-8 com BOM).

Uso:
    python scripts/gerar_indice_ttl.py
"""

import csv
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import rdflib
from lxml import etree
from rdflib import Literal, Namespace, RDF, URIRef

from numerar_tags import MAPA_OBRAS
from dicbio.caminhos import pasta_das_obras  # numerar_tags já põe a raiz no sys.path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DIRETORIO_CORPUS = pasta_das_obras()  # repositório corpusHistoricoMedicina
ENTRIES = ROOT / "data" / "entries"
SOURCES = ROOT / "data" / "sources.ttl"
SAIDA = ROOT / "data" / "corpus_index.ttl"
RELATORIO = ROOT / "relatorios" / "indice_corpus_revisao.csv"

# Namespaces
DBRES = Namespace("https://dicbio.fflch.usp.br/recurso/")
DBSRC = Namespace("https://dicbio.fflch.usp.br/fontes/")
DICBIO = Namespace("https://dicbio.fflch.usp.br/ontology/")
NIF = Namespace("http://persistence.uni-leipzig.org/nlp2rdf/ontologies/nif-core#")
DCTERMS = Namespace("http://purl.org/dc/terms/")
ONTOLEX = Namespace("http://www.w3.org/ns/lemon/ontolex#")

TEI = "http://www.tei-c.org/ns/1.0"
NS = {"tei": TEI}
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"

# Obra de cada arquivo em sources.ttl, quando o nome não é work_<arquivo>.
FONTE_DA_OBRA = {
    "observSemmedo.xml": DBSRC.work_semmedo,
}

# Contexto do termo, por ordem de prioridade. Se a estrutura dos TEI-XML
# mudar, será necessário ajustar esta lista.
CONTEXTOS = (
    ("s", NIF.Sentence),
    ("sense", NIF.Phrase),
    ("note", NIF.Context),
    ("p", NIF.Paragraph),
)

# Escolha da ocorrência que ilustra a atestação (escolher_ocorrencia).
# Contextos com tamanho (em caracteres) dentro desta faixa são preferidos;
# os mais longos que o máximo vêm em seguida, e os mais curtos que o mínimo
# (títulos, legendas, entradas de índice), por último.
CONTEXTO_MIN = 80
CONTEXTO_MAX = 600
# Trechos que não explicam o termo: notas de margem, títulos, itens de lista
# (índices, sumários) e tudo o que está em <front> ou <back>.
ANCESTRAIS_RUINS = ("note", "head", "item", "front", "back", "titlePage")


# ----------------------------------------------------------------------------
# Utilitários
# ----------------------------------------------------------------------------
def slugify(text):
    if not text:
        return ""
    nfkd_form = unicodedata.normalize("NFKD", text)
    text_slug = "".join(c for c in nfkd_form if not unicodedata.combining(c))
    return text_slug.lower().replace(" ", "_")


def form_slugify(text):
    """Nome sugerido para uma forma nova (protocolo: form_XXXX ou form_XXXX_accent)."""
    if not text:
        return ""
    nfkd_form = unicodedata.normalize("NFKD", text)
    tem_acento = any(unicodedata.combining(c) for c in nfkd_form)
    text_slug = "".join(c for c in nfkd_form if not unicodedata.combining(c))
    text_slug = text_slug.lower().replace(" ", "_")
    if tem_acento:
        text_slug += "_accent"
    return text_slug


def normaliza_forma(text):
    return " ".join(unicodedata.normalize("NFC", str(text)).split()).casefold()


def texto(el):
    return " ".join("".join(el.itertext()).split())


def local(uri):
    return str(uri).rsplit("/", 1)[-1]


# ----------------------------------------------------------------------------
# Verbetes e fontes
# ----------------------------------------------------------------------------
def carregar_grafo():
    g = rdflib.Graph()
    for f in sorted(ENTRIES.glob("*.ttl")):
        g.parse(str(f), format="turtle")
    g.parse(str(SOURCES), format="turtle")
    return g


def formas_da_acepcao(g, acepcao):
    """{forma normalizada: URI da forma} do verbete a que a acepção pertence."""
    formas = {}
    for entrada in g.subjects(ONTOLEX.sense, acepcao):
        for prop in (ONTOLEX.canonicalForm, ONTOLEX.otherForm, ONTOLEX.lexicalForm):
            for forma in g.objects(entrada, prop):
                for rep in g.objects(forma, ONTOLEX.writtenRep):
                    formas.setdefault(normaliza_forma(rep), forma)
    return formas


def obra_e_ancestrais(g, obra):
    """A obra e as obras de que ela faz parte (volume → obra completa)."""
    vistas = [obra]
    while True:
        pai = g.value(vistas[-1], DCTERMS.isPartOf)
        if pai is None or pai in vistas:
            return vistas
        vistas.append(pai)


def data_da_obra(g, obra):
    for o in obra_e_ancestrais(g, obra):
        data = g.value(o, DCTERMS.issued)
        if data is not None:
            return data
    return None


# ----------------------------------------------------------------------------
# Escolha da ocorrência
# ----------------------------------------------------------------------------
def chave_ocorrencia(oc):
    """Menor = melhor. Ver CONTEXTO_MIN, CONTEXTO_MAX e ANCESTRAIS_RUINS."""
    if oc["contexto"] is None:
        nivel = 2
    elif oc["trecho_ruim"]:
        nivel = 1
    else:
        nivel = 0
    n = oc["tamanho"]
    if CONTEXTO_MIN <= n <= CONTEXTO_MAX:
        faixa, desempate = 0, -n      # na faixa: o mais longo
    elif n > CONTEXTO_MAX:
        faixa, desempate = 1, n       # longo demais: o menos longo
    else:
        faixa, desempate = 2, -n      # curto demais: o mais longo
    return (nivel, faixa, desempate, oc["ordem"])


def escolher_ocorrencia(ocorrencias):
    return min(ocorrencias, key=chave_ocorrencia)


# ----------------------------------------------------------------------------
# Principal
# ----------------------------------------------------------------------------
def gerar_nif_index():
    dados = carregar_grafo()

    g = rdflib.Graph()
    for prefixo, ns in (("dbres", DBRES), ("dbsrc", DBSRC), ("dicbio", DICBIO),
                        ("nif", NIF), ("dcterms", DCTERMS)):
        g.bind(prefixo, ns)

    revisao = []          # linhas do relatório
    formas_faltando = defaultdict(list)   # (acepção, texto normalizado) → ocorrências
    acepcoes_faltando = defaultdict(list)
    ocorrencias_por_atestacao = defaultdict(list)
    atestacoes_novas = {}  # URI → (acepção, obra)
    contextos_gerados = set()
    ordem = 0

    parser = etree.XMLParser(remove_blank_text=True)

    arquivos = sorted(DIRETORIO_CORPUS.glob("*.xml"))
    for caminho in arquivos:
        nome = caminho.name
        slug_obra = MAPA_OBRAS.get(nome)
        if slug_obra is None:
            revisao.append(("obra fora do MAPA_OBRAS (numerar_tags.py)", nome, "", "", "", "", ""))
            print(f"AVISO: {nome} não está no MAPA_OBRAS; pulando.")
            continue
        obra = FONTE_DA_OBRA.get(nome, DBSRC[f"work_{caminho.stem}"])
        obra_em_sources = (obra, RDF.type, None) in dados

        tree = etree.parse(str(caminho), parser)
        texto_tei = tree.find(f".//{{{TEI}}}text")
        if texto_tei is None:
            continue
        termos = texto_tei.xpath(".//tei:term", namespaces=NS)
        sem_id = [t for t in termos if t.get(XML_ID) is None]
        if sem_id:
            revisao.append(("term sem xml:id (rodar numerar_tags.py)", nome, "", "",
                            "; ".join(sorted({texto(t) for t in sem_id})), len(sem_id), ""))
        termos = [t for t in termos if t.get(XML_ID) is not None]
        if termos and not obra_em_sources:
            revisao.append(("obra fora de sources.ttl", nome, "", "", local(obra), len(termos), ""))
            print(f"AVISO: {local(obra)} não está em sources.ttl; as atestações de {nome} ficam sem data.")
        print(f"{nome}: {len(termos)} termos com xml:id, {len(sem_id)} sem xml:id.")

        for termo in termos:
            ordem += 1
            xml_id = termo.get(XML_ID)
            texto_exato = texto(termo)
            lema = termo.get("lemma") or texto_exato
            ref = termo.get("ref")
            sense_num = termo.get("senseNumber", "1")
            acepcao = URIRef(ref) if ref else DBRES[f"entry_{slugify(lema)}_sense{sense_num}"]

            token = DBRES[xml_id]
            g.add((token, RDF.type, NIF.Word))
            g.add((token, NIF.anchorOf, Literal(texto_exato, lang="pt")))
            g.add((token, NIF.lemma, Literal(lema, lang="pt")))
            g.add((token, DICBIO.realizesSense, acepcao))

            acepcao_existe = (acepcao, RDF.type, ONTOLEX.LexicalSense) in dados
            if not acepcao_existe:
                acepcoes_faltando[(acepcao, nome)].append(xml_id)
            else:
                forma = formas_da_acepcao(dados, acepcao).get(normaliza_forma(texto_exato))
                if forma is not None:
                    g.add((token, DICBIO.realizesForm, forma))
                else:
                    formas_faltando[(acepcao, texto_exato)].append(xml_id)

            # Contexto
            contexto = None
            for tag, _ in CONTEXTOS:
                achado = termo.xpath(f"ancestor::tei:{tag}[@xml:id][1]", namespaces=NS)
                if achado:
                    contexto = achado[0]
                    break

            trecho_ruim = any(
                termo.xpath(f"ancestor::tei:{tag}", namespaces=NS) for tag in ANCESTRAIS_RUINS
            )
            tamanho = 0
            if contexto is None:
                revisao.append(("ocorrência sem contexto com xml:id", nome, "", local(acepcao),
                                texto_exato, 1, xml_id))
            else:
                id_contexto = contexto.get(XML_ID)
                uri_contexto = DBRES[id_contexto]
                g.add((token, NIF.referenceContext, uri_contexto))
                texto_contexto = texto(contexto)
                tamanho = len(texto_contexto)
                if id_contexto not in contextos_gerados:
                    tipo = dict(CONTEXTOS)[etree.QName(contexto).localname]
                    g.add((uri_contexto, RDF.type, tipo))
                    g.add((uri_contexto, NIF.isString, Literal(texto_contexto, lang="pt")))
                    g.add((uri_contexto, DCTERMS.isPartOf, obra))
                    contextos_gerados.add(id_contexto)

            if not acepcao_existe:
                continue

            # Atestação: a que o verbete já tem nesta obra (ou na obra-mãe), ou uma nova.
            obras_aceitas = set(obra_e_ancestrais(dados, obra))
            atestacao = None
            for a in sorted(dados.objects(acepcao, DICBIO.hasAttestation)):
                if dados.value(a, DCTERMS.source) in obras_aceitas:
                    atestacao = a
                    break
            if atestacao is None:
                atestacao = DBRES[f"attestation_{local(acepcao).removeprefix('entry_')}_{slug_obra}"]
                if (atestacao, None, None) in dados:
                    # o nome já existe no verbete, com outra fonte
                    atestacao = DBRES[f"{local(atestacao)}_corpus"]
                atestacoes_novas[atestacao] = (acepcao, obra)

            ocorrencias_por_atestacao[atestacao].append({
                "token": token,
                "contexto": contexto,
                "trecho_ruim": trecho_ruim,
                "tamanho": tamanho,
                "ordem": ordem,
            })

    # Atestações
    for atestacao, ocorrencias in ocorrencias_por_atestacao.items():
        escolhida = escolher_ocorrencia(ocorrencias)
        g.add((atestacao, DICBIO.attestedByOccurrence, escolhida["token"]))
        if atestacao in atestacoes_novas:
            acepcao, obra = atestacoes_novas[atestacao]
            g.add((atestacao, RDF.type, DICBIO.Attestation))
            g.add((acepcao, DICBIO.hasAttestation, atestacao))
            g.add((atestacao, DCTERMS.source, obra))
            fonte = obra
        else:
            fonte = dados.value(atestacao, DCTERMS.source)
        if dados.value(atestacao, DICBIO.attestationDate) is None:
            data = data_da_obra(dados, fonte)
            if data is not None:
                g.add((atestacao, DICBIO.attestationDate, data))

    # Relatório
    for (acepcao, texto_exato), ids in sorted(formas_faltando.items()):
        registradas = sorted({str(r) for f in formas_da_acepcao(dados, acepcao).values()
                              for r in dados.objects(f, ONTOLEX.writtenRep)})
        revisao.append(("forma não registrada no verbete", "", " | ".join(registradas),
                        local(acepcao), texto_exato, len(ids),
                        f"sugestão: form_{form_slugify(texto_exato)}; ids: {' '.join(ids)}"))
    for (acepcao, nome), ids in sorted(acepcoes_faltando.items()):
        revisao.append(("acepção inexistente", nome, "", local(acepcao), "", len(ids), " ".join(ids)))

    g.serialize(destination=str(SAIDA), format="turtle")

    RELATORIO.parent.mkdir(parents=True, exist_ok=True)
    with open(RELATORIO, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["problema", "obra", "formas registradas", "acepção", "texto",
                    "ocorrências", "detalhes"])
        w.writerows(revisao)

    n_tokens = len(set(g.subjects(RDF.type, NIF.Word)))
    print(f"\nÍndice NIF gerado: {SAIDA.relative_to(ROOT)}")
    print(f"  {n_tokens} ocorrências; {len(ocorrencias_por_atestacao)} atestações ligadas a ocorrências "
          f"({len(atestacoes_novas)} novas)")
    print(f"  {len(formas_faltando)} formas fora dos verbetes "
          f"({sum(len(v) for v in formas_faltando.values())} ocorrências); "
          f"{len(acepcoes_faltando)} acepções inexistentes")
    print(f"Relatório de revisão: {RELATORIO.relative_to(ROOT)}")


if __name__ == "__main__":
    gerar_nif_index()
