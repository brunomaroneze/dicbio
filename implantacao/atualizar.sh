#!/bin/bash
# Executado pelo systemd, como usuário dicbio: prepara uma versão completa do site
# (código, córpus, banco e HTML) numa pasta nova e só a põe no ar se tudo der certo.
# A versão muda quando muda o dicbio (ramo de ramo.txt) ou o córpus (ramo main).
set -euo pipefail
BASE=/srv/dicbio/site
RAMO=$(cat "$BASE/ramo.txt")
cd "$BASE/repo"
git fetch --quiet --depth 1 origin "$RAMO"
NOVO=$(git rev-parse FETCH_HEAD)
git -C "$BASE/repo-corpus" fetch --quiet --depth 1 origin main
NOVO_CORPUS=$(git -C "$BASE/repo-corpus" rev-parse FETCH_HEAD)
if [ "$NOVO $NOVO_CORPUS" = "$(cat "$BASE/publicado.txt")" ]; then
  exit 0
fi

mkdir -p "$BASE/versoes"
VERSAO="$BASE/versoes/$(date +%Y%m%d-%H%M%S)-${NOVO:0:7}"
trap 'rm -rf "$VERSAO"' ERR
mkdir "$VERSAO"
git archive "$NOVO" | tar -x -C "$VERSAO"
# O córpus vai para a pasta "corpus" da versão (ver CORPUS_DIR em dicbio/settings.py).
mkdir "$VERSAO/corpus"
git -C "$BASE/repo-corpus" archive "$NOVO_CORPUS" | tar -x -C "$VERSAO/corpus"
cd "$VERSAO"
PY="$BASE/venv/bin/python"
export PYTHONUTF8=1
"$PY" -m pip install --quiet --disable-pip-version-check -r requirements.txt

rm -f corpus_digital/obras_html/*.html
prepara() {
  "$PY" manage.py migrate &&
  "$PY" manage.py extract_corpus_terms --force-regen &&
  "$PY" manage.py import_obra_metadata &&
  "$PY" manage.py import_dictionary_data &&
  "$PY" manage.py processar_obras_tei --force &&
  "$PY" manage.py collectstatic --noinput
}
prepara > preparacao.log 2>&1 || { tail -n 20 preparacao.log; false; }

# Conferência antes de pôr no ar.
"$PY" manage.py shell -v 0 -c '
from django.conf import settings
from django.test import Client
from corpus_digital.models import Obra
from verbetes.models import OcorrenciaCorpus, Verbete
assert settings.CORPUS_DIR == settings.BASE_DIR / "corpus", settings.CORPUS_DIR
xml = len(list(settings.CORPUS_XML_ROOT.glob("*.xml")))
assert Obra.objects.count() == xml, "faltam obras no banco"
assert OcorrenciaCorpus.objects.exists(), "não há ocorrências"
dicionario = ["/", "/consulta/", "/documentacao/"]
dicionario += [f"/consulta/{v.slug}/" for v in Verbete.objects.all()[:5]]
corpus = ["/", "/busca/?q=planta", "/documentacao/"]
corpus += [f"/{o.slug}/" for o in Obra.objects.all()]
for host, enderecos in ((settings.ALLOWED_HOSTS[0], dicionario), (settings.CORPUS_HOST, corpus)):
    c = Client(headers={"host": host})
    for e in enderecos:
        r = c.get(e, secure=True)
        assert r.status_code == 200, f"{host}{e}: {r.status_code}"
r = Client(headers={"host": settings.ALLOWED_HOSTS[0]}).get("/corpus/", secure=True)
assert r.status_code == 301, f"/corpus/ não redireciona: {r.status_code}"
for o in Obra.objects.all():
    for ext in (".html", ".sumario.json"):
        assert (settings.BASE_DIR / "corpus_digital/obras_html" / f"{o.slug}{ext}").exists(), o.slug + ext
'

ln -sfn "$VERSAO" "$BASE/atual.novo"
mv -T "$BASE/atual.novo" "$BASE/atual"
trap - ERR
echo "$NOVO $NOVO_CORPUS" > "$BASE/publicado.txt"
touch "$BASE/reiniciar"   # o systemd, como root, reinicia o serviço

# Guarda as 3 últimas versões, para poder voltar atrás.
ls -1d "$BASE"/versoes/* | head -n -3 | xargs -r rm -rf
echo "Publicado: dicbio $NOVO, córpus $NOVO_CORPUS"
