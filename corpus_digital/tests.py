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


    def test_negrito_vai_no_proprio_termo(self):
        from lxml import etree
        from corpus_digital.management.commands.extract_corpus_terms import frase_com_destaque
        p = etree.fromstring('<p>Nos musculos, e no <term>musculo</term> <hi>x</hi>; '
                             'o <term> musculo<lb/>grande </term>.</p>')
        termos = p.findall('term')
        # O texto do termo aparece antes dentro de outra palavra (musculos).
        self.assertEqual(frase_com_destaque(p, termos[0]),
                         'Nos musculos, e no [[b]]musculo[[/b]] x; o  musculogrande .')
        # Os espaços nas pontas do termo ficam fora da marca.
        self.assertEqual(frase_com_destaque(p, termos[1]),
                         'Nos musculos, e no musculo x; o  [[b]]musculogrande[[/b]] .')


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


class GrafiaTests(SimpleTestCase):
    def test_regras(self):
        from corpus_digital.grafia import candidatas
        formas = lambda f: [c for c, _ in candidatas(f)]
        self.assertIn('amarela', formas('amarella'))
        self.assertIn('quais', formas('quaes'))
        self.assertIn('sintomas', formas('symptomas'))  # y>i, p mudo e, depois, m>n
        self.assertIn('sai', formas('sahe'))
        # A que usa menos regras e as mais seguras vem antes.
        self.assertLess(formas('chamao').index('chamam'), formas('chamao').index('camao'))

    def test_expansor_do_hunspell(self):
        from corpus_digital.grafia import formas_do_lexico
        with TemporaryDirectory() as pasta:
            dic, aff = Path(pasta) / 'x.dic', Path(pasta) / 'x.aff'
            aff.write_text('SET UTF-8\nFLAG UTF-8\nFORBIDDENWORD ý\n'
                           'SFX A Y 2\nSFX A 0 s a\nSFX A ão ões ão\n'
                           'PFX B Y 1\nPFX B 0 des .\n', encoding='utf-8')
            dic.write_text('3\nfolha/A\nnação/A\ncobrir/B\nerrada/ý\n', encoding='utf-8')
            self.assertEqual(sorted(formas_do_lexico(dic, aff)),
                             ['cobrir', 'descobrir', 'folha', 'folhas', 'nação', 'nações'])

    def test_busca_pela_grafia_atual(self):
        import re
        from corpus_digital.busca import expressao, normalizar
        from corpus_digital.grafia import gravar_tabela
        with TemporaryDirectory() as pasta:
            tabela = Path(pasta) / 'formas.csv'
            gravar_tabela([
                {'forma': 'amarella', 'atual': 'amarela', 'frequencia': 9, 'metodo': 'regras', 'conferida': ''},
                {'forma': 'amarello', 'atual': 'amarelo', 'frequencia': 2, 'metodo': 'regras', 'conferida': ''},
                {'forma': 'xyz', 'atual': '', 'frequencia': 1, 'metodo': 'sem correspondência', 'conferida': ''},
            ], tabela)
            texto = normalizar('Febre amarella, febre amarela e capim amarello.')
            with override_settings(GRAFIA_TABELA=tabela):
                acha = lambda q, atual: re.findall(expressao(q, atual), texto)
                self.assertEqual(acha('febre amarela', False), ['febre amarela'])
                self.assertEqual(acha('febre amarela', True), ['febre amarella', 'febre amarela'])
                self.assertEqual(acha('amarel?', True), ['amarella', 'amarela', 'amarello'])

    def test_forma_atual_de_varias_palavras(self):
        import re
        from corpus_digital.busca import expressao, normalizar
        from corpus_digital.grafia import formas_antigas, gravar_tabela
        with TemporaryDirectory() as pasta:
            tabela = Path(pasta) / 'formas.csv'
            gravar_tabela([
                {'forma': 'aindaque', 'atual': 'ainda que', 'frequencia': 3, 'metodo': 'manual', 'conferida': 'x'},
                {'forma': 'huma', 'atual': 'uma', 'frequencia': 9, 'metodo': 'exceção', 'conferida': ''},
            ], tabela)
            texto = normalizar('Aindaque huma, ainda que uma; ainda assim, e que.')
            with override_settings(GRAFIA_TABELA=tabela):
                acha = lambda q, atual: re.findall(expressao(q, atual), texto)
                self.assertNotIn('ainda', formas_antigas())
                self.assertEqual(acha('ainda que', True), ['aindaque', 'ainda que'])
                self.assertEqual(acha('ainda que uma', True), ['aindaque huma', 'ainda que uma'])
                self.assertEqual(acha('ainda que', False), ['ainda que'])
                self.assertEqual(acha('ainda', True), ['ainda', 'ainda'])


class TabelaDeGrafiaTests(TestCase):
    def test_linhas_conferidas_sao_mantidas(self):
        from corpus_digital.busca import normalizar
        from corpus_digital.grafia import gravar_tabela, ler_tabela
        from corpus_digital.models import Obra, Trecho
        obra = Obra.objects.create(titulo='T', autor='A', slug='t', caminho_arquivo='t.xml')
        texto = 'A corolla amarella, e a corolla.'
        Trecho.objects.create(obra=obra, ordem=0, ancora='tr-1', tipo='p', texto=texto,
                              texto_busca=normalizar(texto))
        with TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            vero = raiz / 'data' / 'grafia' / 'vero'
            vero.mkdir(parents=True)
            (vero / 'pt_BR.aff').write_text('SET UTF-8\nFLAG UTF-8\n', encoding='utf-8')
            (vero / 'pt_BR.dic').write_text('3\ncorola\namarela\ne\n', encoding='utf-8')
            (raiz / 'obras').mkdir()
            tabela = raiz / 'formas.csv'
            gravar_tabela([{'forma': 'amarella', 'atual': 'amarelo (conferir)', 'frequencia': 1,
                            'metodo': 'manual', 'conferida': 'sim'}], tabela)
            with override_settings(BASE_DIR=raiz, CORPUS_XML_ROOT=raiz / 'obras', GRAFIA_TABELA=tabela):
                call_command('gerar_tabela_grafia', stdout=io.StringIO())
                linhas = {l['forma']: l for l in ler_tabela(tabela)}
        self.assertEqual(linhas['corolla']['atual'], 'corola')
        self.assertEqual(linhas['corolla']['frequencia'], '2')
        self.assertEqual(linhas['amarella']['atual'], 'amarelo (conferir)')  # conferida: não muda
        self.assertNotIn('corola', linhas)  # já está na grafia atual
