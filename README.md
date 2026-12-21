# Dicionário Histórico de Termos da Biologia

## Visão geral

O *Dicionário Histórico de Termos da Biologia* é um projeto de Humanidades Digitais dedicado ao estudo histórico do léxico científico português a partir dos séculos XVII e XVIII. O projeto reúne um dicionário histórico, um *corpus* digital anotado em TEI-XML e uma representação lexical em RDF seguindo o modelo OntoLex-Lemon.

## Objetivos
Os objetivos são:

- Documentar a história dos termos científicos;
- Construir um *corpus* histórico de textos científicos em língua portuguesa;
- Disponibilizar os dados em formatos reutilizáveis (XML e RDF).

O *Dicionário Histórico de Termos da Biologia* é consultável neste link:
https://dicbio.org

## Principais recursos
No site do projeto, é possível:

- Consultar os verbetes;
- Consultar o *corpus* transcrito e as imagens das obras (no site do córpus, https://corpus.dicbio.org).

Este repositório contém:

- o código-fonte do dicionário (em Python e Django);
- o código do site do *corpus*, que é exibido em endereço próprio;
- os dados do dicionário em RDF (OntoLex-Lemon).

Os dados são continuamente atualizados à medida que o dicionário também é atualizado.

O *corpus* em que o dicionário se baseia, o **[Corpus Histórico da Linguagem da Medicina em Português](https://corpus.dicbio.org)**, fruto da parceria com o projeto da Profa. Maria José Bocorny Finatto (UFRGS), tem repositório próprio: https://github.com/brunomaroneze/corpusHistoricoMedicina. Lá estão os arquivos TEI-XML das obras, a ferramenta de conferência das transcrições e a documentação do *corpus*.

## Tecnologias utilizadas

- Python
- Django
- Bootstrap
- TEI-XML
- RDF
- OntoLex-Lemon

## Arquitetura

O *corpus*, transcrito usando ferramentas computacionais (em especial o Transkribus) e revisão humana, está anotado com marcações do padrão TEI-XML. Um script em Python (comando ```python manage.py processar_obras_tei```) converte os textos para HTML (para serem exibidos no site). Outro script (comando ```python manage.py extract_corpus_terms```) extrai todos os elementos ```<term>``` do *corpus* e gera um arquivo CSV (```termos_extraidos.csv```) contendo um contexto (em geral, frase ou parágrafo) para cada termo.

As informações dos verbetes (definições, explicações etimológicas, classe gramatical etc.) estão nos arquivos ```DadosDoDicionario.csv``` e ```definitions.csv```, atualizados manualmente. Atualmente, estão sendo feitos testes para disponibilizar esses dados em formato RDF, de modo que LLMs possam redigir os verbetes de forma semiautomática. Esses dados em RDF (Turtle) estão na pasta ```entries```.

Os arquivos CSV são transformados num banco de dados administrado por scripts da biblioteca Django (Python), biblioteca essa que também é empregada no *front-end*.

## Estrutura do repositório

Este repositório contém diversas subpastas com todos os códigos necessários para rodar o site do projeto.

Algumas subpastas de interesse são:
- ```corpus_digital```: código do site do *corpus* (conversão do TEI para HTML, busca, documentação);
- ```data```: contém os arquivos CSV e Turtle com os dados dos verbetes;
- ```documentacao```: contém os textos da seção "Documentação" em formato MarkDown;
- ```scripts```: contém scripts diversos para manipular os dados.

## Como executar o site localmente

Para executar o site localmente, as seguintes etapas são necessárias:

1. Clonar este repositório e o do *corpus*, lado a lado na mesma pasta (comandos ```git clone https://github.com/brunomaroneze/dicbio``` e ```git clone https://github.com/brunomaroneze/corpusHistoricoMedicina```). Se o *corpus* estiver em outro lugar, indicar a pasta na variável ```CORPUS_DIR``` do arquivo ```.env```;
2. Criar um ambiente virtual (comando ```python -m venv venv```);
3. Instalar as dependências necessárias (comando ```pip install -r requirements.txt```);
4. Criar o banco de dados (comando ```python manage.py migrate```);
5. Gerar a lista de contextos do *corpus* (comando ```python manage.py extract_corpus_terms --force-regen```);
6. Gerar os metadados das obras do *corpus* (comando ```python manage.py import_obra_metadata```);
7. Extrair os dados dos verbetes dos arquivos CSV (comando ```python manage.py import_dictionary_data```);
8. Converter os arquivos XML do *corpus* para HTML (comando ```python manage.py processar_obras_tei --force```), depois dos verbetes, porque só há *link* para verbete que existe;
9. Rodar o servidor local (comando ```python manage.py runserver```).

No computador, o *corpus* aparece em http://127.0.0.1:8000/corpus/. Na VPS, ele tem endereço próprio (variável ```CORPUS_HOST```), e os endereços antigos em ```/corpus/``` redirecionam para lá.

O passo 8 também gera o índice da busca no *corpus*. A busca pela grafia atual usa a tabela `grafia/formas.csv`, do repositório do *corpus*. Quando o texto das obras mudar, ela pode ser gerada de novo (comando ```python manage.py gerar_tabela_grafia```, depois do passo 8); as linhas com a coluna `conferida` preenchida não são alteradas.

## Como colaborar com o projeto

Os interessados em colaborar podem fazer seus próprios "forks" e enviar *pull requests* a este repositório.

O coordenador do projeto pode ser contatado pelo e-mail brunomaroneze@ufgd.edu.br.

## Documentação

A documentação detalhada pode ser acessada em https://dicbio.org/documentacao/.

## Financiamento

O projeto contou com financiamento do CNPq (2023-2024) e atualmente conta com o financiamento da FUNDECT.

## Como citar

MARONEZE, Bruno Oliveira. **Dicionário Histórico de Termos da Biologia**. Versão 1.0.0. Dourados: Universidade Federal da Grande Dourados, 2026. Disponível em: https://dicbio.org.

Os dados para citação também estão no arquivo [CITATION.cff](CITATION.cff). Para citar um verbete específico, use a referência indicada ao final do verbete, no site.

<!-- Depois da primeira release, incluir o DOI geral do Zenodo na referência acima. -->

## Licença

- **Código-fonte:** licenciado sob a licença MIT (ver o arquivo [LICENSE.md](LICENSE.md)).

- **Dados, documentação e demais conteúdos:** disponibilizados sob a Licença [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) (ver o arquivo [LICENSE-DATA.md](LICENSE-DATA.md)).

- **Corpus:** as transcrições e a marcação TEI-XML estão no repositório do *corpus*, com licença e exceções próprias.
