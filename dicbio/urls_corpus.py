"""Rotas do site do córpus (CORPUS_HOST, por exemplo corpus.dicbio.org)."""
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path('', include('corpus_digital.urls', namespace='corpus_digital')),
]

if settings.DEBUG:
    urlpatterns += static(settings.IMAGENS_URL, document_root=settings.IMAGENS_ROOT)
