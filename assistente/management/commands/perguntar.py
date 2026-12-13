import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from assistente.llm import ErroDoModelo, perguntar

PERGUNTAS_DE_TESTE = Path(__file__).resolve().parents[2] / 'perguntas_teste.txt'


def resumo(r):
    """Tempo, tokens e custo, ex.: 1.6 s · 3.120 tokens de entrada, 410 de saída · R$ 0,0026"""
    def milhar(n):
        return f'{n:,}'.replace(',', '.')
    custo = f'{r["custo"]:.4f}'.replace('.', ',')
    return (f"{round(r['segundos'], 1)} s · {milhar(r['tokens_entrada'])} tokens de entrada, "
            f"{milhar(r['tokens_saida'])} de saída · R$ {custo}")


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
        total = {'tokens_entrada': 0, 'tokens_saida': 0, 'custo': 0, 'segundos': 0}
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
            self.stdout.write(self.style.SUCCESS(f"  ({resumo(r)})"))
            for chave in total:
                total[chave] += r[chave]
        if len(perguntas) > 1:
            self.stdout.write(self.style.SUCCESS(
                f"\nTotal de {len(perguntas)} perguntas: {resumo(total)}"))
