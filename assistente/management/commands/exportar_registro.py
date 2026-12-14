import csv
import json
import sys

from django.core.management.base import BaseCommand, CommandError

from assistente.registro import arquivo_de_registro, juntar_avaliacoes, ler_registro

COLUNAS = ['id', 'data_hora', 'testador', 'modelo', 'pergunta', 'resposta', 'ferramentas',
           'segundos', 'tokens_entrada', 'tokens_saida', 'custo', 'erro',
           'avaliacao_testador', 'comentario_testador', 'avaliacao', 'observacoes']


class Command(BaseCommand):
    help = ('Exporta o registro das perguntas do assistente para uma planilha CSV, com as '
            'colunas da ficha de avaliação (avaliacao e observacoes vêm em branco; '
            'avaliacao_testador e comentario_testador trazem o que o testador marcou na página).')

    def add_arguments(self, parser):
        parser.add_argument('--registro', help='Arquivo do registro (padrão: ASSISTENTE_REGISTRO).')
        parser.add_argument('--saida', help='Arquivo CSV de saída (padrão: a tela).')
        parser.add_argument('--anonimo', action='store_true',
                            help='Troca os nomes dos testadores por T1, T2... (para publicação).')

    def handle(self, *args, registro=None, saida=None, anonimo=False, **options):
        caminho = registro or arquivo_de_registro()
        if not caminho:
            raise CommandError('Indique o arquivo com --registro ou defina ASSISTENTE_REGISTRO.')
        try:
            linhas = juntar_avaliacoes(ler_registro(caminho))
        except FileNotFoundError:
            raise CommandError(f'Registro não encontrado: {caminho}')

        codigos = {}
        destino = open(saida, 'w', encoding='utf-8-sig', newline='') if saida else sys.stdout
        try:
            # Ponto e vírgula: o Excel em português abre direto, com a vírgula decimal.
            escritor = csv.DictWriter(destino, fieldnames=COLUNAS, extrasaction='ignore',
                                      delimiter=';')
            escritor.writeheader()
            for linha in linhas:
                if anonimo:
                    nome = linha.get('testador', '')
                    linha['testador'] = codigos.setdefault(nome, f'T{len(codigos) + 1}')
                linha['ferramentas'] = '; '.join(
                    f"{f['ferramenta']}({f['argumentos'] if isinstance(f['argumentos'], str) else json.dumps(f['argumentos'], ensure_ascii=False)})"
                    for f in linha.get('ferramentas', []))
                for campo in ('segundos', 'custo'):
                    if isinstance(linha.get(campo), float):
                        linha[campo] = str(linha[campo]).replace('.', ',')
                escritor.writerow(linha)
        finally:
            if saida:
                destino.close()
        if saida:
            self.stderr.write(self.style.SUCCESS(f'{len(linhas)} perguntas exportadas para {saida}.'))
