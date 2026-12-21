"""Links entre o site do dicionário e o do córpus.

Com CORPUS_HOST, cada site tem seu endereço, e os links de um para o outro são
absolutos (CORPUS_URL, DICIONARIO_URL). Sem ele, o córpus fica em /corpus/, no mesmo
endereço, e os links são relativos. As rotas são indicadas explicitamente porque,
numa página do córpus, as rotas ativas são as do córpus, e vice-versa.
"""
from django.conf import settings
from django.urls import reverse

from dicbio.hosts import URLCONF_CORPUS


def url_corpus(nome, *args):
    """Endereço de uma página do córpus: url_corpus('obra_detalhe', slug)."""
    rotas = URLCONF_CORPUS if settings.CORPUS_HOST else settings.ROOT_URLCONF
    return settings.CORPUS_URL + reverse(f'corpus_digital:{nome}', args=args or None, urlconf=rotas)


def url_dicionario(nome, *args):
    """Endereço de uma página do dicionário: url_dicionario('verbetes:detalhe', slug)."""
    return settings.DICIONARIO_URL + reverse(nome, args=args or None, urlconf=settings.ROOT_URLCONF)
