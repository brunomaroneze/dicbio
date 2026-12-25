# Site na VPS

O mesmo serviço atende dois endereços: o do dicionário (`dicbio.org`) e o do córpus (`corpus.dicbio.org`, variável `CORPUS_HOST`). O córpus vem do repositório `corpusHistoricoMedicina` (ramo `main`).

A cada 10 minutos, a VPS verifica se o `main` de algum dos dois repositórios mudou. Se mudou, prepara uma versão completa numa pasta nova (banco SQLite, HTML das obras, arquivos estáticos), confere se as páginas abrem e só então a põe no ar. Se algo falhar, o site anterior continua funcionando.

## Instalação (uma vez)

1. No painel do domínio, apontar os registros `A` de `dicbio.org`, `www` e `corpus` para o IP da VPS, sem mexer em `conferencia`. Conferir com `getent hosts dicbio.org`.
2. Na VPS, com estes arquivos já no `main`:

       git clone --depth 1 -b main https://github.com/brunomaroneze/dicbio.git ~/dicbio-site-instalar
       sudo bash ~/dicbio-site-instalar/implantacao/instalar.sh dicbio.org

3. Ativar o HTTPS:

       sudo certbot --nginx --redirect -d dicbio.org -d www.dicbio.org
       sudo certbot --nginx --redirect -d corpus.dicbio.org

## Imagens

O site usa `/srv/dicbio/imagens`, a mesma pasta da conferência, mas **sem senha** e só para as obras liberadas (Bluteau, Carvalho, Imbert, Semedo e Vandelli). Nas demais aparece "Imagem indisponível" e, se houver, o link para o `facs` original. Para copiar as imagens de uma obra, ver `revisao/README.md`, no repositório do córpus. Depois de copiar, refazer o site:

    sudo truncate -s 0 /srv/dicbio/site/publicado.txt
    sudo systemctl start dicbio-site-atualizar.service

Para liberar uma obra: incluí-la, com o crédito, em `OBRAS_COM_IMAGENS`, em `dicbio/settings.py`; acrescentar o nome do arquivo XML à lista da linha `location ~ ^/imagens/` nos dois arquivos do nginx da VPS (`/etc/nginx/sites-available/dicbio-site` e `/etc/nginx/sites-available/dicbio-corpus`) e nos dois blocos correspondentes de `instalar.sh`; depois, `sudo nginx -t && sudo systemctl reload nginx`. Por exemplo, para os vols. 3 a 10 do Bluteau:

       sudo sed -i 's/(?:bluteau01|bluteau02|/(?:bluteau0[1-9]|bluteau10|/' /etc/nginx/sites-available/dicbio-site /etc/nginx/sites-available/dicbio-corpus
       sudo nginx -t && sudo systemctl reload nginx

## Uso cotidiano

- **Publicar:** levar as mudanças ao `main`. Para não esperar: `sudo systemctl start dicbio-site-atualizar.service`
- **A atualização falhou:** `journalctl -u dicbio-site-atualizar -n 40`
- **O site não abre:** `journalctl -u dicbio-site -n 40`
- **Verbetes provisórios:** ficam ocultos enquanto houver "Verbete provisório" em `Credits` (`DadosDoDicionario.csv`) ou em alguma definição (`definitions.csv`), ou enquanto uma definição estiver vazia. Preenchidos os dois, aparecem na atualização seguinte, sem outro passo.
- **PDF:** gerar no computador (`pip install -r requirements-local.txt` e `python manage.py generate_full_pdf`) e fazer o commit de `mediafiles/dicionario_completo.pdf`.
- **Voltar à versão anterior** (vale até o próximo commit no `main`):

       ls /srv/dicbio/site/versoes
       sudo ln -sfn /srv/dicbio/site/versoes/PASTA /srv/dicbio/site/atual
       sudo systemctl restart dicbio-site

- **O instalador mudou:** repetir o passo 2 com o repositório atualizado. A configuração do nginx e a chave secreta são mantidas.
- **`/admin`:** desativado na VPS; o banco é refeito a cada atualização.

## Separação do córpus (dez/2026, uma vez)

O córpus passou para o repositório `corpusHistoricoMedicina`, com a conferência. Fazer na ordem, **antes** de levar o ramo `separar-corpus` ao `develop`:

1. **Conferência.** Ela passa a usar o repositório novo:

       sudo -u dicbio git -C /srv/dicbio/repo remote set-url origin https://github.com/brunomaroneze/corpusHistoricoMedicina.git
       sudo -u dicbio git -C /srv/dicbio/repo fetch --depth 1 origin develop
       sudo -u dicbio git -C /srv/dicbio/repo reset --hard FETCH_HEAD
       sudo truncate -s 0 /srv/dicbio/publicado.txt
       sudo systemctl start dicbio-conferencia.service

   Criar um token *fine-grained* só para o repositório `corpusHistoricoMedicina` (*Issues: Read and write*) e reinstalar o envio, que copia o `envio.py` novo:

       sudo rm /etc/dicbio/token
       sudo bash /srv/dicbio/repo/revisao/vps/instalar_envio.sh

   Conferir uma página de teste e ver se a issue e o pull request aparecem no repositório novo.
2. **DNS.** Criar o registro `A` de `corpus` com o IP da VPS. Conferir com `getent hosts corpus.dicbio.org`.
3. **Site.** Levar o ramo `separar-corpus` ao `main` e repetir o instalador com o repositório atualizado (ele clona o córpus, acrescenta `CORPUS_HOST`, `CORPUS_URL` e `DICIONARIO_URL` a `/etc/dicbio-site/ambiente` e cria `/etc/nginx/sites-available/dicbio-corpus`):

       git -C ~/dicbio-site-instalar pull
       sudo bash ~/dicbio-site-instalar/implantacao/instalar.sh dicbio.org
       sudo certbot --nginx --redirect -d corpus.dicbio.org

   Conferir `https://corpus.dicbio.org` e se `https://dicbio.org/corpus/` redireciona para lá.
