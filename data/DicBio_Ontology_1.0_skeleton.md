# Ontologia Dicbio 1.0 / DicBio Ontology 1.0

**Ontologia do Dicionário Histórico de Termos da Biologia**

> **Status:** Rascunho — versão 1.0 em preparação  
> **Versão:** 1.0  
> **URI da ontologia:** https://dicbio.fflch.usp.br/ontology/  
> **URI da versão:** https://dicbio.fflch.usp.br/ontology/1.0/  
> **Idioma da documentação:** português / inglês

---

## 1. Introdução

### 1.1. Apresentação

O **Dicionário Histórico de Termos da Biologia** (DicBio) é um dicionário eletrônico dedicado à descrição histórico-etimológica dos termos da Biologia em língua portuguesa. O projeto reúne dados lexicais, linguísticos, etimológicos, histórico-documentais e semântico-conceituais provenientes de diferentes fontes, incluindo dicionários históricos e obras que integram seu corpus documental.

O projeto é desenvolvido por estudantes e pesquisadores da Universidade Federal da Grande Dourados (UFGD) e da Universidade Federal de Mato Grosso do Sul (UFMS).

Esta ontologia tem por finalidade fornecer um modelo semântico formal para a representação dos dados do dicionário em RDF, favorecendo sua publicação como Linked Open Data e sua interoperabilidade com outros conjuntos de dados e vocabulários da Web Semântica.

### 1.2. Motivação

De acordo com os princípios do Linked Open Data, os dados devem ser disponibilizados na Web de modo a explicitar suas relações com outros dados. A própria natureza relacional dos dados lexicais convida à sua representação como dados interligados (*Linked Data*), possibilitando a recuperação automatizada da rede de relações que se estabelece entre uma entrada lexical e suas formas, acepções, relações etimológicas, fontes, atestações e conceitos. Essa estrutura pode ser explorada tanto por pesquisadores quanto por aplicações computacionais, inclusive sistemas baseados em inteligência artificial. Para isso, faz-se necessário um modelo semântico que sistematize as diversas relações possíveis entre esses diferentes tipos de recursos. A Ontologia DicBio foi desenvolvida com essa finalidade.

### 1.3. Organização desta documentação

Esta documentação apresenta a estrutura e os princípios fundamentais da Ontologia DicBio 1.0. Seu objetivo é descrever as classes, propriedades, vocabulários controlados, relações com ontologias externas e principais decisões de modelagem que constituem a ontologia.

A documentação da ontologia deve ser distinguida do **DicBio — Guia de Modelagem dos Dados**, que apresenta instruções mais detalhadas para a criação e manutenção das instâncias dos dados. Enquanto esta documentação descreve o modelo semântico propriamente dito, o Guia de Modelagem orienta sua aplicação na construção dos dados do dicionário. A validação automática desses dados será realizada por meio de formas SHACL, descritas em documentação própria.

---

## 2. Objetivo e escopo

### 2.1. Objetivo

Esta ontologia visa representar as informações lexicográficas, linguístico-semânticas, histórico-documentais e etimológicas relacionadas aos termos descritos no Dicionário Histórico de Termos da Biologia, bem como as relações desses termos com suas fontes documentais e com as ocorrências identificadas no corpus do projeto.

### 2.2. Escopo

A Ontologia DicBio contempla a representação de:

- entradas lexicais e suas formas;
- acepções e definições;
- informações gramaticais e linguísticas associadas às entradas e formas;
- hipóteses etimológicas e seus argumentos;
- étimos entendidos como acepções lexicalmente identificáveis;
- processos etimológicos e tipos de formação de palavras;
- atestações históricas das formas e acepções;
- conceitos associados às acepções;
- fontes bibliográficas e documentais;
- autores e colaboradores relacionados aos recursos do dicionário;
- relações de proveniência e outras relações relevantes para a documentação dos dados;
- relações entre os recursos lexicais e as ocorrências identificadas no corpus documental do DicBio.

A ontologia reutiliza, sempre que possível, classes e propriedades de ontologias e vocabulários consolidados, especialmente OntoLex-Lemon, LemonEty, SKOS, Dublin Core Terms, PROV-O, ITS-RDF e NIF.

### 2.3. O que a ontologia não pretende

A Ontologia DicBio não pretende representar exaustivamente:

- o conhecimento biológico propriamente dito;
- uma taxonomia completa dos organismos;
- uma ontologia geral da língua portuguesa;
- uma teoria linguística ou etimológica completa;
- as regras editoriais e operacionais utilizadas pelos pesquisadores para produzir os verbetes;
- a estrutura interna das obras do corpus para além das informações necessárias à representação das fontes, atestações e relações documentais relevantes para o dicionário.

Essas informações podem ser representadas por outros modelos ou vocabulários e relacionadas aos dados do DicBio quando pertinente.

### 2.4. Público-alvo

O público-alvo imediato desta ontologia são os pesquisadores e estudantes que atuam na elaboração do Dicionário Histórico de Termos da Biologia.
Além disso, espera-se que esta ontologia seja útil particularmente para pesquisadores das áreas de Terminologia e Linguística, em especial a Linguística Histórica. Por fim, os dados descritos por esta ontologia poderão ser úteis a desenvolvedores e pesquisadores de Humanidades Digitais que pretendem consultar os dados do dicionário via SPARQL.

---

## 3. Status e versão

### 3.1. Status

A versão 1.0 da Ontologia DicBio constitui a primeira versão estável da ontologia. Foi submetida a testes de consistência lógica com o reasoner HermiT, executado por meio do Owlready2 e do ROBOT (ver §15.4). A versão foi revisada quanto à definição das classes, propriedades, vocabulários controlados, domínios, contradomínios (*ranges*), reutilização de ontologias externas e documentação.

### 3.2. Identificação da versão

| Elemento | Valor |
|---|---|
| Versão | 1.0 |
| URI da ontologia | `https://dicbio.fflch.usp.br/ontology/` |
| URI da versão | `https://dicbio.fflch.usp.br/ontology/1.0/` |
| Data de emissão | 2026-08-11 |
| Data da última modificação | 2026-11-07 |

### 3.3. Política de versionamento

A Ontologia DicBio adota versionamento semântico em três níveis. Alterações que preservem a compatibilidade semântica e acrescentem classes, propriedades ou conceitos sem modificar o significado dos elementos existentes poderão resultar em versões secundárias (1.1, 1.2 etc.). Alterações que corrijam erros sem modificar a estrutura conceitual poderão resultar em versões de correção. Alterações incompatíveis com a versão anterior, especialmente aquelas que modifiquem o significado ou removam classes ou propriedades existentes, resultarão em uma nova versão principal (2.0, 3.0 etc.).

Cada versão estável da ontologia possui uma URI própria, de modo a preservar sua identificação e permitir a referência a versões históricas.

---

## 4. Namespace e URIs

### 4.1. Namespace principal

```text
https://dicbio.fflch.usp.br/ontology/
```

Prefixo:

```turtle
@prefix dicbio: <https://dicbio.fflch.usp.br/ontology/> .
```

### 4.2. URI da versão 1.0

```text
https://dicbio.fflch.usp.br/ontology/1.0/
```

### 4.3. Política de URIs

Os URIs das classes e propriedades da Ontologia DicBio são construídos a partir do namespace da ontologia:

`https://dicbio.fflch.usp.br/ontology/`

Os identificadores dos recursos são estáveis e não dependem da versão específica da ontologia. Assim, por exemplo, a classe `dicbio:Attestation` tem por URI:

`https://dicbio.fflch.usp.br/ontology/Attestation`

A versão específica da ontologia é identificada separadamente por meio de sua `owl:versionIRI`.

Os URIs das instâncias dos dados pertencem a namespaces distintos, como `dbres:`, `dbsrc:` e `dbauth:`. Essa separação permite distinguir claramente os termos do modelo ontológico dos recursos concretos descritos pelo dicionário.


### 4.4. Namespaces utilizados nos dados

O *namespace* `dicbio:` é empregado para as classes e propriedades gerais que foram criadas para descrever as informações do dicionário.
O *namespace* `dbres:` é empregado para as instâncias das entradas, formas, acepções, descrições etimológicas etc.
O *namespace* `dbsrc:` é empregado para as instâncias das fontes dos dados, sejam primárias (as próprias obras que integram o *corpus* e outras), sejam secundárias (em geral, os demais dicionários consultados).
O *namespace* `dbauth:` é empregado para os recursos que representam os colaboradores do dicionário (estudantes e pesquisadores que atuam ou atuaram no projeto).

| Prefixo | Namespace | Função |
|---|---|---|
| `dicbio:` | `https://dicbio.fflch.usp.br/ontology/` | Ontologia DicBio |
| `dbres:` | `https://dicbio.fflch.usp.br/recurso/` | Recursos do DicBio |
| `dbsrc:` | `https://dicbio.fflch.usp.br/fontes/` | Fontes e obras |
| `dbauth:` | `https://dicbio.fflch.usp.br/autores/` | Autores |

---

## 5. Licença

A Ontologia DicBio é disponibilizada sob a licença **Creative Commons Attribution 4.0 International (CC BY 4.0)**.

A licença da ontologia não implica necessariamente a mesma licença para os dados, código-fonte, imagens, reproduções de obras ou demais recursos associados ao projeto. As condições de uso desses materiais são indicadas em sua documentação específica.

---

## 6. Autores(as)

### 6.1. Autor(es/as) e colaboradores(as)

Bruno Oliveira Maroneze - concepção, desenvolvimento e manutenção da Ontologia DicBio.

### 6.2. Atribuição

Ao reutilizar ou citar a Ontologia DicBio, recomenda-se atribuir a autoria a **Bruno Oliveira Maroneze** e indicar o projeto **Dicionário Histórico de Termos da Biologia** (DicBio), juntamente com a versão da ontologia utilizada.

Recomenda-se a seguinte referência:

MARONEZE, Bruno Oliveira. DicBio Ontology 1.0. Dicionário Histórico de Termos da Biologia. 2026. Disponível em: https://dicbio.fflch.usp.br/ontology/1.0/. Acesso em: [data].

Para citações em trabalhos acadêmicos, recomenda-se também citar a publicação ou documentação científica do projeto, quando disponível.

---

## 7. Ontologias e vocabulários reutilizados

A Ontologia DicBio reutiliza vocabulários e ontologias existentes sempre que apropriado, evitando a criação de conceitos já disponíveis em modelos consolidados.

### 7.1. Ontologias e vocabulários importados

| Prefixo | Ontologia / vocabulário | Namespace | Função na Ontologia DicBio |
|---|---|---|---|
| `ontolex:` | OntoLex-Lemon | `http://www.w3.org/ns/lemon/ontolex#` | Representação lexical |
| `lemonety:` | LemonEty | `http://lari-datasets.ilc.cnr.it/lemonEty#` | Representação etimológica |
| `morph:` | OntoLex-Morph | `http://www.w3.org/ns/lemon/morph#` | Relações de formação de palavras |
| `skos:` | SKOS | `http://www.w3.org/2004/02/skos/core#` | Vocabulários e conceitos |
| `prov:` | PROV-O | `http://www.w3.org/ns/prov#` | Proveniência |
| `nif:` | NIF | `http://persistence.uni-leipzig.org/nlp2rdf/ontologies/nif-core#` | Integração com o *corpus* |
| `itsrdf:` | ITS | `http://www.w3.org/2005/11/its/rdf#` | Anotação de sentido das ocorrências |

Além dessas, a ontologia emprega propriedades do vocabulário Dublin Core Terms (`dcterms:`) para metadados — título, descrição, autoria, licença, datas, fonte e língua —, mas não o importa. O arquivo RDF do Dublin Core Terms declara suas propriedades como `rdf:Property`, com contradomínios que, em OWL, as caracterizam como propriedades de dados ou de objeto. Como a ontologia e os dados as utilizam como anotações, a importação produz conflitos de tipo de propriedade que situam a ontologia fora do perfil OWL 2 DL (ver §15.4). Seguindo a prática adotada por vocabulários como OntoLex-Lemon, SKOS e PROV-O, as propriedades `dcterms:` efetivamente utilizadas são declaradas na própria ontologia como `owl:AnnotationProperty` (ver §11.6). Na condição de anotações, elas não participam do raciocínio; a validação de seus valores é feita pelas formas SHACL.


### 7.2. Vocabulários utilizados na representação dos dados

Além das ontologias reutilizadas diretamente na definição da Ontologia DicBio, os dados do DicBio utilizam outros vocabulários externos para representar informações específicas. Esses vocabulários não constituem dependências da ontologia e, por isso, não são necessariamente incluídos em `owl:imports`.

| Prefixo | Ontologia / vocabulário | Namespace | Função nos dados do DicBio |
|---|---|---|---|
| `foaf:` | FOAF | `http://xmlns.com/foaf/0.1/` | Nomes e endereços web |
| `dcterms:` | Dublin Core Terms | `http://purl.org/dc/terms/` | Metadados avulsos das instâncias; as propriedades são declaradas como anotações (conforme informado em §7.1) |
| `lexinfo:` | LexInfo | `http://www.lexinfo.net/ontology/3.0/lexinfo#` | Propriedades gramaticais |
| `bibo:` | The Bibliographic Ontology | `http://purl.org/ontology/bibo/` | Informações bibliográficas |
| `vartrans:` | Variation and Translation | `http://www.w3.org/ns/lemon/vartrans#` | Origem, alvo e categoria das relações de formação de palavras e das relações de sentido entre acepções (`vartrans:SenseRelation`, §8.11); também entra indiretamente, importado por OntoLex-Morph e LemonEty |
| `glotto:` | Glottolog | `https://glottolog.org/resource/languoid/id/` | Idiomas das fontes ou dos termos |
| `skos:` | SKOS | `http://www.w3.org/2004/02/skos/core#` | Anotação avulsa e mapeamento de conceitos (`skos:exactMatch`, só em conceitos; ver §8.10) |
| `owl:` | Web Ontology Language | `http://www.w3.org/2002/07/owl#` | owl:sameAs para remissões |
| `rdfs:` | RDF Schema | `http://www.w3.org/2000/01/rdf-schema#` | rdfs:seeAlso para remissões |

---

## 8. Princípios de modelagem

### 8.1. Reutilização de ontologias existentes

A Ontologia DicBio procura reutilizar ontologias e vocabulários existentes sempre que estes oferecem classes ou propriedades adequadas às entidades e relações que precisam ser representadas. Essa estratégia favorece a interoperabilidade e reduz a necessidade de criação de termos específicos do projeto.

Entre os principais vocabulários reutilizados encontram-se OntoLex-Lemon, LemonEty, SKOS, Dublin Core Terms, PROV-O e NIF.

A reutilização não implica que todos os vocabulários empregados na representação dos dados sejam dependências formais da ontologia. A distinção entre ontologias importadas e vocabulários utilizados apenas nas instâncias é apresentada na seção 7.

### 8.2. Separação entre ontologia e dados

A Ontologia DicBio distingue o modelo conceitual utilizado para descrever os dados dos próprios recursos que constituem o dicionário. As classes e propriedades definidas ou reutilizadas pela ontologia pertencem ao namespace `dicbio:`, enquanto as instâncias concretas são identificadas por namespaces específicos, como `dbres:`, `dbsrc:` e `dbauth:`.

Essa separação permite que o modelo ontológico seja mantido e versionado independentemente dos dados, ao mesmo tempo em que possibilita que diferentes conjuntos de dados sejam descritos segundo o mesmo modelo.


### 8.3. Separação entre entrada lexical e acepção

Uma entrada lexical (`ontolex:LexicalEntry`) representa a unidade lexical que constitui o verbete e pode estar associada a uma ou mais formas (`ontolex:Form`) e a uma ou mais acepções (`ontolex:LexicalSense`). Cada acepção é representada como um recurso próprio e se relaciona à entrada lexical à qual pertence por meio da propriedade `ontolex:sense`.

Essa distinção permite representar adequadamente a polissemia: uma mesma entrada lexical pode apresentar diversas acepções, enquanto cada acepção pode receber informações semânticas, etimológicas e documentais próprias.

### 8.4. Representação das hipóteses etimológicas

Em relação ao modelo adotado por *LemonEty*, a Ontologia DicBio faz uma escolha de modelagem distinta. Optou-se aqui por separar o étimo em sua descrição formal (quanto ao significante) e semântica (quanto ao significado). Assim, a descrição semântica do étimo (o étimo semântico) é tratada como um recurso da classe `ontolex:LexicalSense` (e, portanto, distinta de `lemonety:Etymon`). Duas são as principais vantagens desta modelagem:
1. Isso permite descrever adequadamente os casos em que apenas uma das acepções de uma palavra foi transmitida a outra. Por exemplo, o português brasileiro *mouse* tem como étimo não a entrada inglesa *mouse* (com todas as suas acepções), mas apenas a acepção de "dispositivo informático";
2. Também é possível associar etimologicamente duas acepções da mesma entrada, indicando que a mudança semântica também tem natureza etimológica.

A classe `lemonety:Etymology` (reaproveitada da ontologia *LemonEty*) é entendida como a descrição de uma hipótese etimológica e, portanto, deve relacionar sempre uma acepção ao seu étimo semântico, que, por sua vez, também é uma acepção.

Tem-se, por exemplo, o verbete para "aurícula", que é uma entrada lexical (`ontolex:LexicalEntry`) à qual correspondem três sentidos ou acepções (`ontolex:LexicalSense`):

`dbres:entry_auricula a ontolex:LexicalEntry ;
    ontolex:sense dbres:entry_auricula_sense1,
        dbres:entry_auricula_sense2,
        dbres:entry_auricula_sense3 .`

Cada uma dessas acepções é associada a uma definição (`skos:definition`) e a uma descrição etimológica (por meio de `lemonety:etymology`). A primeira acepção é assim definida e associada à sua descrição etimológica:

`dbres:entry_auricula_sense1 a ontolex:LexicalSense ;
   skos:definition "Cavidade superior dos ventrículos do coração."@pt ;
   lemonety:etymology dbres:etym_auricula_sense1 .`

A descrição etimológica (da classe `lemonety:Etymology`), por sua vez, indica (por meio da propriedade `dicbio:semanticEtymon`) qual é o étimo semântico (que é necessariamente outra acepção, não outra entrada):

`dbres:etym_auricula_sense1 a lemonety:Etymology ;
    dicbio:semanticEtymon dbres:entry_auricula_sense1 .`
    
Já o étimo semântico (da classe `ontolex:LexicalSense`) apresenta uma definição (`skos:definition`):

`dbres:entry_auricula_sense1 a ontolex:LexicalSense ;
   skos:definition "Cavidade superior dos ventrículos do coração."@pt .`

Por fim, o étimo semântico (que, lembre-se, é uma acepção) é associado à sua entrada correspondente, que também contém uma forma (`ontolex:canonicalForm`):

`dbres:entry_auricula_lat a ontolex:LexicalEntry ;
    dcterms:language glotto:lati1261 ;
    ontolex:canonicalForm dbres:form_auricula_lat ;
    ontolex:sense dbres:entry_auricula_sense1 .`

Nos casos em que é necessário descrever a forma (o significante) do étimo separadamente do seu significado, emprega-se a propriedade `dicbio:formalEtymon` para relacionar a hipótese etimológica a essa forma. Por exemplo, no caso de "árvore", é relevante indicar que o étimo formal é a forma do acusativo, não a do nominativo:

`dbres:etym_arvore_sense1
    dicbio:semanticEtymon dbres:entry_arbor_sense1 ;
    dicbio:formalEtymon dbres:form_arborem .
    
dbres:form_arborem a ontolex:Form ;
    lexinfo:number lexinfo:singular ;
    lexinfo:case lexinfo:accusative ;
    ontolex:writtenRep "arborem"@la .`

Nos casos em que não é explicitado o étimo formal, subentende-se ser idêntico à forma canônica da entrada do étimo.

### 8.5. Representação das atestações

Uma **atestação** representa uma ocorrência documentada de uma forma lexical ou de uma acepção em uma fonte histórica. A atestação permite registrar informações sobre a ocorrência e relacioná-la à fonte que fornece a evidência documental.

As atestações são representadas pela classe `dicbio:Attestation` e podem ser associadas às acepções ou formas lexicais correspondentes. A fonte da atestação é indicada por meio de `dcterms:source`, permitindo distinguir a evidência documental de outras fontes utilizadas na elaboração do verbete. Por exemplo, a forma latina *auricula* (étimo da forma portuguesa "aurícula") é atestada numa obra de 1681 (a data é informada pela propriedade `dicbio:attestationDate`):

dbres:entry_auricula_lat_sense1 a ontolex:LexicalSense ;
    dcterms:language glotto:lati1261 ;
    dicbio:hasAttestation dbres:attestation_auricula_lat_sense1_blasius ;
    skos:definition "Cavidade superior dos ventrículos do coração."@pt .

`dbres:attestation_auricula_lat_sense1_blasius a dicbio:Attestation ;
    dicbio:attestationDate "1681"^^xsd:gYear ;
    dcterms:source dbsrc:source_blasius .`

Quando a atestação corresponde a uma ocorrência identificável no corpus digital do DicBio, ela pode também ser relacionada ao recurso correspondente no corpus. Por exemplo, a primeira acepção de "aurícula" tem uma atestação na obra de Vandelli, indicada pela propriedade `dicbio:hasAttestation`:

`dbres:entry_auricula_sense1 a ontolex:LexicalSense ;
    skos:definition "Cavidade superior dos ventrículos do coração."@pt ;
    lemonety:etymology dbres:etym_auricula_sense1 ;
    ontolex:reference dbres:concept_atrio ;
    dicbio:hasAttestation dbres:attestation_auricula_sense1_vandelli .`

A atestação em Vandelli é relacionada a uma ocorrência específica do corpus, por meio da propriedade `dicbio:attestedByOccurrence`:

`dbres:attestation_auricula_sense1_vandelli a dicbio:Attestation ;
    dicbio:attestationDate "1788"^^xsd:gYear ;
    dcterms:source dbsrc:work_diciovandelli ;
    dicbio:attestedByOccurrence dbres:t_vandelli_0012 .`

Por fim, a própria ocorrência do corpus é associada tanto à forma quanto à acepção, indicadas, respectivamente, pelas propriedades `dicbio:realizesForm` e `dicbio:realizesSense`:

`dbres:t_vandelli_0012 a nif:Word ;
    nif:anchorOf "auriculas"@pt ;
    nif:lemma "aurícula"@pt ;
    nif:referenceContext dbres:sn_vandelli_0015 ;
    dicbio:realizesForm dbres:form_auricula ;
    dicbio:realizesSense dbres:entry_auricula_sense1 .`

### 8.6. Vocabulários controlados

A Ontologia DicBio utiliza SKOS para representar conjuntos de valores controlados empregados na descrição dos dados. Esses conjuntos são organizados como `skos:ConceptScheme`, enquanto seus valores são representados como `skos:Concept`.

Na versão 1.0, são definidos vocabulários controlados para certeza etimológica, processo etimológico e tipo de formação de palavras. Os conceitos desses vocabulários recebem rótulos e definições em português e inglês.

A utilização de SKOS permite que esses vocabulários sejam tratados como conjuntos de conceitos identificáveis por URIs, sem exigir que se estabeleça entre eles uma hierarquia conceitual quando tal hierarquia não corresponde às necessidades de modelagem do DicBio.

### 8.7. Evidência e fontes

A representação dos dados do DicBio procura distinguir as informações afirmadas sobre os termos das fontes e evidências que sustentam essas informações. As fontes bibliográficas e documentais são representadas como recursos próprios e podem ser relacionadas às afirmações ou recursos correspondentes por meio de propriedades de proveniência e de citação bibliográfica.

Essa separação permite registrar, por exemplo, que uma determinada hipótese etimológica foi proposta ou registrada em determinada fonte, sem confundir a fonte com a própria hipótese representada no grafo.

A modelagem detalhada das diferentes categorias de fontes e das convenções utilizadas para sua identificação é apresentada no **Guia de Modelagem dos Dados DicBio**.

### 8.8. Vinculação com conceitos

Uma acepção (`ontolex:LexicalSense`) pode ser relacionada a um conceito de domínio por meio de `ontolex:reference`. Essa relação pode apontar diretamente para o URI de um conceito definido em outra ontologia — preferencialmente UBERON, no caso de conceitos de anatomia, ou outra ontologia de domínio equivalente — ou para um recurso próprio do DicBio, da classe `skos:Concept` (`dbres:concept_XXXX`), criado quando se considera relevante preservar um ponto de ancoragem estável para fins de estudo histórico-terminológico. Esse recurso intermediário deve conter, no mínimo, `skos:definition` e `skos:exactMatch` (este último ligado ao URI do conceito externo).

Essa estratégia é particularmente útil para modelar dois fenômenos terminológicos recorrentes no domínio: a substituição de um termo por outro para designar o mesmo conceito ao longo do tempo (substituição onomasiológica - como "aurícula", substituído por "átrio") e a coexistência de mais de uma denominação para o mesmo conceito (sinonímia - como "uropígio" e "sobrecu"). Em ambos os casos, os sentidos lexicais envolvidos são associados ao mesmo `dbres:concept_XXXX`, e não entre si diretamente — é o conceito compartilhado que expressa a equivalência referencial, preservando a autonomia de cada acepção enquanto unidade lexicográfica. Ver exemplo em §13.8. Quando o que se quer registrar não é a equivalência referencial, mas o modo como uma fonte histórica relaciona os termos, usa-se uma relação de sentido (§8.11).

### 8.9. Representação de textos com formatação

Os textos apresentados como literais, especialmente definições e descrições etimológicas, que podem ser relativamente longos, podem apresentar formatação simples em MarkDown, principalmente *itálicos* para representar estrangeirismos e latinismos.


### 8.10. Vinculação com recursos lexicais externos

Uma entrada lexical (`ontolex:LexicalEntry`) pode ser relacionada à entrada, página ou lema correspondente em outro recurso lexical — por exemplo, o DBnary (Wikcionário em RDF) ou a LiLa Knowledge Base, para o latim — por meio da propriedade `dicbio:externalEntry` (§11.4.1). A ligação é feita sempre na entrada, nunca na acepção, na forma, na hipótese etimológica ou na atestação, e pode ser repetida quando houver mais de um recurso correspondente. Toda entrada em latim, inclusive a que representa um étimo, deve apontar para o lema correspondente no LiLa.

Essa relação não utiliza `skos:exactMatch` nem `owl:sameAs`, por três razões. Primeiro, `skos:exactMatch` tem domínio e contradomínio `skos:Concept`: aplicado a entradas lexicais, leva o reasoner a classificá-las (e também os recursos externos) como conceitos, o que foi apontado pelos testes com o HermiT. Segundo, os alvos externos não pertencem necessariamente à mesma classe: um lema do LiLa é uma `ontolex:Form`, e o URI do DBnary pode designar uma página (`dbnary:Page`) que reúne várias entradas, e não uma única `ontolex:LexicalEntry`. Terceiro, `owl:sameAs` afirmaria identidade e fundiria, no raciocínio, a entrada do DicBio — com suas acepções, hipóteses etimológicas e autoria próprias — com a entrada externa, cujo inventário de acepções é outro. Por isso, `dicbio:externalEntry` indica apenas correspondência, sem identidade. Remissões de leitura para páginas externas, como o Wikcionário, continuam a ser feitas com `rdfs:seeAlso`.

`skos:exactMatch` permanece reservado a conceitos (`skos:Concept`), como descrito em §8.8.

### 8.11. Relações de sentido atribuídas a uma fonte

Num dicionário histórico, interessa registrar não só o que os termos designam, mas o que as fontes afirmam sobre a relação entre eles — afirmações que podem divergir de uma fonte para outra, ou até ser contraditórias dentro da mesma fonte. É o caso de *tronco* e *caule* no século XVIII: Brotero (1788) apresenta *tronco* como termo geral, de que *caule* seria uma espécie, enquanto Vandelli (1788) escreve "Tronco, ou caule", tratando-os como sinônimos.

Para isso, a Ontologia DicBio reutiliza a classe `vartrans:SenseRelation` do módulo OntoLex-VarTrans, em sua forma reificada: cada relação é um recurso (`dbres:senserel_XXXX`) com `vartrans:source` (acepção de origem), `vartrans:target` (acepção de destino) e `vartrans:category` (tipo de relação, com valores do LexInfo: `lexinfo:synonym`, `lexinfo:approximateSynonym`, `lexinfo:hypernym`, `lexinfo:hyponym`, `lexinfo:antonym`). A categoria se lê da origem para o destino. A forma reificada é preferida às propriedades diretas do LexInfo (como `lexinfo:hypernym` entre duas acepções) porque permite atribuir a relação a uma fonte, por meio de `dcterms:source`, e comentá-la com `skos:note`: a relação é sempre a que uma fonte apresenta, não uma afirmação atemporal do projeto.

A relação de sentido complementa, sem substituir, a vinculação a conceitos (§8.8): o conceito compartilhado expressa a equivalência referencial entre acepções; a relação de sentido documenta como uma fonte histórica articula os termos. Nenhuma classe ou propriedade nova é introduzida: a modelagem usa apenas vocabulário já reutilizado pela ontologia. Ver exemplo em §13.12.
---

## 9. Visão geral da ontologia

### 9.1. Visão conceitual

A Ontologia DicBio organiza-se em torno de cinco camadas articuladas. A camada *lexical*, baseada em OntoLex-Lemon, representa entradas, formas e acepções. A camada *etimológica*, baseada em LemonEty com adaptações próprias, descreve hipóteses etimológicas que relacionam uma acepção a seu étimo — este último modelado como outra acepção lexical (`ontolex:LexicalSense`), e não como uma entrada inteira. A camada *morfológica*, baseada em OntoLex-Morph e OntoLex-VarTrans, descreve a estrutura morfológica interna de uma hipótese etimológica quando pertinente. A camada de *evidência documental*, que combina classes próprias (`dicbio:Attestation`) com PROV-O e NIF, relaciona uma hipótese ou acepção a ocorrências específicas identificadas no corpus digital do projeto, distinguindo a forma e o sentido realizados por uma ocorrência textual da fonte que a atesta historicamente. Por fim, a camada *conceptual*, baseada em SKOS, correlaciona os conceitos com conceitos presentes em outras ontologias da área da Saúde, como UBERON.


### 9.2. Principais classes

* `dicbio:EtymologicalProcess` — vocabulário controlado dos tipos de processo etimológico(herança, empréstimo, criação, derivação semântica).
* `dicbio:WordFormationType` — vocabulário controlado dos tipos de formação de palavras (sufixação, prefixação, composição).
* `dicbio:Attestation` — registro de uma atestação histórica, com data e fonte.

### 9.3. Principais propriedades

* Etimologia: `dicbio:semanticEtymon`, `dicbio:etymologicalProcess`, `dicbio:etymologicalArgumentation`, `dicbio:confidenceLevel`, `dicbio:formalEtymon`.
* Estrutura morfológica: `dicbio:hasWordFormationRelation`.
* Atestação e corpus: `dicbio:hasAttestation`, `dicbio:attestedByOccurrence`, `dicbio:realizesForm`, `dicbio:realizesSense`, `dicbio:attestationDate`.
* Alinhamento com recursos lexicais externos: `dicbio:externalEntry`.

### 9.4. Relação entre os principais componentes

```mermaid
flowchart TB

    subgraph L["CAMADA LEXICAL — OntoLex-Lemon"]
        LE["LexicalEntry<br/>Entrada lexical"]
        F["Form<br/>Forma"]
        S["LexicalSense<br/>Acepção"]
        
        LE -->|"canonicalForm / otherForm"| F
        LE -->|"sense"| S
    end

    subgraph E["CAMADA ETIMOLÓGICA — LemonEty + DicBio"]
        ET["Etymology<br/>Hipótese etimológica"]
        SE["LexicalSense<br/>Étimo semântico"]
        FE["Form<br/>Étimo formal"]
        
        S -->|"etymology"| ET
        ET -->|"semanticEtymon"| SE
        ET -.->|"formalEtymon (opcional)"| FE
    end

    subgraph M["CAMADA MORFOLÓGICA — OntoLex-Morph / VarTrans"]
        WFR["WordFormationRelation<br/>Relação de formação"]
        
        ET -->|"hasWordFormationRelation<br/>(quando pertinente)"| WFR
        WFR -->|"source"| LE
        WFR -->|"target"| LE
        WFR -->|"category"| WFT["WordFormationType<br/>Tipo de formação"]
    end

    subgraph D["CAMADA DE EVIDÊNCIA DOCUMENTAL — DicBio / PROV-O / NIF"]
        AT["Attestation<br/>Atestação histórica"]
        WO["nif:Word<br/>Ocorrência no corpus"]
        
        S -->|"hasAttestation"| AT
        SE -->|"hasAttestation (quando pertinente)"| AT
        AT -->|"attestedByOccurrence<br/>(quando identificável)"| WO
        WO -->|"realizesForm"| F
        WO -->|"realizesSense"| S
    end

    subgraph C["CAMADA CONCEPTUAL — SKOS"]
        CON["skos:Concept<br/>Conceito de domínio"]
        EXT["Conceito externo<br/>(ex.: UBERON)"]
        
        S -->|"reference"| CON
        CON -->|"exactMatch"| EXT
    end

    subgraph X["RECURSOS LEXICAIS EXTERNOS"]
        EL["Entrada, página ou lema<br/>(ex.: DBnary, LiLa)"]
    end

    LE -->|"externalEntry"| EL

    classDef lexical fill:#DCEBFA,stroke:#4472A8,color:#17365D
    classDef etym fill:#FCE8D5,stroke:#C47A35,color:#633B16
    classDef morph fill:#E6DDF5,stroke:#8665A5,color:#38264D
    classDef document fill:#DDEEDB,stroke:#57915B,color:#24452A
    classDef concept fill:#F8E6EA,stroke:#B65B77,color:#572A38
    classDef external fill:#EEEEEE,stroke:#808080,color:#333333

    class LE,F,S lexical
    class ET,SE,FE etym
    class WFR,WFT morph
    class AT,WO document
    class CON,EXT concept
    class EL external
```
**Figura 1 —** Visão geral das relações entre os principais componentes da Ontologia DicBio 1.0. O diagrama apresenta as cinco camadas do modelo — lexical, etimológica, morfológica, de evidência documental e conceptual — e suas principais relações, com base em OntoLex-Lemon, LemonEty, OntoLex-Morph, OntoLex-VarTrans, NIF, PROV-O e SKOS, além da ligação das entradas lexicais a recursos lexicais externos (`dicbio:externalEntry`).

---

## 10. Classes

Esta seção apresenta as classes definidas pela Ontologia DicBio.

### 10.1. `dicbio:Attestation`

**URI:** `https://dicbio.fflch.usp.br/ontology/Attestation`

**Rótulo:** Attestation / Atestação

**Definição:** Registro de datação histórica de uma acepção, baseado em uma fonte específica.

**Superclasse(s):** `prov:Entity`

**Uso:** Relaciona-se a uma acepção via `dicbio:hasAttestation` e, quando identificável no corpus, a uma ocorrência específica via `dicbio:attestedByOccurrence` (ver §8.5).

### 10.2. `dicbio:EtymologicalProcess`

**URI:** `https://dicbio.fflch.usp.br/ontology/EtymologicalProcess`

**Rótulo:** Etymological Process / Processo Etimológico

**Definição:** Conceito que representa um tipo de processo etimológico envolvido na origem de uma unidade lexical.

**Superclasse(s):** `skos:Concept`

**Uso:** Valores possíveis de `dicbio:etymologicalProcess`, atribuído a uma hipótese etimológica (`lemonety:Etymology`). Instâncias: `dicbio:inherited`, `borrowed`, `created`, `semanticDerivation`, `pendingResearch`, `outOfScope` (ver §12.2).

### 10.3. `dicbio:WordFormationType`

**URI:** `https://dicbio.fflch.usp.br/ontology/WordFormationType`

**Rótulo:** Word Formation Type / Tipo de Formação de Palavras

**Definição:** Conceito que representa um tipo de processo de formação de palavras.

**Superclasse(s):** `skos:Concept`

**Uso:** Vocabulário inicial e extensível (§12.3), usado como valor de `vartrans:category` nas instâncias de `morph:WordFormationRelation` ligadas por `dicbio:hasWordFormationRelation`.

### 10.4. Classes reutilizadas

Além das classes próprias listadas acima, a Ontologia DicBio reutiliza diretamente as seguintes classes externas, sem redefini-las:

- `ontolex:LexicalEntry` — representa a entrada lexical (o verbete propriamente dito), podendo estar associada a uma ou mais formas e a uma ou mais acepções (ver §8.3).
- `ontolex:Form` — representa uma forma flexionada, variante gráfica ou a forma canônica de uma entrada lexical.
- `ontolex:LexicalSense` — representa uma acepção da entrada lexical, que pode ser o étimo semântico de outra acepção (§8.4).
- `lemonety:Etymology` — representa uma hipótese etimológica, relacionando uma acepção ao seu étimo por meio de `dicbio:semanticEtymon` e, opcionalmente, à forma do étimo por meio de `dicbio:formalEtymon` (ver §8.4).
- `morph:WordFormationRelation` — representa uma relação morfológica de formação de palavras, associada a uma hipótese etimológica por `dicbio:hasWordFormationRelation` (§11.2.1).
- `nif:Word` — representa uma ocorrência textual identificada no corpus digital do projeto, relacionada à forma e à acepção que realiza por meio de `dicbio:realizesForm` e `dicbio:realizesSense` (§8.5).
- `skos:Concept` — além de servir de superclasse aos vocabulários controlados próprios (`dicbio:EtymologicalProcess`, `dicbio:WordFormationType`), é usada diretamente para representar conceitos de domínio associados às acepções via `ontolex:reference`, eventualmente alinhados a ontologias biomédicas externas como a UBERON (ver exemplo em §13.8).

---

## 11. Propriedades

Esta seção apresenta as propriedades definidas pela Ontologia DicBio.

Para cada propriedade, registram-se, quando aplicável: URI; rótulo em português e em inglês; definição; domínio; contradomínio; superpropriedade; observações de uso.

### 11.1. Propriedades de etimologia

### 11.1.1. `dicbio:etymologicalArgumentation`

**URI:** `https://dicbio.fflch.usp.br/ontology/etymologicalArgumentation`

**Rótulo:** etymological argumentation / argumentação etimológica

**Definição:** Fornece a argumentação discursiva que apoia ou explica a hipótese etimológica.

**Domínio:** `lemonety:Etymology`

**Contradomínio:** `rdf:langString`

**Superpropriedade:** nenhuma (propriedade própria, sem equivalente direto reutilizado)

**Uso:** O texto pode conter formatação leve em Markdown (por exemplo, *itálico* para estrangeirismos e latinismos), convertida em HTML apenas no momento da publicação — mantendo o dado independente de qualquer decisão de apresentação.

### 11.1.2. `dicbio:semanticEtymon`

**URI:** `https://dicbio.fflch.usp.br/ontology/semanticEtymon`

**Rótulo:** semantic etymon / étimo semântico

**Definição:** Relaciona uma hipótese etimológica ao étimo semântico que ela postula — isto é, à acepção (`ontolex:LexicalSense`) que constitui a origem semântica do sentido descrito.

**Domínio:** `lemonety:Etymology`

**Contradomínio:** `ontolex:LexicalSense`

**Superpropriedade:** nenhuma. A propriedade se relaciona a `lemonety:etymon` apenas por `rdfs:seeAlso`, não por `rdfs:subPropertyOf` — o contradomínio de `lemonety:etymon` é `lemonety:Etymon`, incompatível com `ontolex:LexicalSense`, o que impede uma subpropriedade formal.

**Uso:** É a propriedade central da modelagem etimológica da ontologia (ver §8.4): liga cada hipótese etimológica ao étimo, sempre representado como uma acepção, nunca como uma entrada lexical inteira — o que permite descrever transmissão semântica parcial entre entradas polissêmicas. Nos casos de empréstimos (`dicbio:borrowed`), o étimo é uma acepção de uma entrada em outra língua. Nos casos de derivação semântica (`dicbio:semanticDerivation`), o étimo é uma acepção de uma entrada na mesma língua. Nos casos de palavras herdadas (`dicbio:inherited`), não há restrição quanto à língua do étimo.

### 11.1.3. `dicbio:formalEtymon`

**URI:** `https://dicbio.fflch.usp.br/ontology/formalEtymon`

**Rótulo:** formal etymon / étimo formal

**Definição:** Relaciona uma hipótese etimológica à forma (`ontolex:Form`) da entrada do étimo que serviu de origem formal do termo descrito.

**Domínio:** `lemonety:Etymology`

**Contradomínio:** `ontolex:Form`

**Superpropriedade:** nenhuma (relaciona-se a `dicbio:semanticEtymon` por `rdfs:seeAlso`).

**Uso:** Opcional. Registra a forma flexionada que deu origem ao termo (como o acusativo *arborem*). Quando ausente, entende-se que é a forma canônica da entrada do étimo. A forma deve pertencer à entrada cuja acepção é o `dicbio:semanticEtymon` da mesma hipótese. Cada hipótese etimológica pode conter no máximo um étimo formal, e necessariamente deve conter também um étimo semântico.

### 11.1.4. `dicbio:confidenceLevel`

**URI:** `https://dicbio.fflch.usp.br/ontology/confidenceLevel`

**Rótulo:** confidence level / nível de confiança

**Definição:** Indica o grau de certeza atribuído pelos editores a uma hipótese etimológica.

**Domínio:** `lemonety:Etymology`

**Contradomínio:** `skos:Concept` (na prática, uma das instâncias de `dicbio:EtymologicalCertaintyScheme`: `dicbio:impossible`, `dicbio:improbable`, `dicbio:plausible`, `dicbio:probable`, `dicbio:certain`, ou `dicbio:notApplicable`; ver §12.1)

**Superpropriedade:** nenhuma

**Uso:** Atribuída a cada hipótese etimológica para registrar a avaliação qualitativa da equipe quanto à solidez da proposta, com base no vocabulário controlado descrito em §12.1 (ver exemplo em §13.4, em que `dicbio:probable` é atribuído à hipótese sobre o étimo científico de "adiposo"). Nos casos em que a hipótese etimológica recebe a classificação do processo como `dicbio:pendingResearch` ou `dicbio:outOfScope`, atribui-se o nível de confiança `dicbio:notApplicable` ("não se aplica").

### 11.2. Propriedades de formação de palavras

### 11.2.1. `dicbio:hasWordFormationRelation`

**URI:** `https://dicbio.fflch.usp.br/ontology/hasWordFormationRelation`

**Rótulo:** has word formation relation / tem relação de formação de palavras

**Definição:** Liga uma hipótese etimológica a uma relação morfológica de formação de palavras que descreve a formação interna da unidade lexical.

**Domínio:** `lemonety:Etymology`

**Contradomínio:** `morph:WordFormationRelation`

**Superpropriedade:** nenhuma

**Uso:** Utilizada tipicamente quando `dicbio:etymologicalProcess` tem valor `dicbio:created`, ou seja, quando a unidade lexical resulta de um processo interno à língua. A relação morfológica indicada por esta propriedade associa a entrada de origem (`vartrans:source`) à entrada resultante (`vartrans:target`) e classifica o tipo de formação por meio de `vartrans:category`, cujo valor é uma instância de `dicbio:WordFormationType` (§12.3). Ver exemplo em §13.6.

### 11.3. Propriedades de atestação

### 11.3.1. `dicbio:attestedByOccurrence`

**URI:** `https://dicbio.fflch.usp.br/ontology/attestedByOccurrence`

**Rótulo:** attested by occurrence / atestada pela ocorrência

**Definição:** Relaciona um registro de atestação à ocorrência específica do corpus (`nif:Word`) que fornece a evidência textual para essa atestação.

**Domínio:** `dicbio:Attestation`

**Contradomínio:** `nif:Word`

**Superpropriedade:** nenhuma

**Uso:** Utilizada quando a atestação corresponde a uma ocorrência identificável no corpus digital do DicBio, permitindo remeter da datação histórica ao trecho textual específico da fonte (ver exemplo em §8.5).

### 11.3.2. `dicbio:hasAttestation`

**URI:** `https://dicbio.fflch.usp.br/ontology/hasAttestation`

**Rótulo:** has attestation / tem atestação

**Definição:** Relaciona uma acepção a um registro de atestação histórica.

**Domínio:** `ontolex:LexicalSense`

**Contradomínio:** `dicbio:Attestation`

**Superpropriedade:** nenhuma

**Uso:** Como o étimo semântico é uma `ontolex:LexicalSense` (§8.4), esta propriedade também pode relacionar um étimo a sua própria atestação (ver exemplo em §13.5, em que `dbres:entry_adiposus_sense1` — um `ontolex:LexicalSense` — recebe `dicbio:hasAttestation`).

### 11.3.3. `dicbio:attestationDate`

**URI:** `https://dicbio.fflch.usp.br/ontology/attestationDate`

**Rótulo:** attestation date / data de atestação

**Definição:** Data associada à atestação histórica da unidade lexical.

**Domínio:** `dicbio:Attestation`

**Contradomínio:** `xsd:gYear`

**Superpropriedade:** nenhuma

**Uso:** Restrita ao ano (`xsd:gYear`), refletindo o grau de precisão cronológica geralmente disponível nas fontes históricas do corpus do projeto. A indicação `xsd:gYear` não integra o mapa de tipos de dados do OWL 2; o *reasoner* não valida esses valores, razão pela qual essa validação é feita pelo SHACL (ver §15.4).

### 11.3.4. `dicbio:realizesForm`

**URI:** `https://dicbio.fflch.usp.br/ontology/realizesForm`

**Rótulo:** realizes form / realiza forma

**Definição:** Relaciona uma ocorrência textual do corpus (`nif:Word`) à forma lexical que ela realiza.

**Domínio:** `nif:Word`

**Contradomínio:** `ontolex:Form`

**Superpropriedade:** nenhuma

**Uso:** Empregada em conjunto com `dicbio:realizesSense` para associar uma ocorrência textual tanto à sua forma quanto ao sentido correspondente (ver §8.5).

### 11.3.5. `dicbio:realizesSense`

**URI:** `https://dicbio.fflch.usp.br/ontology/realizesSense`

**Rótulo:** realizes sense / realiza sentido

**Definição:** Relaciona uma ocorrência textual do corpus (`nif:Word`) ao sentido lexical que ela desambigua.

**Domínio:** `nif:Word`

**Contradomínio:** `ontolex:LexicalSense`

**Superpropriedade:** `itsrdf:taIdentRef`

**Uso:** Especialização de `itsrdf:taIdentRef` para anotação de sentido lexicográfico, distinguindo-se do uso mais comum dessa propriedade para vinculação a entidades nomeadas (ver §14.5).

### 11.4. Propriedades de alinhamento com recursos externos

### 11.4.1. `dicbio:externalEntry`

**URI:** `https://dicbio.fflch.usp.br/ontology/externalEntry`

**Rótulo:** external entry / entrada externa

**Definição:** Relaciona uma entrada lexical do DicBio à entrada, página ou lema correspondente em outro recurso lexical (por exemplo, DBnary ou LiLa). Não afirma identidade entre os recursos.

**Domínio:** `ontolex:LexicalEntry`

**Contradomínio:** nenhum declarado, pois os alvos são heterogêneos: um lema do LiLa é uma `ontolex:Form`, e o URI do DBnary pode designar uma página (`dbnary:Page`) ou uma entrada (`ontolex:LexicalEntry`).

**Superpropriedade:** nenhuma. A propriedade não é subpropriedade de `skos:exactMatch` (cujo domínio e contradomínio, `skos:Concept`, levariam o reasoner a tratar entradas lexicais como conceitos) nem de `owl:sameAs` (que fundiria os indivíduos).

**Uso:** Usada apenas em `ontolex:LexicalEntry`, com um IRI como valor, e pode ser repetida quando houver mais de um recurso correspondente. Toda entrada em latim deve apontar para o lema do LiLa (ver exemplos em §13.1 e §13.5; justificativa em §8.10). Para ligar uma acepção a um conceito, usa-se `ontolex:reference` (§8.8), e `skos:exactMatch` fica restrito a conceitos.

### 11.5. Outras propriedades

Além das propriedades listadas em 11.1–11.4, a Ontologia DicBio 1.0 não define, nesta versão, propriedades próprias adicionais. Novas propriedades poderão ser introduzidas em versões futuras à medida que novas necessidades de modelagem sejam identificadas (ver §3.3 e §16.1).

### 11.6. Propriedades reutilizadas

Além das propriedades próprias descritas acima, os dados do DicBio empregam diversas propriedades de ontologias externas. As principais são:

| Propriedade | Origem | Função nos dados do DicBio |
|---|---|---|
| `ontolex:sense` | OntoLex-Lemon | Relaciona uma entrada lexical às suas acepções |
| `ontolex:canonicalForm` / `ontolex:otherForm` | OntoLex-Lemon | Relacionam uma entrada lexical à sua forma canônica e às demais formas flexionadas e gráficas |
| `ontolex:writtenRep` | OntoLex-Lemon | Representação escrita de uma forma lexical |
| `ontolex:reference` | OntoLex-Lemon | Relaciona uma acepção a um conceito de domínio (`skos:Concept`), eventualmente alinhado a ontologias biomédicas externas (ver exemplo em §13.8) |
| `lemonety:etymology` | LemonEty | Relaciona uma acepção à hipótese etimológica (`lemonety:Etymology`) que descreve sua origem |
| `vartrans:source` / `vartrans:target` | OntoLex-VarTrans | Relacionam uma relação de formação de palavras à entrada primitiva e à entrada derivada; numa relação de sentido (`vartrans:SenseRelation`), relacionam-na às acepções de origem e de destino (§8.11) |
| `vartrans:category` | OntoLex-VarTrans | Classifica uma relação de formação de palavras por meio de uma instância de `dicbio:WordFormationType`, ou uma relação de sentido por meio de um valor do LexInfo (`lexinfo:hypernym`, `lexinfo:approximateSynonym` etc.) |
| `dcterms:creator` | Dublin Core Terms | Autoria de um recurso (entrada, hipótese etimológica etc.) |
| `dcterms:created` / `dcterms:modified` | Dublin Core Terms | Datas de criação e última modificação de um recurso |
| `dcterms:source` | Dublin Core Terms | Relaciona um recurso à fonte documental ou bibliográfica correspondente |
| `dcterms:language` | Dublin Core Terms | Idioma de uma entrada lexical ou de um étimo, tipicamente com valor no vocabulário Glottolog (`glotto:`) |
| `dcterms:license` | Dublin Core Terms | Indica a licença da ontologia (CC BY 4.0) |
| `skos:definition` | SKOS | Definição textual de uma acepção ou de um conceito |
| `skos:exactMatch` | SKOS | Alinhamento entre um conceito do DicBio (`skos:Concept`) e o conceito equivalente em outra ontologia (por exemplo, UBERON); não é usado em entradas lexicais (ver §8.10) |
| `lexinfo:partOfSpeech`, `lexinfo:gender`, `lexinfo:number` | LexInfo | Categoria gramatical, gênero e número de entradas e formas |
| `nif:anchorOf`, `nif:lemma`, `nif:referenceContext` | NIF | Texto, lema e contexto de referência de uma ocorrência do corpus |
| `rdfs:seeAlso` | RDFS | Remissões a recursos externos relacionados (por exemplo, Wikcionário) |
| `owl:sameAs` | OWL | Identidade entre um recurso do DicBio e um recurso equivalente em outro conjunto de dados |

A lista acima não é exaustiva; ela reúne as propriedades reutilizadas mais relevantes para a compreensão do modelo, priorizando as que aparecem nos exemplos da Seção 13.

---

## 12. Vocabulários controlados

### 12.1. `dicbio:EtymologicalCertaintyScheme`

| Conceito | URI | Rótulo | Definição |
|---|---|---|---|
| `dicbio:impossible` | `https://dicbio.fflch.usp.br/ontology/impossible` | Impossível / Impossible | A hipótese contradiz evidências linguísticas ou históricas estabelecidas. |
| `dicbio:improbable` | `https://dicbio.fflch.usp.br/ontology/improbable` | Improvável / Improbable | A hipótese carece de evidências suficientes ou entra em contradição com o conhecimento atual. |
| `dicbio:plausible` | `https://dicbio.fflch.usp.br/ontology/plausible` | Plausível / Plausible | A hipótese é concebível mas pouco apoiada por evidências. |
| `dicbio:probable` | `https://dicbio.fflch.usp.br/ontology/probable` | Provável / Probable | A hipótese é apoiada por evidências relevantes e é consistente com o conhecimento atual. |
| `dicbio:certain` | `https://dicbio.fflch.usp.br/ontology/certain` | Certa / Certain | A hipótese é fortemente apoiada por evidências convergentes e é totalmente consistente com o conhecimento científico atual. |
| `dicbio:notApplicable` | `https://dicbio.fflch.usp.br/ontology/notApplicable` | Não se aplica / Not applicable | A hipótese não é avaliada em termos de nível de confiança. Emprega-se para os casos de pesquisa pendente e fora de escopo. |


### 12.2. `dicbio:EtymologicalProcessScheme`

| Conceito | URI | Rótulo | Definição |
|---|---|---|---|
| `dicbio:inherited` | `https://dicbio.fflch.usp.br/ontology/inherited` | Herdado / Inherited | Unidade lexical herdada de um estágio anterior da mesma língua ou da sua língua-mãe. |
| `dicbio:borrowed` | `https://dicbio.fflch.usp.br/ontology/borrowed` | Emprestado / Borrowed | Unidade lexical emprestada de outra língua. |
| `dicbio:created` | `https://dicbio.fflch.usp.br/ontology/created` | Criado / Created | Unidade lexical criada dentro da língua (derivação, composição etc.). |
| `dicbio:semanticDerivation` | `https://dicbio.fflch.usp.br/ontology/semanticDerivation` | Derivado de outro sentido / Derived from another sense | Unidade lexical derivada de outro sentido lexical na mesma língua. |
| `dicbio:pendingResearch` | `https://dicbio.fflch.usp.br/ontology/pendingResearch` | Pesquisa pendente / Pending research | A hipótese etimológica está pendente de investigação. |
| `dicbio:outOfScope` | `https://dicbio.fflch.usp.br/ontology/outOfScope` | Fora do escopo / Out of scope | A cadeia etimológica é interrompida aqui por decisão editorial. |


### 12.3. `dicbio:WordFormationTypeScheme`

| Conceito | URI | Rótulo | Definição |
|---|---|---|---|
| `dicbio:Suffixation` | `https://dicbio.fflch.usp.br/ontology/Suffixation` | Sufixação / Suffixation | Adição de sufixo para criar palavra com significado/função diferente. |
| `dicbio:Prefixation` | `https://dicbio.fflch.usp.br/ontology/Prefixation` | Prefixação / Prefixation | Adição de prefixo para criar palavra com significado/função diferente. |
| `dicbio:Compounding` | `https://dicbio.fflch.usp.br/ontology/Compounding` | Composição / Compounding | Combinação de duas ou mais palavras/elementos para criar palavra com significado/função diferente. |

### 12.4. Extensibilidade dos vocabulários

Os vocabulários controlados da Ontologia DicBio são extensíveis. Novos conceitos poderão ser acrescentados conforme as necessidades de descrição dos dados do dicionário, desde que respeitem a estrutura e os critérios de organização do vocabulário correspondente.

A inclusão de novos conceitos que não alterem o significado dos elementos existentes poderá ocorrer em versões compatíveis da ontologia (1.x). Alterações na definição ou no significado de conceitos já estabelecidos deverão ser avaliadas de acordo com a política de versionamento descrita em § 3.3 e § 17.1.

---

## 13. Exemplos

### 13.1. Exemplo mínimo de uma entrada lexical

```turtle
dbres:entry_adiposo a ontolex:LexicalEntry ;
    rdfs:seeAlso <https://pt.wiktionary.org/wiki/adiposo> ;
    dicbio:externalEntry <http://kaiko.getalp.org/dbnary/por/adiposo__Adjetivo__1> ;
    dcterms:created "2024-05-04"^^xsd:date ;
    dcterms:creator dbauth:bruno_maroneze,
        dbauth:fabiani_goncalves ;
    lexinfo:partOfSpeech lexinfo:adjective ;
    ontolex:canonicalForm dbres:form_adiposo ;
    ontolex:otherForm dbres:form_adiposa,
        dbres:form_adiposas,
        dbres:form_adiposos ;
    ontolex:sense dbres:entry_adiposo_sense1 .
```

Nesse exemplo, `dicbio:externalEntry` liga a entrada ao recurso correspondente no DBnary, e `rdfs:seeAlso` remete à página do Wikcionário (ver §8.10).

### 13.2. Exemplo de uma forma

```turtle
dbres:form_adiposo a ontolex:Form ;
    ontolex:writtenRep "adiposo"@pt ;
    lexinfo:number lexinfo:singular ;
    lexinfo:gender lexinfo:masculine .

dbres:form_adiposa a ontolex:Form ;
    ontolex:writtenRep "adiposa"@pt ;
    lexinfo:number lexinfo:singular ;
    lexinfo:gender lexinfo:feminine .
```

### 13.3. Exemplo de uma acepção

```turtle
dbres:entry_adiposo_sense1 a ontolex:LexicalSense ;
    skos:definition "Que contém gordura."@pt ;
    lemonety:etymology dbres:etym_adiposo_sense1_h1 .
```
```turtle
dbres:entry_auricula_sense1 a ontolex:LexicalSense ;
    skos:definition "Cavidade superior dos ventrículos do coração."@pt ;
    lemonety:etymology dbres:etym_auricula_sense1 ;
    ontolex:reference dbres:concept_atrio ;
    dicbio:hasAttestation dbres:attestation_auricula_sense1_vandelli .

dbres:entry_auricula_sense2 a ontolex:LexicalSense ;
    skos:definition "Orelha."@pt ;
    lemonety:etymology dbres:etym_auricula_sense2 ;
    ontolex:reference dbres:concept_orelha ;
    dicbio:hasAttestation dbres:attestation_auricula_sense2_vandelli .
```

### 13.4. Exemplo de uma hipótese etimológica

```turtle
dbres:etym_adiposo_sense1_h1 a lemonety:Etymology ;
    dcterms:creator dbauth:bruno_maroneze,
        dbauth:fabiani_goncalves ;
    dcterms:source dbsrc:dicbio_project ;
    dicbio:etymologicalProcess dicbio:borrowed ;
    dicbio:semanticEtymon dbres:entry_adiposus_sense1 ;
    dicbio:etymologicalArgumentation """A forma latina *adiposus*, ainda que não esteja registrada nos dicionários de latim da Antiguidade, pode ser encontrada em textos em latim científico, como, por exemplo, na expressão “panniculus adiposus”, presente na “Acta Physico-Medica” de 1730 (https://www.google.com.br/books/edition/Acta_physico_medica_Academiae_caesareae/bYy3qY5Fgn8C). Dessa forma, o étimo da forma portuguesa pode ser o latim científico, e não uma formação vernacular, como propõe o dicionário Houaiss."""@pt ;
    dicbio:confidenceLevel dicbio:probable .
```

### 13.5. Exemplo de um étimo

```turtle
dbres:entry_adiposus a ontolex:LexicalEntry ;
    dcterms:created "2026-08-10"^^xsd:date ;
    dcterms:creator dbauth:bruno_maroneze ;
    dcterms:language glotto:lati1261 ;
    lexinfo:partOfSpeech lexinfo:adjective ;
    ontolex:canonicalForm dbres:form_adiposus ;
    dicbio:externalEntry <http://lila-erc.eu/data/id/lemma/152495> ;
    ontolex:sense dbres:entry_adiposus_sense1 .

dbres:entry_adiposus_sense1 a ontolex:LexicalSense ;
    dicbio:hasAttestation dbres:attestation_adiposus ;
    skos:definition "Que contém gordura."@pt .
```

Aqui `dicbio:externalEntry` liga a entrada do étimo ao lema correspondente no LiLa, que é uma `ontolex:Form` (ver §8.10).

### 13.6. Exemplo de uma relação de formação de palavras

```turtle
dbres:adiposo_derivation a morph:WordFormationRelation ;
    vartrans:source dbres:entry_adipe ;
    vartrans:target dbres:entry_adiposo ;
    vartrans:category dicbio:Suffixation .
```

### 13.7. Exemplo de uma atestação

```turtle
dbres:attestation_adiposo a dicbio:Attestation ;
    dcterms:source dbsrc:work_anatomiasantucci ;
    dicbio:attestationDate "1739"^^xsd:gYear .
```

### 13.8. Exemplo envolvendo um conceito

```turtle
dbres:concept_atrio a skos:Concept ;
    skos:definition "Cavidade superior do coração."@pt ;
    skos:exactMatch <http://purl.obolibrary.org/obo/UBERON_0002081> .
```

### 13.9. Exemplo envolvendo os casos de `pendingResearch/outOfScope/notApplicable`

O verbete *ádipe* é incluído por ser o substantivo primitivo de *adiposo* (§13.11), mas sua própria etimologia (do latim *adeps, adipis*) não é aprofundada nesta versão do dicionário — trata-se de uma decisão editorial de circunscrever a pesquisa etimológica aos termos portugueses e a seu étimo (em geral latino ou grego) mais próximo, sem remontar a camadas anteriores. Por isso, a hipótese etimológica de *ádipe* é registrada com `dicbio:outOfScope`, e o nível de confiança correspondente é `dicbio:notApplicable` — sem `dcterms:source`, já que não há uma fonte bibliográfica para uma decisão do próprio projeto. (Essa dispensa de `dcterms:source` para os casos `pendingResearch`/`outOfScope` é uma regra de validação implementada no arquivo SHACL do projeto, não uma restrição formal desta ontologia.)

```turtle
dbres:entry_adipe a ontolex:LexicalEntry ;
    dcterms:created "2026-02-14"^^xsd:date ;
    dcterms:creator dbauth:bruno_maroneze ;
    lexinfo:partOfSpeech lexinfo:noun ;
    lexinfo:gender lexinfo:masculine,
        lexinfo:feminine ;
    ontolex:canonicalForm dbres:form_adipe ;
    ontolex:sense dbres:entry_adipe_sense1 .

dbres:form_adipe a ontolex:Form ;
    ontolex:writtenRep "ádipe"@pt .

dbres:entry_adipe_sense1 a ontolex:LexicalSense ;
    skos:definition "Gordura animal."@pt ;
    lemonety:etymology dbres:etym_adipe_sense1_h1 .

dbres:etym_adipe_sense1_h1 a lemonety:Etymology ;
    dicbio:etymologicalProcess dicbio:outOfScope ;
    dicbio:confidenceLevel dicbio:notApplicable .
```

Note também que `lexinfo:gender` aparece com dois valores (`masculine` e `feminine`) — *ádipe* é registrado pelo Houaiss como substantivo de dois gêneros. A ontologia não impõe cardinalidade máxima a `lexinfo:gender`; é a validação SHACL do projeto que permite explicitamente até dois valores nesse tipo de caso, emitindo um aviso (não um erro) para confirmação editorial sempre que isso ocorrer.

### 13.10. Exemplo envolvendo o uso de `formalEtymon`

No verbete "árvore", o étimo formal (ou seja, a forma da qual se origina a palavra portuguesa) não é a forma canônica da palavra latina (que seria o nominativo singular), mas sim a forma do acusativo singular. Isso é expresso pela propriedade `dicbio:formalEtymon` atribuída à hipótese etimológica.

```turtle
dbres:entry_arvore a ontolex:LexicalEntry ;
    dcterms:created "2023-09-18"^^xsd:date ;
    dcterms:creator dbauth:adriane_queiroz,
        dbauth:bruno_maroneze ;
    dcterms:language glotto:port1283 ;
    lexinfo:gender lexinfo:feminine ;
    lexinfo:partOfSpeech lexinfo:noun ;
    ontolex:canonicalForm dbres:form_arvore_accent ;
    ontolex:sense dbres:entry_arvore_sense1 .

dbres:etym_arvore_sense1 a lemonety:Etymology ;
    dicbio:semanticEtymon dbres:entry_arbor_sense1 ;
    dicbio:formalEtymon dbres:form_arborem ;
    dicbio:confidenceLevel dicbio:certain ;
    dicbio:etymologicalProcess dicbio:inherited ;
    dcterms:source dbsrc:source_houaiss ;
    dicbio:etymologicalArgumentation """O étimo é o substantivo latino *arbor, oris* (com o mesmo significado de "planta de tronco alto e grosso"), pelo acusativo *arborem*, visto ser palavra herdada. É atestada desde a Idade Média e, a julgar pela data informada pelo dicionário Houaiss (984), é uma das palavras mais antigamente atestadas na língua portuguesa."""@pt .

dbres:entry_arbor a ontolex:LexicalEntry ;
    dcterms:created "2026-08-10"^^xsd:date ;
    dcterms:creator dbauth:bruno_maroneze ;
    lexinfo:gender lexinfo:feminine ;
    lexinfo:partOfSpeech lexinfo:noun ;
    dcterms:language glotto:lati1261 ;
    dicbio:externalEntry <http://lila-erc.eu/data/id/lemma/89780> ;
    ontolex:canonicalForm dbres:form_arbor ;
    ontolex:otherForm dbres:form_arborem ;
    ontolex:sense dbres:entry_arbor_sense1 .

dbres:form_arbor a ontolex:Form ;
    lexinfo:number lexinfo:singular ;
    lexinfo:case lexinfo:nominative ;
    ontolex:writtenRep "arbor"@la .

dbres:form_arborem a ontolex:Form ;
    lexinfo:number lexinfo:singular ;
    lexinfo:case lexinfo:accusative ;
    ontolex:writtenRep "arborem"@la .

dbres:entry_arbor_sense1 a ontolex:LexicalSense ;
    skos:definition "Planta que apresenta um tronco em geral alto e grosso, com ramos."@pt .
```

### 13.11. Exemplo completo

O verbete *adiposo* reúne, num único exemplo, praticamente todos os elementos apresentados nas seções anteriores: uma entrada com múltiplas formas flexionadas; uma acepção com duas hipóteses etimológicas concorrentes (uma por derivação sufixal a partir de *ádipe*, outra por empréstimo do latim científico *adiposus*); a relação de derivação morfológica; o étimo latino, com sua própria entrada lexical, forma, atestação e remissão ao projeto LiLa; e a atestação do próprio verbete português. É também o exemplo que evidencia, na prática, a estrutura descrita em §8.4 (a entrada do étimo) e o caso de gênero oscilante de §13.9 (*ádipe*, incluído aqui por ser o substantivo primitivo):

```turtle
dbres:entry_adiposo a ontolex:LexicalEntry ;
    rdfs:seeAlso <https://pt.wiktionary.org/wiki/adiposo> ;
    dicbio:externalEntry <http://kaiko.getalp.org/dbnary/por/adiposo__Adjetivo__1> ;
    dcterms:created "2024-05-04"^^xsd:date ;
    dcterms:creator dbauth:bruno_maroneze,
        dbauth:fabiani_goncalves ;
    dcterms:language glotto:port1283 ;
    lexinfo:partOfSpeech lexinfo:adjective ;
    ontolex:canonicalForm dbres:form_adiposo ;
    ontolex:otherForm dbres:form_adiposa,
        dbres:form_adiposas,
        dbres:form_adiposos ;
    ontolex:sense dbres:entry_adiposo_sense1 .

dbres:form_adiposo a ontolex:Form ;
    ontolex:writtenRep "adiposo"@pt ;
    lexinfo:number lexinfo:singular ;
    lexinfo:gender lexinfo:masculine .

dbres:form_adiposa a ontolex:Form ;
    ontolex:writtenRep "adiposa"@pt ;
    lexinfo:number lexinfo:singular ;
    lexinfo:gender lexinfo:feminine .

dbres:form_adiposas a ontolex:Form ;
    ontolex:writtenRep "adiposas"@pt ;
    lexinfo:number lexinfo:plural ;
    lexinfo:gender lexinfo:feminine .

dbres:form_adiposos a ontolex:Form ;
    ontolex:writtenRep "adiposos"@pt ;
    lexinfo:number lexinfo:plural ;
    lexinfo:gender lexinfo:masculine .

dbres:entry_adiposo_sense1 a ontolex:LexicalSense ;
    skos:definition "Que contém gordura."@pt ;
    lemonety:etymology dbres:etym_adiposo_sense1_h1,
        dbres:etym_adiposo_sense1_h2 .

dbres:etym_adiposo_sense1_h1 a lemonety:Etymology ;
    dcterms:source dbsrc:source_houaiss ;
    dicbio:etymologicalProcess dicbio:created ;
    dicbio:hasWordFormationRelation dbres:adiposo_derivation ;
    dicbio:etymologicalArgumentation """O dicionário Houaiss afirma tratar-se de derivação sufixal a partir de *ádipe* (gordura animal) com o acréscimo do sufixo *-oso*."""@pt ;
    dicbio:confidenceLevel dicbio:plausible .

dbres:adiposo_derivation a morph:WordFormationRelation ;
    vartrans:source dbres:entry_adipe ;
    vartrans:target dbres:entry_adiposo ;
    vartrans:category dicbio:Suffixation .

dbres:etym_adiposo_sense1_h2 a lemonety:Etymology ;
    dcterms:creator dbauth:bruno_maroneze,
        dbauth:fabiani_goncalves ;
    dcterms:source dbsrc:dicbio_project ;
    dicbio:etymologicalProcess dicbio:borrowed ;
    dicbio:semanticEtymon dbres:entry_adiposus_sense1 ;
    dicbio:etymologicalArgumentation """A forma latina *adiposus*, ainda que não esteja registrada nos dicionários de latim da Antiguidade, pode ser encontrada em textos em latim científico, como, por exemplo, na expressão "panniculus adiposus", presente na "Acta Physico-Medica" de 1730 (https://www.google.com.br/books/edition/Acta_physico_medica_Academiae_caesareae/bYy3qY5Fgn8C). Dessa forma, o étimo da forma portuguesa pode ser o latim científico, e não uma formação vernacular, como propõe o dicionário Houaiss."""@pt ;
    dicbio:confidenceLevel dicbio:probable .

dbres:entry_adiposus a ontolex:LexicalEntry ;
    dcterms:created "2026-08-10"^^xsd:date ;
    dcterms:creator dbauth:bruno_maroneze ;
    dcterms:language glotto:lati1261 ;
    lexinfo:partOfSpeech lexinfo:adjective ;
    ontolex:canonicalForm dbres:form_adiposus ;
    dicbio:externalEntry <http://lila-erc.eu/data/id/lemma/152495> ;
    ontolex:sense dbres:entry_adiposus_sense1 .

dbres:form_adiposus a ontolex:Form ;
    ontolex:writtenRep "adiposus"@la .

dbres:entry_adiposus_sense1 a ontolex:LexicalSense ;
    dicbio:hasAttestation dbres:attestation_adiposus ;
    skos:definition "Que contém gordura."@pt .

dbres:attestation_adiposus a dicbio:Attestation ;
    dcterms:source dbsrc:source_acta_physico_medica_1730 ;
    skos:note "Ocorrência encontrada na expressão 'panniculus adiposus'."@pt ;
    dicbio:attestationDate "1730"^^xsd:gYear .

dbres:attestation_adiposo a dicbio:Attestation ;
    dcterms:source dbsrc:work_anatomiasantucci ;
    dicbio:attestationDate "1739"^^xsd:gYear .
```

(A entrada de *ádipe*, citada acima como primitivo em `vartrans:source`, está descrita por extenso em §13.9.)

---

### 13.12. Exemplo de uma relação de sentido

No verbete *tronco*, as duas maneiras como Brotero e Vandelli relacionam *tronco* e *caule* (§8.11) são registradas como duas relações de sentido, cada uma com sua fonte:

```turtle
dbres:senserel_tronco_caule_brotero a vartrans:SenseRelation ;
    vartrans:source dbres:entry_tronco_sense1 ;
    vartrans:target dbres:entry_caule_sense1 ;
    vartrans:category lexinfo:hypernym ;
    dcterms:source dbsrc:work_compendio1brotero ;
    skos:note "Brotero apresenta tronco como termo geral, de que caule é uma espécie, mas nos exemplos emprega caule também como termo geral."@pt .

dbres:senserel_tronco_caule_vandelli a vartrans:SenseRelation ;
    vartrans:source dbres:entry_tronco_sense1 ;
    vartrans:target dbres:entry_caule_sense1 ;
    vartrans:category lexinfo:approximateSynonym ;
    dcterms:source dbsrc:work_diciovandelli ;
    skos:note "No trecho \"Tronco, ou caule\", Vandelli parece tratar os dois termos como sinônimos."@pt .
```

## 14. Alinhamentos com outras ontologias

### 14.1. OntoLex-Lemon

A camada lexical da Ontologia DicBio é construída diretamente sobre o modelo *core* de OntoLex-Lemon. As entradas do dicionário são representadas como `ontolex:LexicalEntry`, associadas às suas formas (`ontolex:Form`, relacionadas por `ontolex:canonicalForm` e `ontolex:otherForm`) e às suas acepções (`ontolex:LexicalSense`, relacionadas por `ontolex:sense`). Essa separação entre entrada, forma e acepção é o fundamento sobre o qual as demais camadas da ontologia — etimológica, morfológica e documental — são construídas (ver §8.3). A Ontologia DicBio não estende nem restringe formalmente essas classes.

### 14.2. LemonEty

A Ontologia DicBio reutiliza `lemonety:Etymology` para representar hipóteses etimológicas, bem como a propriedade `lemonety:etymology` para relacionar a hipótese à entrada lexical cuja etimologia ela descreve. Entretanto, devido à opção de separar a descrição do étimo em formal (referente apenas à evolução do significante) e semântica (referente ao significado), a classe `lemonety:Etymon` não é reutilizada, sendo substituída pelo emprego das propriedades `dicbio:semanticEtymon` e `dicbio:formalEtymon`, relacionando a hipótese etimológica à forma correspondente ao étimo formal e à acepção correspondente ao étimo semântico.

As demais classes e propriedades de *LemonEty* também não foram reutilizadas, devido à opção por um formato próprio de modelagem.
	
### 14.3. SKOS

A Ontologia DicBio utiliza SKOS em dois sentidos complementares. Em primeiro lugar, SKOS fornece a estrutura para os vocabulários controlados próprios da ontologia — `dicbio:EtymologicalCertaintyScheme`, `dicbio:EtymologicalProcessScheme` e `dicbio:WordFormationTypeScheme` (§12) —, cujas classes de valores (`dicbio:EtymologicalProcess`, `dicbio:WordFormationType`) são subclasses de `skos:Concept`. Em segundo lugar, `skos:Concept` é usada diretamente, sem subclasse própria, para representar conceitos de domínio associados às acepções via `ontolex:reference`, permitindo o alinhamento com ontologias externas por meio de `skos:exactMatch` (ver exemplo em §13.8). Essas duas utilizações de SKOS atendem a necessidades distintas — controle terminológico interno e alinhamento conceitual externo — e não devem ser confundidas. Em ambos os casos, `skos:exactMatch` aplica-se somente a conceitos; a correspondência entre entradas lexicais do DicBio e de outros recursos lexicais é expressa por `dicbio:externalEntry` (§8.10 e §11.4.1).

### 14.4. LexInfo

LexInfo é reutilizada, nos dados do DicBio (embora não como dependência formal da ontologia — ver §7.2), para representar propriedades e valores gramaticais das entradas e formas lexicais, como categoria gramatical (`lexinfo:partOfSpeech`), gênero (`lexinfo:gender`), número (`lexinfo:number`) e caso (`lexinfo:case` — especialmente para as formas latinas), conforme ilustrado nos exemplos de §13.1 e §13.2.


### 14.5. Tabela de alinhamentos

| DicBio | Ontologia externa | Elemento externo | Tipo de relação |
|---|---|---|---|
| `dicbio:EtymologicalProcess` | SKOS | `skos:Concept` | `rdfs:subClassOf` |
| `dicbio:WordFormationType` | SKOS | `skos:Concept` | `rdfs:subClassOf` |
| `dicbio:Attestation` | PROV-O | `prov:Entity` | `rdfs:subClassOf` |
| `dicbio:realizesSense` | ITS-RDF | `itsrdf:taIdentRef` | `rdfs:subPropertyOf` |
---

## 15. Inferências e raciocínio

A Ontologia DicBio 1.0 foi submetida a testes de consistência lógica utilizando o reasoner HermiT, executado por meio do Owlready2 e do ROBOT (ver §15.4). O reasoner classificou a ontologia sem apresentar erros de consistência.

Entre as inferências esperadas encontra-se a classificação das instâncias de `dicbio:EtymologicalProcess` e `dicbio:WordFormationType` como instâncias de `skos:Concept`.

### 15.1. Perfil de raciocínio

A Ontologia DicBio 1.0 foi desenvolvida e testada com o reasoner **HermiT**. A ontologia importa OntoLex-Lemon, LemonEty, OntoLex-Morph, SKOS, PROV-O, NIF e ITS-RDF (ver §4 e §7.1), e as inferências relevantes para a versão 1.0 decorrem principalmente das relações `rdfs:subClassOf` entre classes próprias e classes dos vocabulários reutilizados (§14.5), e das declarações de `rdfs:domain`/`rdfs:range` das propriedades próprias (§11).

### 15.2. Inferências esperadas

As inferências esperadas decorrem principalmente das relações de subsunção entre classes e das declarações de domínio e contradomínio das propriedades. Essas inferências permitem que recursos sejam reconhecidos como instâncias de classes mais gerais, mesmo quando essa classificação não está explicitamente declarada nos dados.

Exemplo:

```turtle
dicbio:EtymologicalProcess
    rdfs:subClassOf skos:Concept .
```

Consequentemente, uma instância de `dicbio:EtymologicalProcess` também é inferida como instância de `skos:Concept`.

### 15.3. Domínio e contradomínio

As declarações de `rdfs:domain` e `rdfs:range` das propriedades próprias da ontologia (§11) permitem inferir a classe das instâncias relacionadas por essas propriedades. Por exemplo, como `dicbio:formalEtymon` tem `rdfs:range ontolex:Form`, o objeto é inferido como `ontolex:Form`. Da mesma forma, `dicbio:semanticEtymon` tem contradomínio `ontolex:LexicalSense`, de modo que o objeto é inferido como `ontolex:LexicalSense`.

É importante distinguir as inferências realizadas pelo reasoner OWL da validação estrutural dos dados por meio de SHACL. A validação SHACL não pressupõe a materialização das inferências da ontologia. Por isso, nos dados do DicBio, os recursos utilizados como étimos semânticos devem ser explicitamente declarados como instâncias de `ontolex:LexicalSense`, ainda que essa classificação possa ser inferida pelo reasoner a partir de outras declarações.

### 15.4. Testes com reasoner

A ontologia DicBio e uma amostra de seus dados foram submetidas a testes de consistência, de inferência e de qualidade em duas etapas complementares, ambas com o reasoner HermiT.

#### 15.4.1. Testes com HermiT via Owlready2

Em 7 de novembro de 2026, o HermiT (versão 1.3.8) foi executado por meio do Owlready2. As execuções incluíram as importações carregadas da ontologia e não apontaram inconsistências nos conjuntos testados. Em dados sintéticos (ou seja, criados especificamente para os testes), seis inferências de domínio e contradomínio das propriedades `semanticEtymon`, `formalEtymon` e `hasAttestation` foram confirmadas. Na amostra de dados, quatro consultas não encontraram os padrões de tipos e relações indesejados selecionados. A materialização de relações inferidas entre indivíduos foi desativada devido a um erro interno do HermiT nessa etapa, e tipos indiretos (como a classificação de entradas lexicais como `semiotics:Expression`, decorrente dos axiomas do OntoLex-Lemon) não foram materializados.

#### 15.4.2. Testes com ROBOT

Em 13 de novembro de 2026, a ontologia foi testada com o ROBOT (versão 1.9.11, com HermiT 1.4.5 e OWL API 4.5.29) em dois conjuntos: (a) a ontologia isolada; (b) a ontologia acrescida dos arquivos de fontes (`sources.ttl`), de autores (`authors.ttl`) e da entrada *adiposo*, como amostra. As importações foram resolvidas por meio de cópias locais registradas em um catálogo XML, porque, na data dos testes, os IRIs do LemonEty e do NIF não respondiam e o IRI do OntoLex-Morph devolvia o documento do núcleo do OntoLex-Lemon. Os testes compreenderam:

- **Consistência e classificação:** os dois conjuntos são consistentes e não contêm classes insatisfazíveis.
- **Inferência de tipos nos dados:** o reasoner atribuiu às entradas lexicais o tipo `semiotics:Expression` e às acepções o tipo `semiotics:Meaning` (ambos decorrentes dos axiomas do OntoLex-Lemon, o que confirma a expectativa não verificada na etapa anterior), à relação de formação de palavras o tipo `vartrans:LexicalRelation` e às atestações o tipo `prov:Entity` (§14.5). Todas as inferências correspondem ao esperado, e nenhuma indicou uso indevido de propriedades.
- **Perfil OWL 2 DL:** o fecho de importações (*imports closure*, ou seja, o conjunto formado pela ontologia e pelas demais ontologias que ela importa) não está integralmente no perfil OWL 2 DL, mas as violações restantes localizam-se nas próprias ontologias importadas (sobretudo propriedades de metadados usadas sem declaração e propriedades declaradas com tipos conflitantes). A única violação originada na ontologia DicBio é o uso de `xsd:gYear` (ver §15.4.3). Nos dados, os termos de LexInfo, BIBO e FOAF aparecem como não declarados, pois esses vocabulários não são importados (§7.2). Uma verificação complementar confirmou que todos os termos desses vocabulários empregados nos dados existem nas respectivas especificações.
- **Relatório de qualidade:** além de regras do ROBOT aplicáveis a ontologias fora do contexto OBO, foram executadas consultas SPARQL próprias que verificam rótulos e definições em português e inglês, conceitos SKOS sem esquema, recursos sem tipo e o uso de propriedades em desacordo com seus domínios e contradomínios declarados (em relação aos tipos afirmados nos dados). Nenhum problema foi encontrado.

#### 15.4.3. Decisões de modelagem decorrentes dos testes

Os testes motivaram duas decisões. Primeiro, o Dublin Core Terms deixou de ser importado, e as propriedades utilizadas passaram a ser declaradas como anotações (ver §7.1). Segundo, manteve-se `xsd:gYear` como contradomínio de `dicbio:attestationDate` (§11.3.3), embora esse tipo não integre o mapa de tipos de dados do OWL 2. O HermiT o desconsidera na classificação, de modo que o reasoner não valida esses valores. A validação é feita pelas formas SHACL (`sh:datatype xsd:gYear`). A escolha privilegia a adequação semântica — a precisão cronológica disponível nas fontes é, em geral, o ano — e a interoperabilidade com outros conjuntos de dados abertos.

**Alcance dos resultados:** Os resultados se limitam aos arquivos, axiomas e casos examinados. A amostra de dados reúne uma única entrada e suas entidades relacionadas; as demais entradas serão testadas após a revisão com as formas SHACL. As consultas negativas verificam a ausência dos padrões no grafo consultado, não a negação lógica das afirmações. Nenhuma das duas etapas testou a materialização de relações inferidas entre indivíduos.

### 15.5. Limites do raciocínio

A consistência lógica da ontologia e a validação estrutural dos dados são procedimentos distintos. O reasoner OWL verifica a consistência dos axiomas e permite obter inferências a partir das relações formalmente declaradas. Esse procedimento, entretanto, não garante que os dados estejam completos ou que atendam a todas as convenções de modelagem estabelecidas pelo projeto.

A validação dos dados do DicBio é realizada por meio de formas SHACL, que permitem verificar restrições estruturais, cardinalidades, propriedades obrigatórias e outras condições específicas da representação dos dados. Assim, a ontologia e o SHACL desempenham funções complementares: a primeira define o modelo semântico; o segundo estabelece critérios de validação para sua aplicação.

---

## 16. Limitações

### 16.1. Limitações conceituais

A versão 1.0 não pretende constituir uma representação exaustiva de todos os fenômenos lexicais, etimológicos e histórico-documentais relacionados à terminologia biológica. Ela estabelece um modelo suficientemente geral para a representação dos dados atualmente contemplados pelo projeto, podendo ser ampliada em versões futuras.

Algumas necessidades de modelagem que surgirem com a expansão do *corpus*, a inclusão de novos tipos de dados ou a incorporação de novos casos lexicográficos poderão exigir extensões ou revisões da ontologia. Tais alterações serão avaliadas em versões posteriores, preservando-se, sempre que possível, a compatibilidade com as versões anteriores.

### 16.2. Questões em desenvolvimento

A integração completa com NIF requer a definição de uma estratégia consistente para representação dos offsets de termos, sentenças e parágrafos no corpus. Essa questão será aprofundada durante o desenvolvimento da camada de integração com o corpus.

A propriedade `dicbio:externalEntry` (§11.4.1) não declara contradomínio, pois seus alvos pertencem a classes diferentes conforme o recurso externo (lemas do LiLa, páginas e entradas do DBnary). Se o projeto passar a se ligar a mais recursos, ela poderá ser refinada em uma versão 1.x, por exemplo com subpropriedades específicas por recurso.

---

## 17. Histórico de versões

| Versão | Data | Descrição |
|---|---|---|
| desenvolvimento | 2025-2026 | Desenvolvimento e revisão da ontologia |
| 1.0 | 2026-08-11 | Primeira versão estável |

### 17.1. Política para versões futuras

Uma versão de correção (por exemplo, 1.0.1) reúne apenas emendas que não alteram a estrutura conceitual da ontologia — correções de rótulos, definições, exemplos ou erros de digitação nos URIs, sem acréscimo ou remoção de classes e propriedades.

Uma versão compatível (1.x) pode acrescentar novas classes, propriedades ou conceitos aos vocabulários controlados, desde que não altere o significado dos elementos já existentes nem quebre dados publicados sob versões anteriores da série 1.x.

Uma versão com mudanças incompatíveis (2.x) é necessária sempre que uma alteração modificar o significado de uma classe ou propriedade existente, remover elementos da ontologia, ou alterar domínio/contradomínio de forma que invalide dados anteriormente válidos. Nesse caso, a ontologia recebe uma nova URI de versão (§4.2) e a compatibilidade retroativa não é garantida.

---

## Referências

São incluídas aqui as referências bibliográficas e documentais das ontologias e vocabulários reutilizados.

### Ontologias e vocabulários

- OntoLex-Lemon: CIMIANO, P.; MCCRAE, J. P.; BUITELAAR, P. *Lexicon Model for Ontologies: Community Report, 10 May 2016*. Ontology-Lexicon (OntoLex) Community Group, W3C, 2016. Disponível em: https://www.w3.org/2016/05/ontolex. Ver também: MCCRAE, J. P.; BOSQUE-GIL, J.; GRACIA, J.; BUITELAAR, P.; CIMIANO, P. The OntoLex-Lemon Model: development and applications. In: *Proceedings of eLex 2017*. Leiden, 2017.
- LemonEty: KHAN, A. F. Towards the Representation of Etymological Data on the Semantic Web. *Information*, v. 9, n. 12, p. 304, 2018. DOI: 10.3390/info9120304.
- SKOS: MILES, A.; BECHHOFER, S. (ed.). *SKOS Simple Knowledge Organization System Reference*. W3C Recommendation, 18 August 2009. Disponível em: https://www.w3.org/TR/skos-reference/.
- LexInfo: CIMIANO, P.; BUITELAAR, P.; MCCRAE, J.; SINTEK, M. LexInfo: A declarative model for the lexicon-ontology interface. *Journal of Web Semantics: Science, Services and Agents on the World Wide Web*, v. 9, n. 1, p. 29-51, 2011. DOI: 10.1016/j.websem.2010.11.001.
- PROV-O: LEBO, T.; SAHOO, S.; MCGUINNESS, D. (ed.). *PROV-O: The PROV Ontology*. W3C Recommendation, 30 April 2013. Disponível em: https://www.w3.org/TR/prov-o/.
- NIF: HELLMANN, S.; LEHMANN, J.; AUER, S.; BRÜMMER, M. Integrating NLP using Linked Data. In: *The Semantic Web – ISWC 2013*. Lecture Notes in Computer Science, v. 8219. Berlin/Heidelberg: Springer, 2013. p. 98-113. Disponível em: https://link.springer.com/chapter/10.1007/978-3-642-41338-4_7.
- Dublin Core Terms (DCMI Metadata Terms): DCMI Usage Board. *DCMI Metadata Terms*. 2020. Disponível em: https://www.dublincore.org/specifications/dublin-core/dcmi-terms/.
- OntoLex-Morph: CHIARCOS, C.; IONOV, M.; MCCRAE, J.; PELLEGRINI, M. (ed.). *The OntoLex Module for Morphology*. Draft Community Group Report. Disponível em: https://ontolex.github.io/morph/.
- ITS-RDF: FILIP, D. et al. (ed.) *Internationalization Tag Set (ITS) Version 2.0*. W3C Recommendation 29 October 2013. Disponível em: https://www.w3.org/TR/its20/.


### Documentação e especificações

- FOAF: BRICKLEY, D.; MILLER, L. *FOAF Vocabulary Specification 0.99*. Disponível em: http://xmlns.com/foaf/spec/.
- BIBO (The Bibliographic Ontology): D'ARCUS, B.; GIASSON, F. *Bibliographic Ontology (BIBO) in RDF*. Disponível em: https://www.dublincore.org/specifications/bibo/bibo/.
- Glottolog (usado via `glotto:`): HAMMARSTRÖM, H.; FORKEL, R.; HASPELMATH, M.; BANK, S. *Glottolog 5.3*. Leipzig: Max Planck Institute for Evolutionary Anthropology. Disponível em: https://glottolog.org.
- LiLa Knowledge Base (usado via `dicbio:externalEntry` nas entradas latinas, §13.5): PASSAROTTI, M. (ed.) *LiLa: Linking Latin*. Disponível em: https://lila-erc.eu/.
- DBnary (usado via `dicbio:externalEntry` nas entradas em português, §13.1): SÉRASSET, G. DBnary: Wiktionary as a Lemon-based multilingual lexical resource in RDF. *Semantic Web*, 2015. DOI: 10.3233/SW-140147.

### Ferramentas utilizadas

- ROBOT: JACKSON, R. C. et al. ROBOT: A Tool for Automating Ontology Workflows. *BMC Bioinformatics*, v. 20, 407, 2019. DOI: 10.1186/s12859-019-3002-3.
- HermiT: GLIMM, B. et al. HermiT: An OWL 2 Reasoner. *Journal of Automated Reasoning*, v. 53, n. 3, p. 245-269, 2014. DOI: 10.1007/s10817-014-9305-1.

---

## Documentos relacionados

- **DicBio — Guia de Modelagem dos Dados:** <!-- link futuro -->
- **DicBio — Protocolo de descrição dos termos:** <!-- link, se mantido -->
- **DicBio — SHACL Shapes:** <!-- link futuro -->
- **DicBio Ontology — arquivo Turtle:** <!-- link futuro -->
