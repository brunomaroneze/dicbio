# A fazer

## Geral

- [ ] Semedo: definir os lemas e criar os verbetes dos termos marcados (139 formas sem verbete, em `relatorios/lemas_sem_verbete.csv`); até lá, ficam sem verbete e sem link.
- [ ] Equipe: atualizar os membros em `documentacao/textos/tecnicos/equipe.md` (incluir os da FFLCH).
- [ ] UFRGS: logotipo (o texto já está no prefácio).
- [ ] Novaes: completar os 205 verbetes provisórios (ocultos).
- [ ] Verbetes TTL: verificar quais formas latinas não têm ligação com o projeto LiLa.
- [ ] Assistente: a avaliação na página é só Boa/Ruim + comentário. Depois de ver os comentários dos testes, considerar categorias como as da ficha do relatório (Correta, Parcial, Errada, Inventou informação, Não consultou) ou uma escala, gravadas no mesmo registro (`assistente/registro.py`, linhas `tipo: avaliacao`).
- [ ] Datações (`relatorios/primeiras_atestacoes.csv`), nesta ordem:
  - [ ] Conferir as 33 linhas com `comparacao` = "córpus mais antigo": ver a ocorrência na imagem da página, consultar o Houaiss e preencher `datacao_houaiss`. Seis já superam uma data do Houaiss: bulboso, resinoso, fibroso, longitudinal, oblongo e foliáceo.
  - [ ] Atualizar a primeira atestação dos verbetes confirmados.
  - [ ] Conferir nas imagens as 31 atestações que vêm dos vols. 3 a 10 de Bluteau (`marcada_no_xml` = "ainda sem XML"), e as datas desses volumes nas folhas de rosto.
  - [ ] Marcar com `<term>`, nos XML do córpus, as 173 atestações com `marcada_no_xml` = "não" (arquivo e linha estão na tabela).
  - [ ] Rever os lemas provisórios ruibardo (ruibarbo?) e icterice (icterícia?).
  - [ ] Seguir as pistas da coluna `abonacoes_em_bluteau`: procurar a palavra na obra e página citadas, sem esperar a transcrição da obra inteira. A lista das fontes está no `A_FAZER.md` do corpusHistoricoMedicina.
  - [ ] A cada obra nova no córpus, refazer a tabela com `python scripts/primeiras_atestacoes.py`, conferir os verbetes que ele listar em "A conferir" e registrar as decisões em `data/primeiras_atestacoes_decisoes.csv` (explicação no início do script).
  - [ ] Consultar também o Corpus do Português, o Tycho Brahe e o *Dicionário Histórico do Português do Brasil*.
- [ ] Córpus: as tarefas do córpus (transcrição, conferência, grafia, imagens, Bluteau, textos da UFRGS) estão no `A_FAZER.md` do repositório corpusHistoricoMedicina.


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
- [ ] Incluir em `sources.ttl` as obras do córpus que ainda faltam (Novaes, Carvalho, Imbert, Bluteau vol. 1), para as atestações delas terem data.
- [ ] Ligações externas (Wikidata, outros recursos lexicais) para os conceitos e as obras.

### 8. GraphRAG
- [ ] Retomar o teste inicial (a view `verbete_pelo_turtle`, apagada no commit 0ebaf41 e recuperável com `git show 0ebaf41^:verbetes/views.py`).
- [ ] Interface de perguntas em linguagem natural ("Qual é a etimologia de *botânica*?"): o LLM gera a consulta SPARQL (talvez via um servidor MCP sobre o endpoint), executa-a e redige a resposta citando os verbetes.
- [ ] Conjunto de perguntas de teste com respostas esperadas, para medir a qualidade.
- [ ] Controle de custos e abuso: limite de perguntas por usuário e consultas somente leitura.
