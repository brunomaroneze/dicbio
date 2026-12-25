"""
Django settings for dicbio project.
"""

from pathlib import Path
import os
from dotenv import load_dotenv # Importe as bibliotecas necessárias

# Build paths inside the project like this: BASE_DIR / 'subdir'.
# BASE_DIR aponta para a pasta 'web'
BASE_DIR = Path(__file__).resolve().parent.parent

# --- CARREGAMENTO DAS VARIÁVEIS DE AMBIENTE ---
# Carrega as variáveis do arquivo .env localizado na BASE_DIR (web/.env)
dotenv_path = BASE_DIR / '.env'
load_dotenv(dotenv_path=dotenv_path)
# -----------------------------------------------


# --- CONFIGURAÇÕES DE SEGURANÇA E AMBIENTE ---
# SECURITY WARNING: keep the secret key used in production secret!
# A chave secreta agora é lida do arquivo .env
SECRET_KEY = os.environ.get('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
# O valor de DEBUG (True/False) é controlado pelo .env
# O 'True' é um valor padrão caso a variável não seja encontrada
DEBUG = os.environ.get('DEBUG', 'False').lower() in ('true', '1', 't')

# ALLOWED_HOSTS controla quais domínios podem servir o site.
# Lemos do .env, separando por vírgula se houver mais de um.
ALLOWED_HOSTS_STRING = os.environ.get('ALLOWED_HOSTS', '')
ALLOWED_HOSTS = [host.strip() for host in ALLOWED_HOSTS_STRING.split(',') if host.strip()]
# -----------------------------------------------

# Esta linha para tentar resolver o erro de contradictory headers
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'pagina_inicial',
    'verbetes',
    'documentacao',
    # 'diversos', # Este app foi consolidado, pode ser removido se não existir mais
    'corpus_digital',
    'assistente',

    # Apps de terceiros que adicionamos
    #'markdownify.apps.MarkdownifyConfig', # Não funcionou quando trocamos o computador
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'dicbio.hosts.HostDoCorpus',  # corpus.dicbio.org usa as rotas de dicbio/urls_corpus.py
#    'whitenoise.middleware.WhiteNoiseMiddleware', # Para servir arquivos estáticos em produção
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'dicbio.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'], # Mantém a pasta de templates compartilhada
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media', # Para acessar a pasta /media/
            ],
            # Adicionando a biblioteca de templatetags customizadas
            'libraries': {
                'custom_filters': 'verbetes.templatetags.verbetes_extras',
            }
        },
    },
]

WSGI_APPLICATION = 'dicbio.wsgi.application'


# --- CONFIGURAÇÃO DO BANCO DE DADOS ---
DJANGO_ENV = os.environ.get('DJANGO_ENV', 'development') # Padrão para 'development'

# SQLite também em produção: o banco é só de leitura e é refeito a partir dos
# arquivos do repositório a cada atualização do site (ver implantacao/).
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',  # criado pelo "migrate", se não existir
    }
}
# -----------------------------------------------------------------


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/
LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'
USE_I18N = True
USE_TZ = True # USE_L10N está obsoleto no Django 5, USE_TZ é o correto.


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage' # Para produção, usando WhiteNoise para servir arquivos estáticos de forma eficiente

if DJANGO_ENV == 'production':
    # Em produção, você também precisará desta configuração:
    STATIC_ROOT = BASE_DIR / 'staticfiles'
else:
    # Em desenvolvimento, o Django serve os arquivos estáticos diretamente
    STATIC_ROOT = None


# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# --- MINHAS CONFIGURAÇÕES PERSONALIZADAS ---
# O córpus fica num repositório próprio (brunomaroneze/corpusHistoricoMedicina).
# CORPUS_DIR indica a pasta dele; sem a variável, usa-se a pasta "corpus" dentro do
# projeto (assim faz a implantação na VPS) ou, no computador, o clone ao lado deste.
def _pasta_do_corpus():
    if os.environ.get('CORPUS_DIR'):
        return Path(os.environ['CORPUS_DIR'])
    for pasta in (BASE_DIR / 'corpus', BASE_DIR.parent / 'corpusHistoricoMedicina'):
        if pasta.is_dir():
            return pasta
    return BASE_DIR.parent / 'corpusHistoricoMedicina'


CORPUS_DIR = _pasta_do_corpus()
CORPUS_XML_ROOT = CORPUS_DIR / 'obras'
CORPUS_DOC_ROOT = CORPUS_DIR / 'documentacao'
GRAFIA_TABELA = CORPUS_DIR / 'grafia' / 'formas.csv'

# Endereços dos dois sites. Com CORPUS_HOST (por exemplo, corpus.dicbio.org), o córpus
# é servido nesse endereço e dicbio.org/corpus/... redireciona para lá. Sem ele (no
# computador), o córpus fica em /corpus/ no mesmo endereço do dicionário.
# CORPUS_URL e DICIONARIO_URL são usados nos links de um site para o outro; vazios,
# os links ficam relativos.
CORPUS_HOST = os.environ.get('CORPUS_HOST', '').strip()
CORPUS_URL = os.environ.get('CORPUS_URL', f'https://{CORPUS_HOST}' if CORPUS_HOST else '').rstrip('/')
DICIONARIO_URL = os.environ.get('DICIONARIO_URL', '').rstrip('/')

# Imagens das obras: IMAGENS_ROOT contém as pastas OBRA_imagens. Em produção,
# quem serve IMAGENS_URL é o nginx.
IMAGENS_ROOT = Path(os.environ.get('IMAGENS_ROOT') or CORPUS_XML_ROOT)
IMAGENS_URL = '/imagens/'

# Obras (nome do arquivo XML, sem extensão) cujas imagens podem ser exibidas no site.
# Nas demais aparece "Imagem indisponível", até que as licenças sejam verificadas.
# Ao incluir uma obra, liberar também a pasta no nginx (ver implantacao/README.md).
# O valor é o crédito mostrado sob a imagem: instituição, endereço e situação legal.
OBRAS_COM_IMAGENS = {
    'carvalhoaviso': (
        'Biblioteca Pública de Évora, Coleção Manizola', '', 'imagens cedidas ao projeto'),
    'diciovandelli': (
        'Smithsonian Libraries / Biodiversity Heritage Library, via Internet Archive',
        'https://archive.org/details/diccionariodost00vand', 'sem restrições conhecidas de direito autoral'),
    'fazendeiroimbert': (
        'Wellcome Library, via Internet Archive',
        'https://archive.org/details/b29341152', 'domínio público'),
    'observSemmedo': (
        'Biblioteca Nacional Central de Roma / Google, via Internet Archive',
        'https://archive.org/details/bub_gb_qCVH54Hs2i0C', 'domínio público'),
    'bluteau01': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-01-completo', 'domínio público'),
    'bluteau02': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-02-completo', 'domínio público'),
    'bluteau03': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-03-completo', 'domínio público'),
    'bluteau04': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-04-completo', 'domínio público'),
    'bluteau05': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-05-completo', 'domínio público'),
    'bluteau06': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-06-completo', 'domínio público'),
    'bluteau07': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-07-completo', 'domínio público'),
    'bluteau08': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-08-completo', 'domínio público'),
    'bluteau09': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-09-completo', 'domínio público'),
    'bluteau10': (
        'Biblioteca Brasiliana Guita e José Mindlin (USP), via Internet Archive',
        'https://archive.org/details/002994-10-completo', 'domínio público'),
}

# --- Configuração de Cache ---
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-dicbio-cache', # Nome único para o cache
        'TIMEOUT': 86400, # 24 horas
    }
}

# --- Markdownify (para renderizar markdown em templates) ---
MARKDOWNIFY = {
   "default": {
      "STRIP": False,
      "WHITELIST_TAGS": [
          'a', 'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
          'ul', 'ol', 'li', 'em', 'strong', 'blockquote',
          'code', 'pre', 'br',
      ]
   }
}
# ----------------------------------------------------

# ... (outras configurações) ...

# Configuração para arquivos de Mídia (uploads de usuários ou arquivos gerados)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'mediafiles' # Cria uma pasta 'mediafiles' na raiz do projeto


# --- Assistente (protótipo de RAG) ---
# Modelo de linguagem com API no formato da OpenAI. Padrão: Ollama no próprio
# computador. Para a Maritaca: ASSISTENTE_URL=https://chat.maritaca.ai/api,
# ASSISTENTE_MODELO=S5, ASSISTENTE_CHAVE=<chave> e ASSISTENTE_RACIOCINIO vazio. A página /assistente/ só
# existe com ASSISTENTE_ATIVO (por padrão, só no DEBUG).
ASSISTENTE_ATIVO = os.environ.get('ASSISTENTE_ATIVO', str(DEBUG)).lower() in ('true', '1', 't')
ASSISTENTE_URL = os.environ.get('ASSISTENTE_URL', 'http://localhost:11434/v1')
ASSISTENTE_MODELO = os.environ.get('ASSISTENTE_MODELO', 'qwen3:8b')
ASSISTENTE_CHAVE = os.environ.get('ASSISTENTE_CHAVE', '')
# Nível de raciocínio prévio (reasoning_effort): 'none' o desliga (bem mais rápido no
# Qwen3); vazio não manda o parâmetro, para APIs que não o aceitem.
ASSISTENTE_RACIOCINIO = os.environ.get('ASSISTENTE_RACIOCINIO', 'none')
# Preços em reais por milhão de tokens, só para calcular o custo de cada pergunta
# (Maritaca S5 em dez/2026: 0.50 de entrada e 2.50 de saída). Zero no Ollama.
ASSISTENTE_PRECO_ENTRADA = float(os.environ.get('ASSISTENTE_PRECO_ENTRADA', '0'))
ASSISTENTE_PRECO_SAIDA = float(os.environ.get('ASSISTENTE_PRECO_SAIDA', '0'))
# Senha única dos testadores (vazia: página aberta, só para uso local) e arquivo
# do registro das perguntas (vazio: nada é gravado). Na VPS, o registro fica fora
# das pastas de versão, que são recriadas a cada implantação.
ASSISTENTE_SENHA = os.environ.get('ASSISTENTE_SENHA', '')
ASSISTENTE_REGISTRO = os.environ.get('ASSISTENTE_REGISTRO', '')
ASSISTENTE_TEMPO_LIMITE = int(os.environ.get('ASSISTENTE_TEMPO_LIMITE', '300'))

# Na VPS o site roda com o sistema de arquivos só para leitura (ProtectSystem=strict),
# inclusive o db.sqlite3: a sessão (nome do testador) fica num cookie assinado.
SESSION_ENGINE = 'django.contrib.sessions.backends.signed_cookies'

# Erros vão para a saída padrão, que o systemd guarda no journal
# (journalctl -u dicbio-site).
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'loggers': {
        'django.request': {'handlers': ['console'], 'level': 'ERROR', 'propagate': False},
        'assistente': {'handlers': ['console'], 'level': 'INFO', 'propagate': False},
    },
}
