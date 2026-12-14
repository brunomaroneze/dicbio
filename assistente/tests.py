import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings

from .llm import ErroDoModelo, _sem_creditos

RESULTADO = {
    'resposta': 'Parte da flor que contém o pólen.',
    'chamadas': [{'ferramenta': 'consultar_verbete', 'argumentos': '{"termo": "antera"}',
                  'resultado': {'encontrado': True}}],
    'segundos': 1.6, 'tokens_entrada': 2130, 'tokens_saida': 762, 'custo': 0.003,
}


class PaginaDoAssistenteTests(TestCase):
    def setUp(self):
        self.pasta = TemporaryDirectory()
        self.registro = Path(self.pasta.name) / 'registro.jsonl'
        configuracao = override_settings(ASSISTENTE_SENHA='segredo', ASSISTENTE_REGISTRO=str(self.registro),
                                         ASSISTENTE_MODELO='S5', DEBUG=False)
        configuracao.enable()
        self.addCleanup(configuracao.disable)
        self.addCleanup(self.pasta.cleanup)

    def entrar(self, senha='segredo', nome='  Ana   Souza '):
        return self.client.post('/assistente/', {'acao': 'entrar', 'senha': senha, 'nome': nome})

    def linhas_do_registro(self):
        return [json.loads(l) for l in self.registro.read_text(encoding='utf-8').splitlines()]

    def test_sem_senha_mostra_o_formulario_de_entrada(self):
        with mock.patch('assistente.views.perguntar') as perguntar:
            resposta = self.client.post('/assistente/', {'pergunta': 'antera?'})
        self.assertContains(resposta, 'Senha do teste')
        perguntar.assert_not_called()
        self.assertFalse(self.registro.exists())

    def test_senha_errada_nao_entra(self):
        self.assertContains(self.entrar(senha='errada'), 'Senha incorreta.')
        self.assertContains(self.client.get('/assistente/'), 'Senha do teste')

    def test_pergunta_fica_registrada_com_o_nome(self):
        self.entrar()
        with mock.patch('assistente.views.perguntar', return_value=json.loads(json.dumps(RESULTADO))):
            resposta = self.client.post('/assistente/', {'pergunta': 'O que é antera?'})
        self.assertContains(resposta, 'Testando como <strong>Ana Souza</strong>')
        [linha] = self.linhas_do_registro()
        self.assertEqual(linha['testador'], 'Ana Souza')
        self.assertEqual(linha['modelo'], 'S5')
        self.assertEqual(linha['pergunta'], 'O que é antera?')
        self.assertEqual(linha['tokens_entrada'], 2130)
        self.assertEqual(linha['ferramentas'],
                         [{'ferramenta': 'consultar_verbete', 'argumentos': '{"termo": "antera"}'}])
        self.assertEqual(len(linha['id']), 12)
        self.assertContains(resposta, f'value="{linha["id"]}"')

    def perguntar(self):
        self.entrar()
        with mock.patch('assistente.views.perguntar', return_value=json.loads(json.dumps(RESULTADO))):
            self.client.post('/assistente/', {'pergunta': 'O que é antera?'})
        return self.linhas_do_registro()[0]['id']

    def test_avaliacao_fica_registrada_e_pode_ser_refeita(self):
        id_pergunta = self.perguntar()
        r = self.client.post('/assistente/avaliar/', {'id_pergunta': id_pergunta, 'avaliacao': 'ruim'})
        self.assertEqual(r.json(), {'ok': True})
        self.client.post('/assistente/avaliar/', {'id_pergunta': id_pergunta, 'avaliacao': 'boa',
                                                  'comentario': '  Faltou a etimologia. '})
        pergunta, primeira, segunda = self.linhas_do_registro()
        self.assertEqual(primeira['tipo'], 'avaliacao')
        self.assertEqual(primeira['avaliacao'], 'ruim')
        self.assertEqual(segunda['id_pergunta'], id_pergunta)
        self.assertEqual(segunda['testador'], 'Ana Souza')
        self.assertEqual(segunda['comentario'], 'Faltou a etimologia.')

    def test_avaliacao_recusa_pergunta_de_outra_sessao_e_valor_invalido(self):
        id_pergunta = self.perguntar()
        r = self.client.post('/assistente/avaliar/', {'id_pergunta': 'outro', 'avaliacao': 'boa'})
        self.assertEqual(r.status_code, 400)
        r = self.client.post('/assistente/avaliar/', {'id_pergunta': id_pergunta, 'avaliacao': 'ótima'})
        self.assertEqual(r.status_code, 400)
        self.client.post('/assistente/', {'acao': 'sair'})
        r = self.client.post('/assistente/avaliar/', {'id_pergunta': id_pergunta, 'avaliacao': 'boa'})
        self.assertEqual(r.status_code, 403)
        self.assertEqual(len(self.linhas_do_registro()), 1)

    def test_creditos_esgotados_mostram_aviso_e_registram_o_erro(self):
        self.entrar()
        erro = ErroDoModelo('O modelo respondeu com erro 402: saldo insuficiente', creditos_esgotados=True)
        with mock.patch('assistente.views.perguntar', side_effect=erro):
            resposta = self.client.post('/assistente/', {'pergunta': 'antera?'})
        self.assertContains(resposta, 'Os créditos do teste acabaram')
        self.assertNotContains(resposta, 'saldo insuficiente')
        self.assertIn('402', self.linhas_do_registro()[0]['erro'])

    def test_sair_apaga_o_nome_da_sessao(self):
        self.entrar()
        self.client.post('/assistente/', {'acao': 'sair'})
        self.assertContains(self.client.get('/assistente/'), 'Senha do teste')


class CreditosTests(TestCase):
    def test_reconhece_falta_de_saldo(self):
        self.assertTrue(_sem_creditos(402, ''))
        self.assertTrue(_sem_creditos(403, '{"detail": "Insufficient balance"}'))
        self.assertFalse(_sem_creditos(403, '{"detail": "Invalid API key"}'))
        self.assertFalse(_sem_creditos(500, 'credit'))


class ExportarRegistroTests(TestCase):
    def test_exporta_csv_anonimo(self):
        with TemporaryDirectory() as pasta:
            registro = Path(pasta) / 'registro.jsonl'
            registro.write_text('\n'.join(json.dumps(l, ensure_ascii=False) for l in [
                {'id': 'a1', 'data_hora': '2026-12-14T10:00:00-03:00', 'testador': 'Ana', 'modelo': 'S5',
                 'pergunta': 'p1', 'resposta': 'r1', 'segundos': 1.6, 'custo': 0.003,
                 'ferramentas': [{'ferramenta': 'consultar_verbete', 'argumentos': '{"termo": "antera"}'}]},
                {'data_hora': '2026-12-14T10:05:00-03:00', 'testador': 'Beto', 'modelo': 'S5',
                 'pergunta': 'p2', 'erro': 'falhou'},
                {'tipo': 'avaliacao', 'id_pergunta': 'a1', 'data_hora': '2026-12-14T10:01:00-03:00',
                 'testador': 'Ana', 'avaliacao': 'ruim', 'comentario': ''},
                {'tipo': 'avaliacao', 'id_pergunta': 'a1', 'data_hora': '2026-12-14T10:02:00-03:00',
                 'testador': 'Ana', 'avaliacao': 'boa', 'comentario': 'Faltou a data.'},
                {'data_hora': '2026-12-14T10:09:00-03:00', 'testador': 'Ana', 'modelo': 'S5',
                 'pergunta': 'p3', 'resposta': 'r3'},
            ]) + '\n', encoding='utf-8')
            saida = Path(pasta) / 'registro.csv'
            call_command('exportar_registro', registro=str(registro), saida=str(saida), anonimo=True,
                         stderr=io.StringIO())
            linhas = list(csv.DictReader(saida.open(encoding='utf-8-sig'), delimiter=';'))
        self.assertEqual([l['testador'] for l in linhas], ['T1', 'T2', 'T1'])
        self.assertEqual(linhas[0]['ferramentas'], 'consultar_verbete({"termo": "antera"})')
        self.assertEqual(linhas[0]['segundos'], '1,6')
        self.assertEqual(linhas[1]['erro'], 'falhou')
        self.assertEqual(linhas[0]['avaliacao'], '')
        self.assertEqual(linhas[0]['avaliacao_testador'], 'Boa')
        self.assertEqual(linhas[0]['comentario_testador'], 'Faltou a data.')
        self.assertEqual(linhas[2]['avaliacao_testador'], '')
