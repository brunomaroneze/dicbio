import json

from django.conf import settings
from django.shortcuts import render

from .llm import ErroDoModelo, perguntar

MAXIMO_DE_CARACTERES = 500


def assistente(request):
    pergunta = request.POST.get('pergunta', '').strip()[:MAXIMO_DE_CARACTERES]
    context = {'pergunta': pergunta, 'modelo': settings.ASSISTENTE_MODELO}
    if request.method == 'POST' and pergunta:
        try:
            resultado = perguntar(pergunta)
        except ErroDoModelo as erro:
            context['erro'] = str(erro)
        else:
            for c in resultado['chamadas']:
                c['resultado_json'] = json.dumps(c['resultado'], ensure_ascii=False, indent=1)
            context.update(resultado)
    return render(request, 'assistente/assistente.html', context)
