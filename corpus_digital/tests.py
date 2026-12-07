import csv
import io
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.test import SimpleTestCase, override_settings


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
