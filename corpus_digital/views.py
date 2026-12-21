import json
import re
from collections import Counter

from django.shortcuts import render, get_object_or_404
from django.conf import settings
from pathlib import Path
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.urls import reverse
from django.utils.html import escape
from django.utils.http import urlencode
from django.utils.safestring import mark_safe

from .busca import ExpressaoInvalida, expressao, expressao_js
from .models import Obra, Trecho
# Não precisamos mais de: lxml, Path, slugify, reverse (para a conversão de HTML)
# Também não precisamos das funções converter_tei_para_html e substituir_tags_inadequadas aqui.

def home(request, slug=None):
    # Listagem lateral das obras.
    obras_list = Obra.objects.order_by('ordem', 'autor', 'titulo')
    obra_selecionada = None
    html_da_obra_para_exibir = None # Novo nome para clareza
    secoes = []  # sumário: árvore das divisões da obra

    if slug:
        # Quando uma obra específica é selecionada, aí sim carregamos todos os seus campos
        # get_object_or_404 lida com o caso de não encontrar a obra
        obra_selecionada = get_object_or_404(Obra, slug=slug)

        corpus_html_root = Path(
            getattr(settings, 'CORPUS_HTML_ROOT', settings.BASE_DIR / 'corpus_digital' / 'obras_html')
        )
        caminho_html = corpus_html_root / f"{obra_selecionada.slug}.html"

        if caminho_html.exists():
            html_da_obra_para_exibir = caminho_html.read_text(encoding='utf-8')
            caminho_sumario = corpus_html_root / f"{obra_selecionada.slug}.sumario.json"
            if caminho_sumario.exists():
                secoes = json.loads(caminho_sumario.read_text(encoding='utf-8'))
        else:
            html_da_obra_para_exibir = (
                "<p><em>O HTML desta obra não foi encontrado no diretório de arquivos processados.</em></p>"
                "<p><em>Execute o processamento com saída em arquivo para gerar o conteúdo desta obra.</em></p>"
            )

    credito_imagens = None
    if obra_selecionada:
        credito_imagens = settings.OBRAS_COM_IMAGENS.get(Path(obra_selecionada.caminho_arquivo).stem)

    # Vindo da busca: a expressão, para o JavaScript destacar o trecho.
    consulta = request.GET.get('q', '').strip()
    atual = request.GET.get('atual') == '1'
    destaque = None
    if obra_selecionada and consulta:
        try:
            destaque = expressao_js(consulta, atual)
        except ExpressaoInvalida:
            pass

    context = {
        'consulta': consulta if obra_selecionada else '',
        'atual': atual,
        'destaque': destaque,
        'obras': obras_list,                     # Obras da lista suspensa
        'obra_atual': obra_selecionada,          # A obra que está sendo visualizada (pode ser None)
        'credito_imagens': credito_imagens,
        'secoes': secoes,
        'conteudo_html': html_da_obra_para_exibir # O HTML da obra atual para ser renderizado
    }

    return render(request, 'corpus_digital/home.html', context)


TRECHOS_POR_PAGINA = 50
LARGURA_DO_TRECHO = 320  # caracteres mostrados de um trecho longo
NOMES_DOS_TIPOS = {
    'note': 'nota', 'head': 'título', 'item': 'item de lista', 'entry': 'verbete',
    'cell': 'tabela', 'l': 'verso', 'signed': 'assinatura',
}


def recorte(texto, posicoes, largura=LARGURA_DO_TRECHO):
    """O trecho (ou a parte dele em volta da primeira ocorrência), com as ocorrências marcadas."""
    ini, fim = 0, len(texto)
    if fim > largura:
        ini = max(0, posicoes[0][0] - largura // 3)
        if ini:
            ini = texto.rfind(' ', 0, ini) + 1
        fim = texto.find(' ', ini + largura)
        fim = len(texto) if fim < 0 else fim
    partes, cursor = ['…' if ini else ''], ini
    for a, b in posicoes:
        a, b = max(a, ini), min(b, fim)
        if a >= b:
            continue
        partes += [escape(texto[cursor:a]), '<mark>', escape(texto[a:b]), '</mark>']
        cursor = b
    partes += [escape(texto[cursor:fim]), '…' if fim < len(texto) else '']
    return mark_safe(''.join(partes))


def buscar(regex, slugs):
    """Trechos das obras indicadas em que a expressão aparece, na ordem das obras.

    Devolve a lista de (id do trecho, posições das ocorrências), por id de obra
    [trechos, ocorrências], e a contagem das formas encontradas (sem acentos).
    """
    linhas = (Trecho.objects
              .filter(obra__slug__in=slugs, texto_busca__regex=regex.pattern)
              .order_by('obra__ordem', 'obra__autor', 'obra__titulo', 'ordem')
              .values_list('id', 'obra_id', 'texto_busca'))
    encontrados, por_obra, formas = [], {}, Counter()
    for ident, obra_id, texto_busca in linhas:
        posicoes = [m.span() for m in regex.finditer(texto_busca)]
        formas.update(' '.join(texto_busca[a:b].split()) for a, b in posicoes)
        encontrados.append((ident, posicoes))
        contagem = por_obra.setdefault(obra_id, [0, 0])
        contagem[0] += 1
        contagem[1] += len(posicoes)
    return encontrados, por_obra, formas


def parametros_da_obra(consulta, atual):
    return {'q': consulta, 'atual': '1'} if atual else {'q': consulta}


def busca(request):
    obras = list(Obra.objects.order_by('ordem', 'autor', 'titulo'))
    consulta = request.GET.get('q', '').strip()
    atual = request.GET.get('atual') == '1'  # busca pela grafia atual
    # Sem o formulário (um link com ?q=...), busca em todas as obras.
    if 'f' in request.GET:
        selecionadas = set(request.GET.getlist('obra'))
    else:
        selecionadas = {o.slug for o in obras}

    context = {'obras': obras, 'consulta': consulta, 'selecionadas': selecionadas, 'atual': atual}
    if not consulta:
        return render(request, 'corpus_digital/busca.html', context)
    try:
        regex = re.compile(expressao(consulta, atual))
    except ExpressaoInvalida as erro:
        context['erro'] = str(erro)
        return render(request, 'corpus_digital/busca.html', context)
    if not selecionadas:
        context['erro'] = 'Selecione ao menos uma obra.'
        return render(request, 'corpus_digital/busca.html', context)

    encontrados, por_obra, formas = buscar(regex, selecionadas)

    pagina = Paginator(encontrados, TRECHOS_POR_PAGINA).get_page(request.GET.get('pagina'))
    detalhes = Trecho.objects.select_related('obra').in_bulk([i for i, _ in pagina.object_list])
    resultados = []
    for ident, posicoes in pagina.object_list:
        t = detalhes[ident]
        endereco = reverse('corpus_digital:obra_detalhe', args=[t.obra.slug])
        resultados.append({
            'obra': t.obra,
            'pagina': t.pagina,
            'secao': t.secao,
            'tipo': NOMES_DOS_TIPOS.get(t.tipo, ''),
            'recorte': recorte(t.texto, posicoes),
            'link': f"{endereco}?{urlencode(parametros_da_obra(consulta, atual))}#{t.ancora}",
        })

    parametros = request.GET.copy()
    parametros.pop('pagina', None)
    context.update({
        'pagina': pagina,
        'resultados': resultados,
        'parametros': parametros.urlencode(),
        'total_trechos': len(encontrados),
        'total_ocorrencias': sum(c[1] for c in por_obra.values()),
        'resumo': [(o, *por_obra[o.id]) for o in obras if o.id in por_obra],
        'formas': formas.most_common(),
    })
    return render(request, 'corpus_digital/busca.html', context)


LIMITE_NA_OBRA = 300  # trechos listados na barra lateral
LARGURA_NA_OBRA = 160


def busca_obra(request, slug):
    """Busca numa obra, para a barra lateral da página da obra (JSON)."""
    obra = get_object_or_404(Obra, slug=slug)
    consulta = request.GET.get('q', '').strip()
    atual = request.GET.get('atual') == '1'
    try:
        regex = re.compile(expressao(consulta, atual))
    except ExpressaoInvalida as erro:
        return JsonResponse({'erro': str(erro)})
    encontrados, por_obra, _ = buscar(regex, [obra.slug])
    mostrados = encontrados[:LIMITE_NA_OBRA]
    detalhes = Trecho.objects.in_bulk([i for i, _ in mostrados])
    return JsonResponse({
        'padrao': expressao_js(consulta, atual),
        'trechos': len(encontrados),
        'ocorrencias': por_obra.get(obra.id, [0, 0])[1],
        'busca_completa': f"{reverse('corpus_digital:busca')}?{urlencode(parametros_da_obra(consulta, atual))}",
        'resultados': [{
            'ancora': detalhes[i].ancora,
            'pagina': detalhes[i].pagina,
            'recorte': recorte(detalhes[i].texto, posicoes, LARGURA_NA_OBRA),
        } for i, posicoes in mostrados],
    })


# Ordem dos textos da documentação do córpus; os demais vêm depois, em ordem alfabética.
ORDEM_DOCUMENTACAO = ['apresentacao', 'obras', 'codificacao', 'equipe', 'como-citar']


def textos_da_documentacao():
    from documentacao.views import extrair_metadados_texto_md
    pasta = Path(settings.CORPUS_DOC_ROOT)
    arquivos = sorted(pasta.glob('*.md')) if pasta.is_dir() else []
    posicao = {slug: i for i, slug in enumerate(ORDEM_DOCUMENTACAO)}
    arquivos.sort(key=lambda p: (posicao.get(p.stem, len(posicao)), p.stem))
    return [{**extrair_metadados_texto_md(p), 'slug': p.stem, 'caminho': p} for p in arquivos]


def documentacao(request, texto=None):
    """Textos da pasta documentacao do repositório do córpus."""
    import markdown
    from datetime import date
    from django.http import Http404

    textos = textos_da_documentacao()
    if not textos:
        raise Http404('Documentação do córpus não encontrada.')
    ativo = next((t for t in textos if t['slug'] == texto), None) if texto else textos[0]
    if ativo is None:
        raise Http404('Texto não encontrado.')
    conteudo = markdown.markdown(ativo['caminho'].read_text(encoding='utf-8'),
                                 extensions=['extra', 'smarty', 'meta'])
    return render(request, 'corpus_digital/documentacao.html', {
        'textos': textos, 'ativo': ativo, 'conteudo': conteudo, 'hoje': date.today(),
    })
