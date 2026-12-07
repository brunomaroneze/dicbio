import csv
import io
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings


class ExtrairTermosTests(SimpleTestCase):
    def test_normaliza_headword_sem_alterar_token_ou_sentenca(self):
        with TemporaryDirectory() as diretorio:
            raiz = Path(diretorio)
            corpus = raiz / 'corpus'
            corpus.mkdir()
            (corpus / 'obra.xml').write_text(
                '<TEI xmlns="http://www.tei-c.org/ns/1.0">'
                '<teiHeader><fileDesc><sourceDesc><bibl>'
                '<author>Autor</author><title>Obra</title><date>1871</date>'
                '</bibl></sourceDesc></fileDesc></teiHeader>'
                '<text><body><p><term>icterice\n\tgrave</term> e '
                '<term lemma="febre de Sião">febre de Sian</term>.</p></body></text>'
                '</TEI>',
                encoding='utf-8',
            )
            with override_settings(BASE_DIR=raiz, CORPUS_XML_ROOT=corpus):
                call_command('extract_corpus_terms', stdout=io.StringIO(), stderr=io.StringIO())
            with (raiz / 'data' / 'termos_extraidos.csv').open(
                encoding='utf-8', newline=''
            ) as arquivo:
                linhas = list(csv.DictReader(arquivo))

        self.assertEqual(linhas[0]['token'], 'icterice\n\tgrave')
        self.assertEqual(linhas[0]['Headword'], 'icterice grave')
        self.assertIn('[[b]]icterice\n\tgrave[[/b]]', linhas[0]['sentence'])
        self.assertEqual(linhas[1]['Headword'], 'febre de Sião')


class SumarioTests(SimpleTestCase):
    def secoes(self, corpo):
        from lxml import etree
        from corpus_digital.tei_html import TEI, sumario
        texto = etree.fromstring(f'<text xmlns="http://www.tei-c.org/ns/1.0"><body>{corpo}</body></text>')
        return sumario(texto), texto

    def test_arvore_rotulos_e_ids(self):
        secoes, texto = self.secoes(
            '<div type="chapter" n="1"><head>CAPITULO I.</head><head>Do clima<note>nota</note></head>'
            '<p>texto</p><div type="sub"><pb n="2"/><head>§ 1</head></div></div>'
            '<div type="carta_dedicatoria"><p>x</p><note><div><head>não entra</head></div></note></div>'
            '<div xml:id="d_9" type="item" n="3"/>'
        )
        self.assertEqual(secoes, [
            {'id': 'sec-1', 'rotulo': 'CAPITULO I. — Do clima', 'filhos': [
                {'id': 'sec-1-1', 'rotulo': '§ 1', 'filhos': []}]},
            {'id': 'sec-2', 'rotulo': 'Carta dedicatoria', 'filhos': []},
            {'id': 'd_9', 'rotulo': 'Item 3', 'filhos': []},
        ])
        # O id gerado vai para o HTML junto com a <div>.
        ids = [d.get('{http://www.w3.org/XML/1998/namespace}id')
               for d in texto.iter('{http://www.tei-c.org/ns/1.0}div')]
        self.assertEqual(ids[:3], ['sec-1', 'sec-1-1', 'sec-2'])


class TrechosTests(SimpleTestCase):
    def test_cada_texto_fica_no_trecho_mais_interno(self):
        from lxml import etree
        from corpus_digital.tei_html import sumario, trechos
        texto = etree.fromstring(
            '<text xmlns="http://www.tei-c.org/ns/1.0"><body>'
            '<div type="chapter"><head>CAP. I</head>'
            '<p xml:id="p_1"><s>Primeira <term>febre</term>.</s> <s>Segunda<note>Nota.</note> frase.</s></p>'
            '<pb n="2"/><p>Outro <hi>paragrafo</hi>.</p>'
            '<p><pb n="3"/>Começa na p. 3.</p>'
            '</div></body></text>')
        lista = trechos(texto, sumario(texto))
        resumo = [(t['tipo'], t['texto'], t['pagina'], t['ancora']) for t in lista]
        self.assertEqual(resumo, [
            ('head', 'CAP. I', '', 'tr-1'),
            ('s', 'Primeira febre.', '', 'tr-2'),
            ('s', 'Segunda frase.', '', 'tr-3'),
            ('note', 'Nota.', '', 'tr-4'),
            ('p', 'Outro paragrafo.', '2', 'tr-5'),
            ('p', 'Começa na p. 3.', '3', 'tr-6'),
        ])
        self.assertTrue(all(t['secao'] == 'CAP. I' for t in lista))
        # O <p> só com frases não é trecho, e mantém o seu xml:id.
        self.assertNotIn('p_1', [t['ancora'] for t in lista])


class ExpressaoDeBuscaTests(SimpleTestCase):
    def test_normalizar_mantem_o_comprimento(self):
        from corpus_digital.busca import normalizar
        for texto in ['Ação ÁGUA phýsica', 'İstanbul æ ß ª']:
            self.assertEqual(len(normalizar(texto)), len(texto))
        self.assertEqual(normalizar('Ação ÁGUA'), 'acao agua')

    def test_expressoes(self):
        import re
        from corpus_digital.busca import ExpressaoInvalida, expressao, normalizar

        def acha(consulta, texto):
            return [m.group() for m in re.finditer(expressao(consulta), normalizar(texto))]

        self.assertEqual(acha('Febre', 'a febre, febres e Fébre'), ['febre', 'febre'])
        self.assertEqual(acha('febre amarella', 'da febre\n amarella; febre-amarella'),
                         ['febre\n amarella', 'febre-amarella'])
        self.assertEqual(acha('anatom*', 'anatomia anatomico anatom'), ['anatomia', 'anatomico', 'anatom'])
        self.assertEqual(acha('*phis*', 'physica phisica metaphisica'), ['phisica', 'metaphisica'])
        self.assertEqual(acha('hu?', 'hum hu huma'), ['hum'])
        self.assertEqual(acha('a.c', 'abc a.c'), ['a.c'])  # pontuação é literal
        for invalida in ['', '*', 'a', '"?*"']:
            with self.assertRaises(ExpressaoInvalida):
                expressao(invalida)


class RecorteTests(SimpleTestCase):
    def test_marca_e_escapa(self):
        from corpus_digital.views import recorte
        self.assertEqual(recorte('a <b> febre', [(6, 11)]), 'a &lt;b&gt; <mark>febre</mark>')

    def test_trecho_longo_em_volta_da_ocorrencia(self):
        from corpus_digital.views import LARGURA_DO_TRECHO, recorte
        texto = 'palavra ' * 100 + 'febre ' + 'palavra ' * 100
        inicio = texto.index('febre')
        saida = recorte(texto, [(inicio, inicio + 5)])
        self.assertTrue(saida.startswith('…palavra') and saida.endswith('…'))
        self.assertIn('<mark>febre</mark>', saida)
        self.assertLess(len(saida), LARGURA_DO_TRECHO + 40)


class ViewsDeBuscaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from corpus_digital.busca import normalizar
        from corpus_digital.models import Obra, Trecho
        cls.obras = []
        for i, slug in enumerate(['obra-a', 'obra-b']):
            obra = Obra.objects.create(titulo=slug, autor='Autor', slug=slug,
                                       caminho_arquivo=f'{slug}.xml', ordem=i)
            cls.obras.append(obra)
            for j, texto in enumerate(['A febre amarella.', 'Outra Fébre, e febre.', 'Nada aqui.']):
                Trecho.objects.create(obra=obra, ordem=j, ancora=f'tr-{j + 1}', tipo='p',
                                      pagina=str(j + 1), secao='Cap. I', texto=texto,
                                      texto_busca=normalizar(texto))

    def test_busca_em_varias_obras(self):
        r = self.client.get('/corpus/busca/', {'q': 'febre', 'f': '1', 'obra': ['obra-a', 'obra-b']})
        self.assertEqual(r.context['total_trechos'], 4)
        self.assertEqual(r.context['total_ocorrencias'], 6)
        self.assertEqual(r.context['resultados'][0]['link'], '/corpus/obra-a/?q=febre#tr-1')
        r = self.client.get('/corpus/busca/', {'q': 'febre', 'f': '1', 'obra': 'obra-b'})
        self.assertEqual(r.context['total_trechos'], 2)
        r = self.client.get('/corpus/busca/', {'q': 'febre', 'f': '1'})
        self.assertIn('erro', r.context)

    def test_busca_numa_obra(self):
        dados = self.client.get('/corpus/obra-b/busca/', {'q': 'febre'}).json()
        self.assertEqual((dados['trechos'], dados['ocorrencias']), (2, 3))
        self.assertEqual([r['ancora'] for r in dados['resultados']], ['tr-1', 'tr-2'])
        self.assertIn('<mark>Fébre</mark>', dados['resultados'][1]['recorte'])
        self.assertIn('erro', self.client.get('/corpus/obra-b/busca/', {'q': 'a'}).json())
