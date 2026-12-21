"""Escolhe as rotas pelo endereço: o córpus tem endereço próprio (CORPUS_HOST)."""
from django.conf import settings

URLCONF_CORPUS = 'dicbio.urls_corpus'


class HostDoCorpus:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if settings.CORPUS_HOST and request.get_host().split(':')[0] == settings.CORPUS_HOST:
            request.urlconf = URLCONF_CORPUS
        return self.get_response(request)
