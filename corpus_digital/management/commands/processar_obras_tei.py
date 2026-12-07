import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from corpus_digital.busca import normalizar
from corpus_digital.models import Obra, Trecho
from corpus_digital.tei_html import converter
from verbetes.models import Verbete


class Command(BaseCommand):
    help = 'Converte os arquivos TEI-XML das obras para HTML e salva em arquivos.'

    def add_arguments(self, parser):
        parser.add_argument('--slug', type=str, help='Processa apenas uma obra.')
        parser.add_argument('--force', action='store_true', help='Força reprocessamento.')

    def handle(self, *args, **options):
        slug_especifico = options['slug']
        forcar = options['force']

        corpus_xml_root = Path(getattr(settings, 'CORPUS_XML_ROOT', settings.BASE_DIR / 'corpus_digital' / 'obras'))
        corpus_html_root = Path(getattr(settings, 'CORPUS_HTML_ROOT', settings.BASE_DIR / 'corpus_digital' / 'obras_html'))
        corpus_html_root.mkdir(parents=True, exist_ok=True)

        obras = Obra.objects.all()
        if slug_especifico:
            obras = obras.filter(slug=slug_especifico)

        if not obras.exists():
            self.stdout.write(self.style.WARNING('Nenhuma obra para processar.'))
            return

        slugs_verbetes = set(Verbete.objects.values_list('slug', flat=True))
        if not slugs_verbetes:
            raise CommandError('Não há verbetes no banco. Execute antes import_dictionary_data.')

        falhas = []
        for obra in obras:
            connection.close_if_unusable_or_obsolete()
            self.stdout.write(f'Processando: {obra.titulo}')

            # Também reprocessa as obras convertidas antes de haver o sumário.
            ja_processada = all((corpus_html_root / f'{obra.slug}{ext}').exists()
                                for ext in ('.html', '.sumario.json')) and obra.trechos.exists()

            if ja_processada and not forcar:
                self.stdout.write(self.style.NOTICE(f'  Ignorando {obra.titulo}.'))
                continue

            caminho_relativo = Path(obra.caminho_arquivo)
            if caminho_relativo.parts and caminho_relativo.parts[0] == 'obras':
                caminho_relativo = Path(*caminho_relativo.parts[1:])

            caminho_xml = corpus_xml_root / caminho_relativo

            if not caminho_xml.exists():
                falhas.append(obra.slug)
                self.stderr.write(self.style.ERROR(f'  Arquivo não encontrado: {caminho_xml}'))
                continue

            try:
                html_content, secoes, trechos = converter(caminho_xml, slugs_verbetes)

                caminho_html = corpus_html_root / f'{obra.slug}.html'
                caminho_html.write_text(html_content, encoding='utf-8')
                # O sumário fica ao lado do HTML, pois os ids das seções são os dele.
                (corpus_html_root / f'{obra.slug}.sumario.json').write_text(
                    json.dumps(secoes, ensure_ascii=False), encoding='utf-8')
                # Índice da busca: as âncoras são os ids deste HTML.
                with transaction.atomic():
                    obra.trechos.all().delete()
                    Trecho.objects.bulk_create(
                        [Trecho(obra=obra, ordem=i, texto_busca=normalizar(t['texto']), **t)
                         for i, t in enumerate(trechos)],
                        batch_size=2000)
                self.stdout.write(f'  {len(trechos)} trechos no índice da busca.')

                self.stdout.write(self.style.SUCCESS(f'  Sucesso!'))

            except Exception as e:
                falhas.append(obra.slug)
                self.stderr.write(self.style.ERROR(f'  Erro em {obra.titulo}: {e}'))

        if falhas:
            raise CommandError('Obras com erro: ' + ', '.join(falhas))
        self.stdout.write(self.style.SUCCESS('Concluído.'))
