from django import template

from corpus_digital import enderecos

register = template.Library()


@register.simple_tag
def url_corpus(nome, *args):
    return enderecos.url_corpus(nome, *args)


@register.simple_tag
def url_dicionario(nome, *args):
    return enderecos.url_dicionario(nome, *args)
