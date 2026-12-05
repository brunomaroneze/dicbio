# Protocolo de descrição dos termos:

## Entrada lexical:

- O termo que corresponde à entrada do verbete é indicado por "dbres:entry_XXXXX".

- O termo é colocado como "a ontolex:LexicalEntry".

- A propriedade "rdfs:seeAlso" pode ser usada para ligar ao verbete no Wiktionary.

- A propriedade "dicbio:externalEntry" pode ser usada para ligar ao verbete no Dbnary.

- "dcterms:created" indica a data de criação do verbete.

- "dcterms:creator" indica os autores do verbete.

- "lexinfo:partOfSpeech" indica a classe gramatical.

- "ontolex:canonicalForm" indica a forma (prefixada com "form_") canônica, e "ontolex:otherForm" indica as outras formas.

- "ontolex:sense" liga às acepções (no formato "entry_XXXX_sense1").

- "dcterms:language" indica qual é a língua da entrada. A língua é presentada por um IRI do Glottolog (namespace "glotto"). A língua portuguesa é "glotto:port1283".

- As entradas precisam ter a propriedade `dcterms:creator` para incluir o criador da entrada.

-------------------------------------------------
## Formas:

- Os recursos "dbres:form_XXXX" representam formas flexionadas e também formas gráficas encontradas no córpus.

- São indicados com a classe "a ontolex:Form" e precisam conter sempre a representação escrita "ontolex:writtenRep" (com a etiqueta da língua, como @pt, @la etc.). Podem conter também "lexinfo:gender" (no caso dos adjetivos) e "lexinfo:number". Observação: no caso dos substantivos, "lexinfo:gender" fica atribuído à entrada, e não à forma. Masculino é "lexinfo:masculine" e feminino é "lexinfo:feminine". Se necessário atribuir a uma forma latina ou grega, o gênero neutro é "lexinfo:neuter". Nos raros casos de substantivos com mais de um gênero, todos os gêneros devem ser incluídos.

- Formas com inicial maiúscula devem ser registradas distintamente das formas com inicial minúscula. Por exemplo, "botanica" e "Botanica" serão registradas sob as formas "dbres:form_botanica" e "dbres:form_Botanica", respectivamente.

- Se uma forma existe com acento e outra sem acento, a forma com acento recebe o nome "form_XXXX_accent".

- É importante mencionar que a classe "ontolex:Form" foi pensada originalmente apenas para formas flexionadas, não para formas gráficas. Aqui, estamos ampliando o sentido original devido à grande proliferação de formas gráficas no córpus histórico, devido principalmente à necessidade de vincular as atestações do córpus às formas. Se necessário, no futuro pode ser criada uma nova classe para formas gráficas históricas.

--------------------------------------------------

## Acepções:

- As acepções são denominadas "dbres:entry_XXXXX_sense1" e entram na classe "a ontolex:LexicalSense"

- Precisam conter sempre a `skos:definition` (definição); as acepções das entradas em português também devem conter a propriedade `lemonety:etymology` (lista das hipóteses etimológicas).

------------------------------------------------------------------------------------
## Hipóteses etimológicas:

- As hipóteses etimológicas são ligadas às acepções, e não às entradas.

- Uma acepção deve conter a propriedade "lemonety:etymology" seguida da lista das hipóteses etimológicas.

- O nome da hipótese etimológica é indicado por "dbres:etym_XXXXX_sense1"; se houver mais de uma, fica "dbres:etym_XXXXX_sense1_h1".

- A fonte da hipótese é indicada com "dcterms:source".

- Para indicar o processo geral, usa-se "dicbio:etymologicalProcess", e as opções são "dicbio:inherited" (herdadas), "dicbio:borrowed" (empréstimos), "dicbio:created" (neologismos morfológicos) e "dicbio:semanticDerivation" (neologismos semânticos). Novas possibilidades poderão ser criadas. Há ainda duas propriedades de natureza editorial: `dicbio:pendingResearch` para os casos que ainda serão analisados, e `dicbio:outOfScope` para os casos de acepções de entradas de étimos ou de palavras morfologicamente primitivas, que não terão sua etimologia descrita por estarem fora da proposta do dicionário.

- O étimo de uma acepção marcada com `dicbio:borrowed` é necessariamente de outra língua. Já o étimo de uma acepção marcada com `dicbio:semanticEtymon` é outra acepção da mesma língua.

- A explicação discursiva da hipótese entra em "dicbio:etymologicalArgumentation".

- O nível de confiança da hipótese entra em "dicbio:confidenceLevel" e pode ser "dicbio:impossible", "dicbio:improbable", "dicbio:plausible", "dicbio:probable" e "dicbio:certain". O grau de certeza `dicbio:notApplicable` é empregado nos casos em que a hipótese etimológica é marcada como `dicbio:pendingResearch` ou `dicbio:outOfScope`.

- No caso de palavras criadas, usa-se "dicbio:hasWordFormationRelation" para introduzir a explicação morfológica; esta é denominada "dbres:XXXX_derivation", se for um caso de derivação.

- No caso das palavras criadas por derivação, a derivação morfológica "dbres:XXXX_derivation" é indicada com "a morph:WordFormationRelation" e as propriedades "vartrans:source" e "vartrans:target" indicam as relações entre primitivo e derivado, respectivamente. A propriedade "vartrans:category" indica se é derivação sufixal ("dicbio:Suffixation"), prefixal ("dicbio:Prefixation"), composição ("dicbio:Compounding") ou outra.
- No caso das palavras criadas por composição, segue-se o OntoLex-Morph: há uma relação para cada constituinte ("a morph:WordFormationRelation, morph:CompoundRelation"), cada uma com o constituinte em "vartrans:source" e o composto em "vartrans:target", e a hipótese aponta para todas elas com "dicbio:hasWordFormationRelation". Os nomes seguem o padrão "dbres:<composto>_<constituinte>_derivation" (ex.: "dbres:branchiostegus_branchio_derivation" e "dbres:branchiostegus_steg_derivation", no verbete branquióstego).
- Quando os constituintes são radicais que não existem como palavras independentes (ex.: os radicais de origem grega *branchio-* e *-steg-* do latim científico), cada radical recebe uma entrada própria na língua em que a palavra foi formada, com a classe "lexinfo:RootMorph" além de "ontolex:LexicalEntry" (as duas declaradas, porque a validação não faz inferência) e sem "lexinfo:partOfSpeech" (radicais não têm classe gramatical, e o SHACL dispensa essa propriedade nas entradas "lexinfo:RootMorph"), e a palavra estrangeira de origem do radical fica como étimo da acepção do radical (processo "dicbio:borrowed").

- No caso das palavras emprestadas ou herdadas, usa-se "dicbio:semanticEtymon" para relacionar a hipótese ao étimo.

- Há duas formas de étimo: o étimo formal e o étimo semântico. O étimo semântico é colocado como uma acepção da entrada do étimo. Como toda acepção, recebe o nome "dbres:entry_XXXX_senseX", onde XXXX é a forma da palavra na língua do étimo (por exemplo, em latim, como "entry_adiposus_sense1"), e é indicado como "a ontolex:LexicalSense". É relacionado à hipótese etimológica por meio da propriedade "dicbio:semanticEtymon". Deve conter também a propriedade "skos:definition" (a definição do étimo).

- Já o étimo formal recebe o nome "dbres:form_XXXX", onde XXXX é a forma. É relacionado à hipótese etimológica por meio da propriedade "dicbio:formalEtymon". Nos casos em que não houver étimo formal explícito, subentende-se que o étimo formal é a forma canônica da entrada do étimo semântico.

- Como o étimo é sempre ou uma forma ou uma acepção, é preciso também criar uma entrada lexical para o étimo, que será associada ao étimo semântico pela propriedade "ontolex:sense" e ao étimo formal pelas propriedades "ontolex:canonicalForm" ou "ontolex:otherForm" (respectivamente, se for a forma canônica ou outra forma).

- A entrada do étimo terá o mesmo nome que outras entradas, ou seja: "entry_XXXX". Se por acaso isso resultar numa forma idêntica a outra entrada, acrescenta-se, para diferenciar, ao final, a língua do étimo. Por exemplo, "auricula" em latim seria idêntico à entrada "aurícula" em português, então a entrada em latim fica "entry_auricula_lat".

- A entrada do étimo (da classe "ontolex:LexicalEntry") deve conter o elemento "dcterms:language", apresentando a língua do étimo, com o prefixo "glotto:" e o código da língua no projeto Glottolog. O código da língua latina é "glotto:lati1261". O código da língua grega é "glotto:gree1276".

- A entrada do étimo deve ainda conter a propriedade "lexinfo:partOfSpeech" (com a classe gramatical) e uma "ontolex:canonicalForm", podendo conter uma ou mais "ontolex:otherForm". Assim, também será necessário criar triplas para as respectivas formas do étimo e suas representações escritas.

- No caso dos étimos em latim, a propriedade "dicbio:externalEntry" pode ser usada para relacionar a entrada do étimo ao seu URI no projeto LiLa. O URI começa com "http://lila-erc.eu/" (sem "s"), que é a forma usada no grafo do LiLa, mesmo que o navegador mostre o endereço com "https".

- Um étimo pode ter outro étimo, formando cadeias etimológicas. Nesse caso, a explicação etimológica pode ficar com o nome "dbres:etym_XXXXX", sem a necessidade de "_sense1".

--------------------------------------------------
## Atestações:
- A informação sobre a atestação será ligada a uma acepção, e não a uma entrada. É um recurso de nome "dbres:attestation_TERMO_ACEPÇÃO_FONTE" (por exemplo, dbres:attestation_arvore_sense1_houaiss) e é atribuída à classe "a dicbio:Attestation".

- O sentido lexical é vinculado à atestação pela propriedade "dicbio:hasAttestation".

- A propriedade "dicbio:attestationDate" indica o ano da atestação e a propriedade "dcterms:source" indica a fonte da datação. Só é necessário inserir a data e a fonte da atestação nos casos em que a atestação deriva de uma fonte externa ao córpus do projeto (primária ou secundária).

- A atestação pode ser:
- a) Uma ocorrência da acepção do termo no córpus do projeto (nesse caso, é gerada automaticamente por `scripts/gerar_indice_ttl.py`: uma atestação por acepção e por obra, ligada por `dicbio:attestedByOccurrence` à ocorrência de contexto mais explicativo, com `dcterms:source` na obra e `dicbio:attestationDate` tirada do `dcterms:issued` da obra em `sources.ttl`);
- b) Uma ocorrência da acepção do termo ou do seu étimo em alguma fonte primária, em geral localizada pelo Google Livros (caso em que a fonte deve ser inserida na lista de fontes);
- c) Um registro da acepção do termo ou do seu étimo em alguma fonte secundária, em geral algum dicionário de latim ou grego.

- Quando a atestação for uma fonte secundária (em geral dicionários de latim e grego), a data da atestação (ou seja, `dicbio:attestationDate`) deve ser a data informada numa abonação dessa fonte. Por meio de `skos:note`, pode-se incluir um comentário discursivo sobre a abonação.

- A propriedade "dicbio:realizesForm" relaciona uma ocorrência à forma que ela realiza. É inserida automaticamente.

- A atestação pode ser da acepção do verbete principal, ou da acepção do étimo.

- Será feito um algoritmo que extrai automaticamente do córpus as informações sobre as atestações das fontes primárias.

---------------------------------------------------
## Conceitos:

- Uma acepção pode ser vinculada ao URI de um conceito por meio de "ontolex:reference".

- Pode-se ligar diretamente ao URI do conceito (extraído preferencialmente da ontologia Uberon ou outra ontologia de anatomia), mas, para fins de estudo histórico posterior, é adequado criar um recurso para o conceito.

- O recurso para o conceito terá a forma "dbres:concept_XXXX"; é definido como um "skos:Concept" e precisa conter, pelo menos, "skos:definition" e "skos:exactMatch" (este último ligado ao URI do conceito).

- Os casos de substituição de termo (como "aurícula" para "átrio") e de mais de uma denominação para o mesmo conceito (como "uropígio" e "sobrecu") serão modelados usando a atribuição dos sentidos ao mesmo conceito.

---------------------------------------------------
## Relações de sentido:

- Quando uma fonte apresenta uma relação entre duas acepções (por exemplo, Brotero afirma que "caule" é uma espécie de "tronco"; Vandelli escreve "Tronco, ou caule"), essa relação pode ser registrada como "a vartrans:SenseRelation". A relação é sempre a que uma fonte apresenta, e não uma afirmação atemporal do projeto; por isso, "dcterms:source" é obrigatório.
- A relação tem "vartrans:source" (a acepção de origem), "vartrans:target" (a acepção de destino) e "vartrans:category" (o tipo de relação, com os valores do LexInfo: "lexinfo:synonym", "lexinfo:approximateSynonym", "lexinfo:hypernym", "lexinfo:hyponym" ou "lexinfo:antonym"). A categoria se lê da origem para o destino: em "vartrans:source dbres:entry_tronco_sense1 ; vartrans:target dbres:entry_caule_sense1 ; vartrans:category lexinfo:hypernym", lê-se "tronco é hiperônimo de caule".
- Recomenda-se uma "skos:note" explicando como a fonte apresenta a relação (com a citação, se for curta).
- O nome segue o padrão "dbres:senserel_<origem>_<destino>_<fonte>" (ex.: "dbres:senserel_tronco_caule_brotero"). A relação fica no arquivo do verbete da acepção de origem; o verbete da outra acepção pode citá-la num comentário.
- A relação de sentido não substitui a ligação ao conceito ("ontolex:reference"): o conceito compartilhado diz que duas acepções designam a mesma coisa; a relação de sentido registra o que uma fonte histórica afirma sobre o uso dos termos, inclusive quando a fonte é ambígua ou contraditória.

---------------------------------------------------
## Autores e fontes:
- Os autores das obras usadas nas fontes são referidos apenas pelo URI da Wikidata, por meio da propriedade dcterms:creator.

- As fontes são indicadas com "dbsrc:source_nome_da_fonte". Se for livro, é atribuído à classe "a bibo:Book" e contém "dcterms:title", "dcterms:creator" (ou `bibo:editor`), "dcterms:issued" e, opcionalmente, "owl:sameAs" (com o URI do Wikidata) e "foaf:page" com o link. Se for dicionário, será ao mesmo tempo "bibo:Book" e "bibo:ReferenceSource".

- Se uma obra contiver mais de um volume, deve ser feita uma entrada para a obra toda e outra para cada volume. A entrada da obra toda é da classe "bibo:Book" e contém o título ("dcterms:title"), o autor ("dcterms:creator") e a data ("dcterms:issued"). As entradas de cada volume também são da classe "bibo:Book", mas devem conter a propriedade "dcterms:isPartOf" para associá-las à entrada da obra toda, bem como a propriedade "bibo:volume" para informar o número do volume. Não precisam conter autor e data (a menos que sejam diferentes do autor ou data da obra toda).

- Fontes que são periódicos são atribuídas à classe "bibo:Periodical". Cada volume ou fascículo do periódico é atribuído à classe "bibo:Issue" e deve conter a propriedade "dcterms:isPartOf" relacionando-o ao periódico todo, bem como a propriedade `bibo:volume` para associar ao volume específico. A data é indicada com "dcterms:issued" apenas referente ao volume ou fascículo, não ao periódico como um todo.

- Os livros do córpus são indicados como se fossem fontes, exceto que se usa "dbsrc:work_nome_da_fonte" em vez de "source".

- Os colaboradores são da classe "foaf:Person" e são indicados com "dbauth:nome_da_pessoa" e contêm "foaf:name" com  nome por escrito, "dcterms:identifier" com o Orcid e "rdfs:seeAlso" com o link do currículo Lattes.


-------------------------------------------------
## Regras de identificação de URIs:

- entry_XXXX → entrada lexical (ontolex:LexicalEntry)

- form_XXXX → forma (ontolex:Form)

- etym_XXXX_sense1 → hipótese etimológica (lemonety:Etymology)

- entry_XXXX_sense1 → acepção (ontolex:LexicalSense)

- attestation_XXXX → atestação (dicbio:Attestation)

- XXXX_derivation → regra de derivação (morph:WordFormationRelation)

- senserel_XXXX_YYYY_FONTE → relação de sentido (vartrans:SenseRelation)

----------------------------------------------------
## Recomendações gerais:

- Todas as afirmações históricas devem vir acompanhadas da fonte "dcterms:source".

- Se alguma informação das previstas no protocolo não for conhecida, deixar em branco e avisar isso nos "issues" do GitHub.
-----------------------------------------------------

## Questões em aberto:
- Falta um protocolo para associar os sentidos aos URIs dos conceitos (quando eles representam conceitos)
- Da mesma forma, precisamos associar nomes científicos de animais e plantas aos respectivos URIs
- Podemos pensar também em associar cada verbete a outras descrições em artigos científicos
- Falta escrever um script que identifica os elementos <term> do córpus e insere automaticamente as informações sobre as atestações
- As atestações ligadas ao córpus precisam ser relacionadas por meio do atributo @xml:id ou @ref no XML. Assim, cada verbete terá as suas atestações relacionadas. Além disso, cada forma encontrada no córpus tem uma acepção. Precisamos descobrir um jeito de relacionar forma, acepção e atestação.
