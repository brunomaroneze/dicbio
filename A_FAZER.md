# A fazer

## Geral

- [ ] Semedo: definir os lemas e criar os verbetes dos termos marcados (139 formas sem verbete, em `relatorios/lemas_sem_verbete.csv`); até lá, ficam sem verbete e sem link.
- [ ] Equipe: atualizar os membros em `documentacao/textos/tecnicos/equipe.md` (incluir os da FFLCH e da UFRGS).
- [ ] UFRGS: logotipo (o texto já está no prefácio).
- [ ] Imagens: verificar as licenças de Santucci (Duke), Novaes (National Library of Medicine) e Brotero (autorização da Universidade de Coimbra ou Google Books). Até lá, "Imagem indisponível".
- [ ] Brotero 2: decidir o que fazer com as pp. 138 e 302, em branco.
- [ ] Novaes: completar os 205 verbetes provisórios (ocultos).
- [ ] Carvalho: conferir o relatório `carvalhoavisotranskribus/scripts/relatorios/hifen_palavras_raras.txt` (em `corpus_digital/obras`, fora do Git).
- [ ] Brotero 2: conferir os 26 relatórios de `brotero2transkribus/revisao/` (em `corpus_digital/obras`, fora do Git).
- [ ] Verbetes TTL: verificar quais formas latinas não têm ligação com o projeto LiLa.
- [ ] Grafia: conferir `data/grafia/formas.csv` (preencher `conferida` nas linhas revistas, a começar pelas `regras: …` mais frequentes). A forma atual pode ter mais de uma palavra (aindaque → ainda que).
- [ ] Línguas: conferir `relatorios/linguas_nao_marcadas.csv` (gerado por `scripts/listar_linguas_nao_marcadas.py`; as frases vêm primeiro). Frases e termos latinos isolados → `<foreign xml:lang="la">` (francês: `fr`; grego: `grc`); nomes científicos de plantas e animais → `<name type="taxon">`; o `<form xml:lang="la">` dos verbetes de Brotero e Vandelli fica como está.
- [ ] Frases: conferir os `<s>` marcados automaticamente por `scripts/marcar_sentencas.py` (ainda sem `xml:id`) e depois numerá-los, continuando a numeração dos `<s>` que já existiam.
- [ ] Testes: os 2 testes de `verbetes/tests.py` (`ImportarOcorrenciasTests`) falham porque `import_dictionary_data` lê `data/DadosDoDicionario.csv` para ocultar os provisórios, e o teste não cria esse arquivo na pasta temporária. Corrigir o teste ou o comando, sem mudar a implantação.
- [ ] Assistente: a avaliação na página é só Boa/Ruim + comentário. Depois de ver os comentários dos testes, considerar categorias como as da ficha do relatório (Correta, Parcial, Errada, Inventou informação, Não consultou) ou uma escala, gravadas no mesmo registro (`assistente/registro.py`, linhas `tipo: avaliacao`).


## RDF, ontologia e dados abertos

As etapas estão em ordem de dependência: cada uma pressupõe as anteriores (as etapas 7 e 8 podem andar em paralelo).

### 1. Concluir a conversão dos verbetes para RDF
- [ ] Validar os verbetes revisados pela skill `revisar-verbete` (Bruno).
- [ ] Validação SHACL automática a cada push (GitHub Actions), para que nenhum verbete quebrado entre no `main`.

### 2. URIs permanentes (w3id.org)
- [ ] Escolher o esquema de URIs (por ex. `https://w3id.org/dicbio/ontology/`, `.../recurso/`, `.../fontes/`, `.../autores/`) e pedir o registro no repositório `perma-id/w3id.org` (pull request com um `.htaccess`).
- [ ] Negociação de conteúdo no site: o mesmo URI devolve HTML para navegadores e Turtle/JSON-LD para máquinas (exigido pelo LOV e pela nuvem de Linked Data).
- [ ] Trocar os URIs `dicbio.fflch.usp.br` pelos URIs permanentes na ontologia, no SHACL, nos verbetes, no `corpus_index.ttl` e nos `ref` dos XML TEI.

### 3. Ontologia 1.0
- [ ] Completar os metadados exigidos/recomendados pelo LOV: `vann:preferredNamespacePrefix`, `vann:preferredNamespaceUri`, rótulos e definições também em inglês (`@en`), `dcterms:creator` com ORCID, `owl:versionIRI` já no w3id.
- [ ] Congelar a versão 1.0 (tag no Git; o arquivo da versão fica imutável em `.../ontology/1.0/`).
- [ ] Gerar a documentação HTML (WIDOCO ou pyLODE), aproveitando o texto de `data/DicBio_Ontology_1.0_skeleton.md`, e colocá-la num menu do site.

### 4. Publicação dos dados
- [ ] Dump completo para download (Turtle e JSON-LD, num único arquivo compactado), com uma descrição VoID/DCAT do conjunto de dados (licença, tamanho, endpoint, data).
- [ ] SPARQL endpoint no site (Fuseki ou Oxigraph na VPS), somente leitura, com limite de tempo por consulta e algumas consultas de exemplo na página.

### 5. DOIs (Zenodo)
- [ ] Ligar o repositório ao Zenodo: cada release no GitHub gera um DOI versionado, mais um DOI "conceito" que aponta sempre para a última versão.
- [ ] Decidir as unidades: um DOI para a ontologia, um para o conjunto de dados (dump) e talvez um para o software do site. Para cada verbete, o URI w3id basta (citação = URI + DOI do conjunto de dados).
- [ ] Atualizar o `CITATION.cff` (versão, DOI; licença MIT só para o código, CC BY 4.0 para dados e ontologia).

### 6. Divulgação
- [ ] Registrar a ontologia no LOV.
- [ ] Registrar o conjunto de dados na nuvem LLOD (linguistic-lod.org) e na nuvem LOD.
- [ ] Divulgar nas listas do W3C OntoLex e da comunidade LLOD; considerar um artigo (por ex. conferência LDK ou periódico de dados/Semantic Web).

### 7. Integração entre o RDF e o córpus
- [ ] Rodar `scripts/numerar_tags.py` quando o grafo for finalizado (o Carvalho e o Imbert já estão no `MAPA_OBRAS`). Até lá, os `<term>` sem `xml:id` (o Semmedo quase inteiro, as marcações novas do Santucci) ficam fora do índice.
- [x] Gerar as atestações e o `corpus_index.ttl` diretamente das anotações dos termos nos XML (`scripts/gerar_indice_ttl.py`; relatório em `relatorios/indice_corpus_revisao.csv`).
- [ ] Conferir o `corpus_index.ttl` pelo SHACL junto com os verbetes.
- [ ] Cálice: marcar no Vandelli a forma latina "calix" (`form_calix_lat`, em `data/entries/calice.ttl`) para ligá-la a uma atestação. A ligação é feita pela ocorrência: um `<term ref="…/entry_calyx_senseN">Calix</term>` no `diciovandelli.xml`, seguido de `numerar_tags.py` e `gerar_indice_ttl.py`. Antes de marcar, decidir: (a) qual ocorrência (a argumentação cita a p. 249; "Calix" aparece sem marcação no item 105, `p_vandelli_0874`, e em "Consta de Calix, Corolla…"); (b) se nesse ponto "Calix" é o latim científico ou a palavra portuguesa grafada à latina (nesse caso, a forma seria de `entry_calice`); (c) se latim, qual acepção de *calyx* (a 2, "corola das flores", é a mais próxima). O script grava o texto da ocorrência como `@pt`; ajustar se for latim.
- [ ] Incluir em `sources.ttl` as obras do córpus que ainda faltam (Novaes, Carvalho, Imbert), para as atestações delas terem data.
- [ ] Ligações externas (Wikidata, outros recursos lexicais) para os conceitos e as obras.

### 8. GraphRAG
- [ ] Retomar o teste inicial (a view `verbete_pelo_turtle`, apagada no commit 0ebaf41 e recuperável com `git show 0ebaf41^:verbetes/views.py`).
- [ ] Interface de perguntas em linguagem natural ("Qual é a etimologia de *botânica*?"): o LLM gera a consulta SPARQL (talvez via um servidor MCP sobre o endpoint), executa-a e redige a resposta citando os verbetes.
- [ ] Conjunto de perguntas de teste com respostas esperadas, para medir a qualidade.
- [ ] Controle de custos e abuso: limite de perguntas por usuário e consultas somente leitura.
