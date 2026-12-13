import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from assistente.llm import ErroDoModelo, perguntar

PERGUNTAS_DE_TESTE = Path(__file__).resolve().parents[2] / 'perguntas_teste.txt'


class Command(BaseCommand):
    help = ('Faz uma pergunta ao assistente (protótipo de RAG) e mostra a resposta e as '
            'ferramentas consultadas. Sem pergunta, roda as perguntas de teste.')

    def add_arguments(self, parser):
        parser.add_argument('pergunta', nargs='?')
        parser.add_argument('--detalhes', action='store_true',
                            help='Mostra também o que cada ferramenta devolveu.')

    def handle(self, *args, pergunta=None, detalhes=False, **options):
        perguntas = [pergunta] if pergunta else [
            linha.strip() for linha in PERGUNTAS_DE_TESTE.read_text(encoding='utf-8').splitlines()
            if linha.strip() and not linha.startswith('#')]
        for p in perguntas:
            self.stdout.write(self.style.HTTP_INFO(f'\n### {p}'))
            try:
                r = perguntar(p)
            except ErroDoModelo as erro:
                raise CommandError(str(erro))
            for c in r['chamadas']:
                self.stdout.write(self.style.NOTICE(f"  -> {c['ferramenta']}({c['argumentos']})"))
                if detalhes:
                    self.stdout.write(json.dumps(c['resultado'], ensure_ascii=False, indent=1)[:3000])
            self.stdout.write(r['resposta'])
            self.stdout.write(self.style.SUCCESS(f"  ({r['segundos']} s)"))
