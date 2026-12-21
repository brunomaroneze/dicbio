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

        normas, lemas = self.marcacao_dos_termos()
        anterior = ler_tabela()
        conferidas = {l['forma']: l for l in anterior if l.get('conferida', '').strip()}
        # Forma atual preenchida à mão numa linha sem correspondência (porisso >
        # por isso), mas não marcada como conferida: também não se perde.
        a_mao = {l['forma']: l['atual'] for l in anterior
                 if l['metodo'] == 'sem correspondência' and l['atual'].strip()}

        linhas, metodos = [], Counter()
        for forma, frequencia in frequencias.most_common():
            if forma in conferidas:
                linha = dict(conferidas.pop(forma), frequencia=frequencia)
            elif forma in EXCECOES:
                linha = {'atual': EXCECOES[forma], 'metodo': 'exceção'}
            # A marcação dos termos vale mais que o léxico: o VERO aceita grafias
            # como insecto, que o lema (inseto) diz não serem as de hoje.
            elif forma in normas:
                linha = {'atual': lexico.get(normalizar(normas[forma]), normas[forma]),
                         'metodo': 'norma do termo'}
            elif forma in lemas and normalizar(lemas[forma]) in {c for c, _ in opcoes[forma]}:
                linha = {'atual': lexico.get(normalizar(lemas[forma]), lemas[forma]),
                         'metodo': 'lema do termo'}
            elif forma in lexico:
                continue  # já é a grafia atual
            else:
                achada = next(((c, regras) for c, regras in opcoes[forma] if c in lexico), None)
                if achada:
                    linha = {'atual': lexico[achada[0]], 'metodo': 'regras: ' + ', '.join(achada[1])}
                elif forma in lemas:
                    linha = {'atual': lemas[forma], 'metodo': 'lema do termo'}
                else:
                    linha = {'atual': a_mao.get(forma, ''), 'metodo': 'sem correspondência'}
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

    def marcacao_dos_termos(self):
        """({forma antiga: @norm}, {forma antiga: @lemma}) dos <term> de uma palavra só.

        Valem os que não mudam o número nem o gênero (o lema de "plantas" é
        "planta"). O @norm é a forma atual daquela ocorrência e vale sempre; o
        @lemma, na frente do léxico, só quando as regras levam a forma até ele
        (insecto > inseto, mas não nutre > nutrir). Se os termos discordam, fica o
        valor mais frequente."""
        normas, lemas = {}, {}
        for caminho in sorted(Path(settings.CORPUS_XML_ROOT).glob('*.xml')):
            for term in etree.parse(str(caminho)).iter(f'{TEI}term'):
                forma = normalizar(''.join(term.itertext()).strip())
                if not PALAVRA.fullmatch(forma):
                    continue
                for atributo, destino in (('norm', normas), ('lemma', lemas)):
                    valor = (term.get(atributo) or '').strip()
                    chave = normalizar(valor)
                    if (valor and ' ' not in valor and chave != forma
                            and forma.endswith('s') == chave.endswith('s')
                            and forma.endswith('a') == chave.endswith('a')):
                        destino.setdefault(forma, Counter())[valor.lower()] += 1
        return ({f: c.most_common(1)[0][0] for f, c in normas.items()},
                {f: c.most_common(1)[0][0] for f, c in lemas.items()})
