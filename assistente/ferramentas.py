"""Ferramentas que o modelo de linguagem pode chamar para consultar o dicionário e o córpus.

O modelo não escreve SQL: escolhe uma destas funções e os argumentos, e recebe o
resultado em JSON. Cada resultado traz o endereço da página no site, para a
resposta citar a fonte. Os verbetes provisórios (gerados automaticamente e ainda
não publicados) ficam de fora, mesmo que estejam no banco local.
"""
import html
import re
from urllib.parse import urlencode

from django.db.models import Q
from django.urls import reverse

from corpus_digital.busca import ExpressaoInvalida, expressao, normalizar
from corpus_digital.models import Obra, Trecho
from verbetes.models import Definition, OcorrenciaCorpus, Verbete

MARCA_PROVISORIA = 'verbete provisório'
MAXIMO_DE_ABONACOES = 6
MAXIMO_DE_VERBETES = 40
MAXIMO_DE_TRECHOS = 12
TAMANHO_DO_RECORTE = 600


def texto_simples(valor):
    """Tira as marcas HTML (<i>, <br>...) dos campos do dicionário."""
    valor = re.sub(r'<br\s*/?>', '\n', valor or '')
    return html.unescape(re.sub(r'<[^>]+>', '', valor)).strip()


def frase_limpa(frase):
    """A frase da abonação sem as marcas [[b]]...[[/b]] e sem as quebras de linha do XML."""
    return ' '.join(re.sub(r'\[\[/?\w+\]\]', '', frase or '').split())


def verbetes_publicados():
    provisorios = (Definition.objects.filter(definition__icontains=MARCA_PROVISORIA)
                   .values('verbete_id'))
    return (Verbete.objects.exclude(id__in=provisorios)
            .exclude(autores__icontains=MARCA_PROVISORIA))


def _endereco_do_verbete(verbete):
    return reverse('verbetes:detalhe', args=[verbete.slug])


def _achar_verbete(termo):
    publicados = verbetes_publicados()
    verbete = publicados.filter(termo__iexact=termo).first()
    if verbete:
        return verbete
    alvo = normalizar(termo.strip())
    for v in publicados:
        if normalizar(v.termo) == alvo:
            return v
    # Uma variante gráfica (token) registrada nas abonações: phisiologia -> fisiologia.
    ocorrencia = (OcorrenciaCorpus.objects.filter(token__iexact=termo, verbete__in=publicados)
                  .select_related('verbete').first())
    return ocorrencia.verbete if ocorrencia else None


def consultar_verbete(termo):
    verbete = _achar_verbete(termo)
    if not verbete:
        return {'encontrado': False,
                'aviso': f'Não há verbete publicado para "{termo}". '
                         'Tente listar_verbetes ou buscar_no_corpus.'}
    definicoes = list(verbete.definicoes.order_by('sensenumber'))
    abonacoes = []
    for o in (verbete.ocorrencias.select_related('definicao').order_by('data')
              [:MAXIMO_DE_ABONACOES]):
        abonacoes.append({
            'forma': o.token,
            'acepcao': o.definicao.sensenumber if o.definicao else None,
            'frase': frase_limpa(o.frase),
            'autor': o.autor,
            'obra': o.titulo_obra,
            'data': o.data,
            'pagina': o.pagina_obra,
        })
    return {
        'encontrado': True,
        'termo': verbete.termo,
        'classe_gramatical': verbete.classe_gramatical,
        'acepcoes': [{'numero': d.sensenumber, 'definicao': d.definition} for d in definicoes],
        'etimologia': texto_simples(verbete.etimologia),
        'primeira_ocorrencia': {
            'data': verbete.data_ocorrencia,
            'texto': texto_simples(verbete.primeira_ocorrencia),
        },
        'formas_atestadas': sorted(set(verbete.ocorrencias.values_list('token', flat=True))),
        'total_de_abonacoes': verbete.ocorrencias.count(),
        'abonacoes': abonacoes,
        'autores_do_verbete': verbete.autores,
        'endereco': _endereco_do_verbete(verbete),
    }


def listar_verbetes(texto=None, classe_gramatical=None, ano_inicial=None, ano_final=None):
    """Verbetes publicados, filtrados por um texto na definição ou na etimologia,
    pela classe gramatical ou pelo ano da primeira ocorrência."""
    verbetes = verbetes_publicados()
    if texto:
        verbetes = verbetes.filter(Q(termo__icontains=texto)
                                   | Q(definicoes__definition__icontains=texto)
                                   | Q(etimologia__icontains=texto)).distinct()
    if classe_gramatical:
        verbetes = verbetes.filter(classe_gramatical__icontains=classe_gramatical)
    lista = []
    for v in verbetes.prefetch_related('definicoes'):
        ano = re.search(r'\d{4}', v.data_ocorrencia or '')
        ano = int(ano.group()) if ano else None
        if ano_inicial and (ano is None or ano < int(ano_inicial)):
            continue
        if ano_final and (ano is None or ano > int(ano_final)):
            continue
        primeira = min(v.definicoes.all(), key=lambda d: d.sensenumber, default=None)
        lista.append({'termo': v.termo, 'classe_gramatical': v.classe_gramatical,
                      'primeira_ocorrencia': v.data_ocorrencia,
                      'definicao': primeira.definition if primeira else '',
                      'endereco': _endereco_do_verbete(v)})
    lista.sort(key=lambda item: normalizar(item['termo']))
    return {'total': len(lista), 'verbetes': lista[:MAXIMO_DE_VERBETES],
            'aviso': (f'Mostrando só os {MAXIMO_DE_VERBETES} primeiros; refine o filtro.'
                      if len(lista) > MAXIMO_DE_VERBETES else '')}


def listar_obras():
    return {'obras': [{'slug': o.slug, 'autor': o.autor, 'titulo': o.titulo}
                      for o in Obra.objects.order_by('ordem', 'autor', 'titulo')]}


def _recorte(texto, inicio, fim):
    sobra = max(0, (TAMANHO_DO_RECORTE - (fim - inicio)) // 2)
    a, b = max(0, inicio - sobra), min(len(texto), fim + sobra)
    return ('…' if a else '') + ' '.join(texto[a:b].split()) + ('…' if b < len(texto) else '')


def buscar_no_corpus(consulta, obra=None, grafia_atual=True):
    """Trechos do córpus com a expressão (as regras da busca do site: * e ?, frase
    entre aspas). Com grafia_atual, acha também as grafias antigas da palavra."""
    try:
        padrao = re.compile(expressao(consulta, grafia_atual))
    except ExpressaoInvalida as erro:
        return {'erro': str(erro)}
    trechos = Trecho.objects.select_related('obra').filter(texto_busca__regex=padrao.pattern)
    if obra:
        trechos = trechos.filter(Q(obra__slug=obra) | Q(obra__autor__icontains=obra)
                                 | Q(obra__titulo__icontains=obra))
    trechos = trechos.order_by('obra__ordem', 'obra__autor', 'obra__titulo', 'ordem')
    total = trechos.count()
    por_obra = {}
    resultados = []
    for t in trechos:
        por_obra[t.obra.titulo] = por_obra.get(t.obra.titulo, 0) + 1
        if len(resultados) >= MAXIMO_DE_TRECHOS:
            continue
        achado = padrao.search(t.texto_busca)
        parametros = {'q': consulta, 'atual': '1'} if grafia_atual else {'q': consulta}
        resultados.append({
            'obra': t.obra.titulo,
            'autor': t.obra.autor,
            'pagina': t.pagina,
            'secao': t.secao,
            'forma_encontrada': t.texto[achado.start():achado.end()],
            'texto': _recorte(t.texto, *achado.span()),
            'endereco': (reverse('corpus_digital:obra_detalhe', args=[t.obra.slug])
                         + f'?{urlencode(parametros)}#{t.ancora}'),
        })
    return {'total_de_trechos': total, 'trechos_por_obra': por_obra, 'trechos': resultados,
            'aviso': (f'Mostrando só os {MAXIMO_DE_TRECHOS} primeiros trechos; '
                      'para ver outros, restrinja a uma obra.' if total > MAXIMO_DE_TRECHOS else '')}


FERRAMENTAS = {
    'consultar_verbete': consultar_verbete,
    'listar_verbetes': listar_verbetes,
    'listar_obras': listar_obras,
    'buscar_no_corpus': buscar_no_corpus,
}

# Descrição das ferramentas no formato de "function calling" (OpenAI), que o
# Ollama e a Maritaca também aceitam.
ESQUEMAS = [
    {'type': 'function', 'function': {
        'name': 'consultar_verbete',
        'description': ('Devolve o verbete completo do Dicionário Histórico de Termos da Biologia: '
                        'acepções, etimologia, primeira ocorrência datada, formas atestadas e '
                        'abonações do córpus. Use para perguntas sobre o significado, a origem '
                        'ou a história de um termo.'),
        'parameters': {'type': 'object', 'properties': {
            'termo': {'type': 'string', 'description': 'O termo, de preferência na grafia atual (ex.: antera).'},
        }, 'required': ['termo']}}},
    {'type': 'function', 'function': {
        'name': 'listar_verbetes',
        'description': ('Lista os verbetes publicados, com a primeira definição, filtrando por um texto '
                        '(no termo, na definição ou na etimologia), pela classe gramatical ou pelo '
                        'intervalo de anos da primeira ocorrência. Sem filtros, lista todos.'),
        'parameters': {'type': 'object', 'properties': {
            'texto': {'type': 'string', 'description': 'Ex.: flor, grego, inseto.'},
            'classe_gramatical': {'type': 'string', 'description': 'Ex.: substantivo, adjetivo.'},
            'ano_inicial': {'type': 'integer'},
            'ano_final': {'type': 'integer'},
        }}}},
    {'type': 'function', 'function': {
        'name': 'listar_obras',
        'description': 'Lista as obras do córpus (séculos XVIII e XIX), com autor, título e identificador.',
        'parameters': {'type': 'object', 'properties': {}}}},
    {'type': 'function', 'function': {
        'name': 'buscar_no_corpus',
        'description': ('Busca uma palavra ou expressão no texto das obras do córpus e devolve trechos '
                        'com obra e página. Não distingue maiúsculas nem acentos; * vale qualquer '
                        'sequência de letras (anatom*). Com grafia_atual (padrão), a busca por '
                        '"fisiologia" acha também "physiologia".'),
        'parameters': {'type': 'object', 'properties': {
            'consulta': {'type': 'string', 'description': 'Palavra ou expressão; prefira poucas palavras.'},
            'obra': {'type': 'string', 'description': 'Opcional: identificador da obra, autor ou parte do título.'},
            'grafia_atual': {'type': 'boolean'},
        }, 'required': ['consulta']}}},
]
