"""Pasta do córpus, sem depender do Django.

O córpus fica num repositório próprio (brunomaroneze/corpusHistoricoMedicina).
CORPUS_DIR indica a pasta dele; sem a variável, usa-se a pasta "corpus" dentro do
projeto (assim faz a implantação na VPS) ou, no computador, o clone ao lado deste.

Usado por dicbio/settings.py e pelos scripts de scripts/, que rodam fora do Django.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def pasta_do_corpus():
    if os.environ.get('CORPUS_DIR'):
        return Path(os.environ['CORPUS_DIR'])
    for pasta in (BASE_DIR / 'corpus', BASE_DIR.parent / 'corpusHistoricoMedicina'):
        if pasta.is_dir():
            return pasta
    return BASE_DIR.parent / 'corpusHistoricoMedicina'


def pasta_das_obras():
    """Pasta dos XML TEI do córpus. Para os scripts: lê antes o .env do projeto,
    como faz o settings.py, caso CORPUS_DIR esteja definido lá."""
    try:
        from dotenv import load_dotenv
        load_dotenv(BASE_DIR / '.env')
    except ImportError:
        pass
    return pasta_do_corpus() / 'obras'
