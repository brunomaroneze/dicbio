import hmac
import json

from django.conf import settings
from django.shortcuts import redirect, render

from .llm import ErroDoModelo, perguntar
from .registro import registrar

MAXIMO_DE_CARACTERES = 500
MAXIMO_DO_NOME = 80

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
            registrar(testador, pergunta, resultado)
            for c in resultado['chamadas']:
                c['resultado_json'] = json.dumps(c['resultado'], ensure_ascii=False, indent=1)
            context.update(resultado)
    return render(request, 'assistente/assistente.html', context)
