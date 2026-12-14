import hmac
import json

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .llm import ErroDoModelo, perguntar
from .registro import AVALIACOES, MAXIMO_DO_COMENTARIO, avaliar, registrar

MAXIMO_DE_CARACTERES = 500
MAXIMO_DO_NOME = 80
# Ids das últimas perguntas da sessão: só elas podem ser avaliadas por ela.
PERGUNTAS_NA_SESSAO = 50

AVISO_SEM_CREDITOS = ('Os créditos do teste acabaram, e o assistente está parado. '
                      'Avise a coordenação do projeto.')
AVISO_DE_ERRO = ('O assistente não conseguiu responder agora. Tente de novo em alguns minutos; '
                 'se o erro continuar, avise a coordenação do projeto.')


def _testador(request):
    """Nome de quem está testando, guardado na sessão depois da senha. Sem
    ASSISTENTE_SENHA (no computador local), a página fica aberta."""
    if not settings.ASSISTENTE_SENHA:
        return request.session.get('assistente_nome') or 'local'
    return request.session.get('assistente_nome')


def _entrar(request):
    senha = request.POST.get('senha', '')
    nome = ' '.join(request.POST.get('nome', '').split())[:MAXIMO_DO_NOME]
    if not nome:
        return 'Digite o seu nome.'
    if not hmac.compare_digest(senha.encode(), settings.ASSISTENTE_SENHA.encode()):
        return 'Senha incorreta.'
    request.session['assistente_nome'] = nome
    return None


def assistente(request):
    if request.method == 'POST' and request.POST.get('acao') == 'sair':
        request.session.pop('assistente_nome', None)
        return redirect('assistente:assistente')

    if request.method == 'POST' and request.POST.get('acao') == 'entrar':
        erro = _entrar(request)
        if erro:
            return render(request, 'assistente/entrar.html',
                          {'erro': erro, 'nome': request.POST.get('nome', '')})
        return redirect('assistente:assistente')

    testador = _testador(request)
    if not testador:
        return render(request, 'assistente/entrar.html', {})

    pergunta = request.POST.get('pergunta', '').strip()[:MAXIMO_DE_CARACTERES]
    context = {'pergunta': pergunta, 'modelo': settings.ASSISTENTE_MODELO,
               'testador': testador, 'com_senha': bool(settings.ASSISTENTE_SENHA)}
    if request.method == 'POST' and pergunta:
        try:
            resultado = perguntar(pergunta)
        except ErroDoModelo as erro:
            registrar(testador, pergunta, erro=str(erro))
            if settings.DEBUG:
                context['erro'] = str(erro)
            else:
                context['erro'] = AVISO_SEM_CREDITOS if erro.creditos_esgotados else AVISO_DE_ERRO
        else:
            id_pergunta = registrar(testador, pergunta, resultado)
            ids = request.session.get('assistente_perguntas', [])
            request.session['assistente_perguntas'] = (ids + [id_pergunta])[-PERGUNTAS_NA_SESSAO:]
            context['id_pergunta'] = id_pergunta
            for c in resultado['chamadas']:
                c['resultado_json'] = json.dumps(c['resultado'], ensure_ascii=False, indent=1)
            context.update(resultado)
    return render(request, 'assistente/assistente.html', context)


@require_POST
def avaliar_resposta(request):
    """Recebe pela página (fetch) a avaliação de uma resposta: boa ou ruim, com
    um comentário opcional. Pode ser enviada de novo; vale a última."""
    testador = _testador(request)
    if not testador:
        return JsonResponse({'erro': 'Entre de novo com a senha do teste.'}, status=403)
    id_pergunta = request.POST.get('id_pergunta', '')
    if id_pergunta not in request.session.get('assistente_perguntas', []):
        return JsonResponse({'erro': 'Pergunta não encontrada nesta sessão.'}, status=400)
    avaliacao = request.POST.get('avaliacao', '')
    if avaliacao not in AVALIACOES:
        return JsonResponse({'erro': 'Escolha se a resposta foi boa ou ruim.'}, status=400)
    comentario = request.POST.get('comentario', '').strip()[:MAXIMO_DO_COMENTARIO]
    avaliar(testador, id_pergunta, avaliacao, comentario)
    return JsonResponse({'ok': True})
