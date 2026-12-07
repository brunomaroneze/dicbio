"""Gera data/grafia/formas.csv, a tabela das grafias antigas do córpus e suas formas atuais.

Usa o índice da busca (rode antes processar_obras_tei) e o léxico do VERO, que é
baixado na primeira vez para data/grafia/vero/ (fora do Git).
"""
import re
import time
import urllib.request
from collections import Counter
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from lxml import etree

from corpus_digital.busca import normalizar
from corpus_digital.grafia import (EXCECOES, candidatas, caminho_da_tabela, formas_do_lexico,
                                   gravar_tabela, ler_tabela)
from corpus_digital.models import Trecho

VERO = 'https://raw.githubusercontent.com/LibreOffice/dictionaries/master/pt_BR/'
TEI = '{http://www.tei-c.org/ns/1.0}'
PALAVRA = re.compile(r'[^\W\d_]{2,}')


class Command(BaseCommand):
    help = 'Gera a tabela de correspondência entre grafias antigas e atuais (data/grafia/formas.csv).'

    def handle(self, *args, **options):
        inicio = time.time()
        frequencias = Counter()
        for texto in Trecho.objects.values_list('texto_busca', flat=True).iterator():
            frequencias.update(PALAVRA.findall(texto))
        if not frequencias:
            raise CommandError('O índice da busca está vazio. Execute antes processar_obras_tei.')
        self.stdout.write(f'{len(frequencias)} formas diferentes no córpus.')

        # Só interessam as formas do léxico que são do córpus ou candidatas.
        opcoes = {forma: candidatas(forma) for forma in frequencias}
        procuradas = set(frequencias) | {c for lista in opcoes.values() for c, _ in lista}
        lexico = {}
        dic, aff = self.vero()
        for forma in formas_do_lexico(dic, aff):
            chave = normalizar(forma)
            # Siglas (NR, AB) e letras soltas não servem de forma atual.
            if chave not in procuradas or len(chave) < 2 or (forma.isupper() and chave not in frequencias):
                continue
            # Entre "Rosa" e "rosa", fica a minúscula; entre "ela" e "elã", a de menos acentos.
            anterior = lexico.get(chave)
            if anterior is None or self.preferencia(forma) < self.preferencia(anterior):
                lexico[chave] = forma
        self.stdout.write(f'{len(lexico)} delas no léxico do VERO ({time.time() - inicio:.0f} s).')

        lemas = self.lemas_dos_termos()
        conferidas = {l['forma']: l for l in ler_tabela() if l.get('conferida', '').strip()}

        linhas, metodos = [], Counter()
        for forma, frequencia in frequencias.most_common():
            if forma in conferidas:
                linha = dict(conferidas.pop(forma), frequencia=frequencia)
            elif forma in EXCECOES:
                linha = {'atual': EXCECOES[forma], 'metodo': 'exceção'}
            elif forma in lexico:
                continue  # já é a grafia atual
            else:
                achada = next(((c, regras) for c, regras in opcoes[forma] if c in lexico), None)
                if achada:
                    linha = {'atual': lexico[achada[0]], 'metodo': 'regras: ' + ', '.join(achada[1])}
                elif forma in lemas:
                    linha = {'atual': lemas[forma], 'metodo': 'lema do termo'}
                else:
                    linha = {'atual': '', 'metodo': 'sem correspondência'}
            linha.update(forma=forma, frequencia=frequencia)
            linha.setdefault('conferida', '')
            metodos[linha['metodo'].split(':')[0]] += 1
            linhas.append(linha)
        # Conferidas que não estão mais no córpus continuam na tabela.
        linhas += [dict(l, frequencia=0) for l in conferidas.values()]

        gravar_tabela(linhas)
        self.stdout.write(self.style.SUCCESS(
            f'{caminho_da_tabela()}: {len(linhas)} formas ({dict(metodos)}), '
            f'em {time.time() - inicio:.0f} s.'))

    @staticmethod
    def preferencia(forma):
        return (forma != forma.lower(), sum(1 for a, b in zip(forma.lower(), normalizar(forma)) if a != b))

    def vero(self):
        pasta = Path(settings.BASE_DIR) / 'data' / 'grafia' / 'vero'
        pasta.mkdir(parents=True, exist_ok=True)
        for nome in ('pt_BR.dic', 'pt_BR.aff'):
            if not (pasta / nome).exists():
                self.stdout.write(f'Baixando {nome} do VERO (LibreOffice)...')
                urllib.request.urlretrieve(VERO + nome, pasta / nome)
        return pasta / 'pt_BR.dic', pasta / 'pt_BR.aff'

    def lemas_dos_termos(self):
        """Forma antiga > @lemma dos <term> de uma palavra só, quando o lema não muda
        o número nem o gênero (o lema de "plantas" é "planta")."""
        lemas = {}
        for caminho in Path(settings.CORPUS_XML_ROOT).glob('*.xml'):
            for term in etree.parse(str(caminho)).iter(f'{TEI}term'):
                lema = (term.get('lemma') or '').strip()
                forma = normalizar(''.join(term.itertext()).strip())
                chave = normalizar(lema)
                if (not lema or ' ' in lema or not PALAVRA.fullmatch(forma) or chave == forma
                        or forma.endswith('s') != chave.endswith('s')
                        or forma.endswith('a') != chave.endswith('a')):
                    continue
                lemas.setdefault(forma, lema)
        return lemas
