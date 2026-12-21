"""
URL configuration for dicbio project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.views.static import serve
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponsePermanentRedirect


def redirecionar_corpus(request, resto):
    """dicbio.org/corpus/... passou para o endereço próprio do córpus."""
    destino = f"{settings.CORPUS_URL}/{resto}"
    if request.META.get('QUERY_STRING'):
        destino += '?' + request.META['QUERY_STRING']
    return HttpResponsePermanentRedirect(destino)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('pagina_inicial.urls', namespace='pagina_inicial')),
    path('documentacao/', include('documentacao.urls', namespace='documentacao')),
    path('consulta/', include('verbetes.urls', namespace='verbetes')),
]

if settings.CORPUS_HOST:
    urlpatterns.append(re_path(r'^corpus/(?P<resto>.*)$', redirecionar_corpus))
else:
    urlpatterns.append(path('corpus/', include('corpus_digital.urls', namespace='corpus_digital')))

# Comentei para verificar se é esta a fonte do erro de servir arquivos estáticos
#urlpatterns += [
#    re_path(r'static/(?P<path>.*)$', serve, {
#        'document_root': settings.STATIC_ROOT
#    })
#]

if settings.ASSISTENTE_ATIVO:
    urlpatterns.append(path('assistente/', include('assistente.urls', namespace='assistente')))

if settings.DEBUG:
    # Serve arquivos de mídia (como o PDF gerado) durante o desenvolvimento
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.IMAGENS_URL, document_root=settings.IMAGENS_ROOT)
