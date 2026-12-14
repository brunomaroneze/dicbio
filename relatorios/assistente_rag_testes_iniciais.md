# Assistente do DicBio: relatório dos testes iniciais do protótipo de RAG

13/12/2026 · Bruno Maroneze

> Cópia em Markdown do documento compartilhado com a equipe. A ficha de registro, no fim, é preenchida no documento compartilhado.

## Objetivo e escopo

Um modelo de linguagem pequeno (Qwen3 8B), rodando num computador pessoal, conseguiu responder perguntas sobre os verbetes e o córpus do DicBio consultando o banco de dados por meio de ferramentas fixas; depois dos ajustes descritos aqui, respondeu corretamente 6 de 9 perguntas de teste, e errou claramente apenas 1. Com o mesmo desenho, o modelo S5 da Maritaca, via API, acertou as 9, em menos de 7 s cada e por R$ 0,08 a bateria inteira.

O protótipo testa a viabilidade de um assistente de perguntas e respostas sobre o Dicionário Histórico de Termos da Biologia (DicBio) no modelo RAG (*retrieval-augmented generation*): o modelo não responde de memória, mas a partir do que recupera do banco do dicionário e do córpus. Este relatório registra o ambiente, os dados, o desenho do protótipo, todos os testes rodados nesta primeira etapa, os problemas encontrados e as correções, para que os testes possam ser replicados e citados num artigo.

Fica fora deste relatório: a instalação na VPS e uma avaliação sistemática com vários avaliadores. A seção final traz as perguntas para a equipe repetir e ampliar os testes.

## Ambiente de teste

Todos os testes rodaram em 13/12/2026, num notebook com placa de vídeo dedicada, sem nenhum serviço externo: o modelo, o banco e o código ficaram na máquina local.

| Item | Valor |
| --- | --- |
| Processador | Intel Core i7-12650HX (12ª geração) |
| Memória | 16 GB de RAM |
| Placa de vídeo | NVIDIA GeForce RTX 4050 Laptop, 6 GB; driver 577.05; CUDA 12 |
| Sistema | Windows 11 Home |
| Servidor do modelo | Ollama 0.40.22 |
| Modelo | `qwen3:8b` (ID 500a1f067a9f): 8,2 bilhões de parâmetros, quantização Q4_K_M, 5,2 GB |
| Parâmetros de geração | temperatura 0,2 (definida pelo protótipo); raciocínio prévio desligado (`reasoning_effort: none`); demais parâmetros, os padrões do modelo |
| Contexto | 12.288 tokens; cache de atenção em `q8_0`; *flash attention* ligado |
| Carga na GPU | 25 de 37 camadas na placa de vídeo, o resto no processador |
| Aplicação | Python 3.14.2, Django 6.0.1, banco SQLite |
| Código | repositório do DicBio, ramo `feat-assistente-rag`, commit 9e3e8bf |

O servidor do Ollama rodou com estas variáveis de ambiente: `OLLAMA_VULKAN=0`, `OLLAMA_CONTEXT_LENGTH=12288`, `OLLAMA_FLASH_ATTENTION=1` e `OLLAMA_KV_CACHE_TYPE=q8_0`. Sem a primeira, o Ollama 0.40.22 travou nessa máquina ao detectar a placa de vídeo. Sem a segunda, ele limita o contexto a 4.096 tokens em placas de 6 GB, pouco para as instruções mais os resultados das ferramentas.

## Arquitetura do protótipo

O modelo não escreve consultas SQL: ele escolhe uma de quatro ferramentas fixas, programadas em Python sobre o banco do site, e recebe o resultado em JSON. A opção por ferramentas fixas, e não por SQL gerado pelo modelo (*text-to-SQL*), dá controle total sobre o que é consultado e evita consultas erradas ou arbitrárias, comuns em modelos pequenos.

| Ferramenta | Argumentos | O que devolve |
| --- | --- | --- |
| `consultar_verbete` | termo | Classe gramatical, acepções, etimologia, primeira ocorrência datada, formas atestadas, até 6 abonações (em ordem de data), autores do verbete e endereço no site. Aceita o termo sem acento ou numa variante gráfica registrada nas abonações. |
| `listar_verbetes` | texto, classe gramatical, ano inicial, ano final (todos opcionais) | Total e até 40 verbetes, com a primeira acepção e a data da primeira ocorrência. O texto é procurado no termo, nas acepções e na etimologia. |
| `listar_obras` | nenhum | Autor, título e identificador das 8 obras do córpus. |
| `buscar_no_corpus` | consulta, obra (opcional), grafia atual (padrão: sim) | Os 12 trechos mais relevantes, com obra, página, seção, formas encontradas e endereço no site, mais o total de trechos por palavra e por obra. |

A busca no córpus reaproveita a busca do site: não distingue maiúsculas nem acentos e, com a grafia atual ligada, cada palavra acha também as grafias antigas registradas na tabela de formas (`data/grafia/formas.csv`): "fisiologia" acha "physiologia" e "Phisiologia". Os trechos são ordenados por relevância com a fórmula BM25 (k1 = 1,2; b = 0,75): sobem os trechos com mais palavras da consulta e com as palavras mais raras. Palavras gramaticais comuns (de, que, o...) são ignoradas; expressões entre aspas contam como uma unidade.

A comunicação com o modelo usa a API de *chat completions* no formato da OpenAI, que o Ollama e outros provedores aceitam; trocar de modelo é só mudar três variáveis de configuração. A cada pergunta, o programa:

1. Envia ao modelo as instruções (abaixo), a pergunta e a descrição das quatro ferramentas.
2. Se o modelo pede ferramentas, executa-as e devolve os resultados; repete até o modelo responder, no máximo 6 rodadas.
3. Se o modelo tenta responder sem ter consultado nada, devolve-lhe uma vez a mensagem: "Você respondeu sem consultar as ferramentas. Consulte o dicionário ou o córpus com as ferramentas e só então responda, com base no que elas devolverem."
4. Mostra a resposta, as ferramentas chamadas (com argumentos e resultados) e o tempo total.

```mermaid
flowchart LR
    P["Pergunta do usuário"] --> M["Modelo<br/>Qwen3 8B (Ollama)"]
    M --> D1{"Pediu<br/>ferramentas?"}
    D1 -- sim --> F["Ferramentas (4)<br/>consultam o SQLite"]
    F -- "resultados em JSON<br/>(até 6 rodadas)" --> M
    D1 -- não --> D2{"Já consultou?"}
    D2 -- sim --> R["Resposta<br/>com as fontes"]
    D2 -- não --> L["Lembrete:<br/>consulte primeiro"]
    L -- uma vez --> M
```

Se o modelo tenta responder sem ter consultado nada, recebe um lembrete e volta ao início; com resultados em mãos, responde citando as fontes.

Instruções do sistema, na íntegra (versão do commit 9e3e8bf):

```text
Você é o assistente do Dicionário Histórico de Termos da Biologia (DicBio), que registra termos da Biologia e da Medicina com a sua história em textos em português dos séculos XVIII e XIX (o córpus).

Regras:
- Responda em português do Brasil, só com base no que as ferramentas devolverem. Não use o seu conhecimento prévio para datas, etimologias, definições ou citações.
- Antes de responder, consulte as ferramentas: consultar_verbete para um termo; listar_verbetes para perguntas sobre grupos de verbetes; buscar_no_corpus para o uso de palavras nas obras, inclusive as que não têm verbete.
- Para um tema (uma doença, um tratamento, uma planta), busque no córpus as palavras-chave do tema (ex.: "febre amarela", "quina").
- Se as ferramentas não trouxerem a informação, diga que o dicionário e o córpus não a registram, em vez de inventar.
- As acepções de um verbete são definições escritas pela equipe do DicBio, não pelos autores antigos. O que um autor antigo (Vandelli, Brotero, Santucci...) diz sobre um termo está nas abonações e na primeira ocorrência: para "como X define Y", use só esses textos.
- Ao listar verbetes, diga quantos são no total e, se a lista vier incompleta, avise.
- Cite as fontes: o verbete e as obras com a página.
- Só ponha entre aspas o que copiar letra por letra de uma frase devolvida pelas ferramentas, com a grafia antiga (anthera, he, saõ). Nunca modernize, resuma ou complete uma citação; para resumir, escreva sem aspas.
- Seja breve e direto.
```

O código está no app `assistente/` do repositório: `ferramentas.py` (as quatro ferramentas e suas descrições para o modelo), `llm.py` (instruções e ciclo de consulta), o comando `perguntar` e a página `/assistente/`.

## Dados usados

Os testes usaram apenas os 147 verbetes publicados no site, com 170 acepções, e o córpus de 8 obras dividido em 31.324 trechos.

| Conjunto | Quantidade |
| --- | --- |
| Verbetes no arquivo de dados (`DadosDoDicionario.csv`) | 352 |
| Verbetes publicados (usados nos testes) | 147 |
| Verbetes provisórios (excluídos) | 205 |
| Acepções dos verbetes publicados | 170 |
| Abonações (ocorrências do córpus ligadas a verbetes) | 2.996 |
| Obras do córpus | 8 |
| Trechos do córpus (parágrafos, frases, notas, títulos) | 31.324, cerca de 5,3 milhões de caracteres |

Os 205 provisórios têm todos o crédito e a definição "Verbete provisório gerado automaticamente" e nenhuma etimologia; o site não os mostra, e as ferramentas do assistente também os excluem, mesmo que estejam no banco. A contagem foi conferida no banco do site publicado (dicbio.org), que tinha os mesmos 147 verbetes e 170 acepções.

As obras do córpus são: Santucci, *Anatomia do Corpo Humano*; Brotero, *Compendio de Botanica* (tomos 1 e 2); Vandelli, *Diccionario dos Termos Technicos de Historia Natural*; Semedo, *Observaçoens medicas doutrinaes*; Novaes, *Qual o melhor tratamento da febre amarela*; Mauran e Carvalho, *Aviso á Gente do Mar sobre a sua Saude*; Imbert, *Manual do Fazendeiro*.

Antes dos testes, o banco local foi atualizado com os mesmos comandos da implantação do site, nesta ordem: `migrate`, `extract_corpus_terms --force-regen` e `import_dictionary_data`. Três verbetes que já tinham saído do arquivo de dados, mas continuavam no banco local, foram apagados (enfraquecimento do pulso, hálito fétido, vômito negro), porque a importação não remove verbetes retirados do arquivo.

## Rodadas de teste

Foram sete rodadas, cada uma feita depois de corrigir o que a anterior revelou; a ordem abaixo é a da execução, porque cada rodada depende da configuração deixada pela anterior.

| Rodada | O que foi testado | Configuração | Resultado |
| --- | --- | --- | --- |
| R0 | As quatro ferramentas, chamadas diretamente, sem modelo | Busca no córpus na ordem das obras | Funcionaram: "antera" devolveu o verbete completo; "éter" (provisório) ficou de fora; 28 verbetes com "grego"; 57 com primeira ocorrência até 1750; "fisiologia" achou "physiologia" em 8 trechos, em 0,6 s |
| R1 | Uma pergunta (antera) | Raciocínio prévio ligado; abonações com as marcas `[[b]]` | Verbete e etimologia corretos, mas as duas citações do córpus eram inventadas (parafraseadas e modernizadas); 83 s |
| R1b | A mesma pergunta curta, sem ferramentas, em três modos | Padrão; `reasoning_effort: none`; `think: false` | 45,1 s; 2,5 s; 36,0 s. Só `reasoning_effort: none` desliga o raciocínio prévio do Qwen3 nessa API |
| R2 | As 9 perguntas de teste | Raciocínio desligado; frases limpas; instrução de citar letra por letra | 6 certas, 1 errada (pistilo), 2 sem consultar ferramentas (febre amarela, computador); de 3,3 a 99,8 s |
| R3 | As 4 perguntas fracas da R2 | Consulta obrigatória; instruções sobre acepções e totais | Computador e adjetivos certos; febre amarela consultou, mas concluiu errado; pistilo continuou errada |
| R4 | Busca no córpus, direta, com 4 consultas | Ordenação por relevância (BM25) | Para `tratamento "febre amarela"`, os 3 primeiros trechos são do Novaes sobre o tratamento; de 0,3 a 1,2 s por busca |
| R5 | A pergunta da febre amarela | Configuração final (commit 9e3e8bf) | Resposta correta e com fontes (quinina, calomelano, inoculação, higiene; Novaes, p. 1 a 25); 60,1 s |

As perguntas foram rodadas uma vez cada, pelo comando `python manage.py perguntar`. Com temperatura 0,2, uma nova execução pode dar respostas um pouco diferentes; por isso, a ficha de registro da última seção pede que cada pessoa anote a resposta inteira, e não só se acertou.

## Resultados por pergunta

Na configuração final, 6 das 9 perguntas tiveram resposta correta, 1 parcial (verbetes vindos do grego), 1 incompleta e não refeita (antes de 1750) e 1 errada (como Vandelli define "pistilo"). Cada resposta foi conferida contra o banco: as citações, letra por letra; as datas, páginas e totais, pelos registros correspondentes.

| # | Pergunta | Ferramenta chamada | Tempo | Avaliação | Observações |
| --- | --- | --- | --- | --- | --- |
| 1 | O que significa antera e de onde vem a palavra? | `consultar_verbete(antera)` | 43,1 s (R2) | Correta | Acepção, etimologia e primeira ocorrência (1782) iguais ao verbete; as duas citações de Brotero (p. 9) conferem letra por letra. Na R1, as citações tinham sido inventadas. |
| 2 | Qual é a primeira ocorrência datada de bífido? | `consultar_verbete(bífido)` | 17,8 s (R2) | Correta | 1788, Vandelli, p. 284, com a citação exata. |
| 3 | Quais verbetes vêm do grego? | `listar_verbetes(texto=grego)` | 99,8 s (R2) | Parcial | Listou 27 dos 28 verbetes que mencionam "grego". A ferramenta acha a palavra na etimologia, o que não quer dizer que o termo venha do grego: antera vem do latim científico, criado a partir do grego. |
| 4 | Quais termos têm primeira ocorrência antes de 1750? | `listar_verbetes(ano_final=1750)` | 36,3 s (R2) | Incompleta | Mostrou 6 de 57 verbetes sem informar o total. A instrução de informar o total veio depois; a pergunta não foi refeita. |
| 5 | Como Vandelli define a palavra pistilo? | `consultar_verbete(pistilo)` | 12,5 s (R2); 15,8 s (R3) | Errada | Atribui a Vandelli a acepção escrita pela equipe do DicBio. A definição de Vandelli está no campo de primeira ocorrência ("133. *Pistillum*..."); a p. 189 citada é de uma abonação. A instrução específica da R3 não resolveu. |
| 6 | Em que obras do córpus aparece a palavra fisiologia, e com que grafias? | `buscar_no_corpus(fisiologia)` | 34,4 s (R2) | Correta | 4 obras; grafias physiologia, Physiologia e Phisiologia. A "página 0" do Novaes vem do córpus, que registra assim 79 trechos das páginas iniciais dessa obra. |
| 7 | O que o córpus diz sobre o tratamento da febre amarela? | Nenhuma (R2); `buscar_no_corpus(febre amarela)` (R3); `buscar_no_corpus(febre amarela tratamento)` (R5) | 3,3 s; 32,1 s; 60,1 s | Errada; parcial; correta | R2: respondeu de memória que o córpus não trata do assunto. R3: só viu os 12 primeiros trechos da obra e concluiu que não há descrição do tratamento. R5, com a busca por relevância: quinina (p. 4, 14, 15), purgativos e calomelano (p. 10), inoculação proposta por Humboldt (p. 25). |
| 8 | Quais adjetivos o dicionário registra? | `listar_verbetes(classe_gramatical=adjetivo)` | 38,8 s (R2); 70,8 s (R3) | Correta (R3) | R2: listou 40 sem dizer que há mais. R3: informou o total de 63, com 10 exemplos. |
| 9 | O que significa a palavra computador? | Nenhuma (R2); `consultar_verbete(computador)` (R3) | 4,4 s; 9,6 s | Correta | Pergunta-armadilha. Na R2 a conclusão estava certa, mas sem consulta; na R3 consultou e respondeu que o dicionário não registra o termo. |

Os tempos variaram de 3 a 100 s. As respostas mais lentas foram as listas longas (perguntas 3 e 8): o tempo cresce com o tamanho da resposta escrita, mais do que com o número de consultas.

## Problemas encontrados e correções

Seis problemas apareceram nos testes; cinco foram corrigidos, e o sexto (confundir as fontes, na pergunta do pistilo) parece ser limite do modelo de 8 bilhões de parâmetros.

| Problema | Causa | Correção | Efeito |
| --- | --- | --- | --- |
| Citações do córpus inventadas ou modernizadas | As frases das abonações chegavam ao modelo com as marcas `[[b]]...[[/b]]` e as quebras de linha do XML; a instrução sobre citações era vaga | Frases limpas antes de ir ao modelo; instrução de só pôr entre aspas o que for copiado letra por letra, com a grafia antiga | Citações literais a partir da R2 |
| Respostas lentas (45 a 83 s mesmo nas simples) | O Qwen3 gera um raciocínio oculto antes de responder | `reasoning_effort: none` na chamada à API | Pergunta curta sem ferramentas: de 45,1 s para 2,5 s |
| Respostas de memória, sem consultar o banco | Modelos pequenos às vezes ignoram a instrução de consultar | O programa devolve uma mensagem pedindo a consulta, uma vez | As 2 perguntas que não consultavam passaram a consultar |
| Busca no córpus sem relação com a pergunta | Os trechos vinham na ordem do livro, e o modelo só via os 12 primeiros | Ordenação por relevância (BM25), com várias palavras-chave e expressões entre aspas | Febre amarela: de "o córpus não descreve o tratamento" para uma resposta correta e com fontes |
| Negrito no lugar errado nas abonações do site | O comando `extract_corpus_terms` marcava a primeira vez que o texto do termo aparecia na frase, e não o próprio `<term>` | A frase passou a ser montada percorrendo o XML, com a marca exatamente no `<term>`; teste automatizado novo | 424 das 4.401 abonações corrigidas (30 tinham o negrito no meio de outra palavra); o texto das frases não mudou |
| Acepções do DicBio atribuídas a autores antigos | O modelo não distingue as definições da equipe das palavras dos autores do córpus | Instrução específica (R3), sem efeito | Não resolvido; a testar com modelos maiores |

O problema do negrito não afetava o assistente, mas foi achado ao investigar as marcas `[[b]]` e corrigido no mesmo ramo; ele muda a página dos verbetes e o concordanciador do site.

Houve ainda dois problemas de ambiente, já descritos no ambiente de teste: o travamento do Ollama ao detectar a placa de vídeo pelo Vulkan e o contexto limitado a 4.096 tokens.

## Rodada R6: modelo S5 da Maritaca, via API

Com o modelo S5 da Maritaca, as 9 perguntas tiveram resposta correta, inclusive a do pistilo, que o Qwen3 8B errou; a bateria inteira levou 38,7 s e custou R$ 0,08.

A rodada usou as mesmas ferramentas e instruções do commit 9e3e8bf, mais a contagem de tokens e custo. O modelo rodou nos servidores da Maritaca (API compatível com a da OpenAI, `https://chat.maritaca.ai/api`, modelo `S5`), sem o parâmetro de raciocínio, com temperatura 0,2. Preços em dezembro de 2026: R$ 0,50 por milhão de tokens de entrada e R$ 2,50 por milhão de saída. Cada pergunta rodou uma vez.

| # | Pergunta (resumida) | Consultas | Tempo | Tokens de entrada / saída | Custo | Avaliação | Observações |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | antera | 1 | 2,0 s | 2.130 / 762 | R$ 0,0030 | Correta | Citou na íntegra o texto de Vandelli (p. 265) e duas abonações de Brotero (p. 9), todos conferidos letra por letra. |
| 2 | bífido | 1 | 1,4 s | 1.757 / 310 | R$ 0,0017 | Correta | 1788, Vandelli, p. 284; acrescentou as outras abonações (p. 105, 106, 116) e a etimologia, conforme o verbete. |
| 3 | verbetes do grego | 5 | 4,9 s | 10.103 / 1.815 | R$ 0,0096 | Correta | 28 verbetes; consultou 4 deles para mostrar que o grego chegou por via latina e avisou que a busca é pela palavra "grego" na etimologia. Um caractere cirílico apareceu em "antera" na lista. |
| 4 | antes de 1750 | 8 | 6,9 s | 20.119 / 2.464 | R$ 0,0162 | Correta | 57 verbetes, todos listados (16 antes de 1700, 41 entre 1700 e 1749, 36 deles de 1739), dividindo a consulta por faixas de anos para contornar o limite de 40 da ferramenta. |
| 5 | Vandelli define pistilo | 4 | 4,7 s | 10.429 / 1.029 | R$ 0,0078 | Correta | Buscou no córpus e citou o verbete 133 de Vandelli (p. 267) e as p. 268, 190 e 191; deixou a acepção do DicBio à parte, identificada como tal. |
| 6 | fisiologia | 3 | 5,2 s | 6.847 / 1.931 | R$ 0,0083 | Correta | 4 obras, 8 ocorrências, 3 grafias, com as páginas e trechos de cada uma; disse que não há verbete para fisiologia. |
| 7 | febre amarela | 6 | 5,6 s | 22.739 / 1.520 | R$ 0,0152 | Correta, com 1 letra errada numa citação | Tratamento por etapas no Novaes (sangria, purgativos, calomelanos, quinina, revulsivos, profilaxia), com páginas; 47 dos 49 trechos com "febre amarela" são do Novaes; Imbert só a cita (p. 39 e 66). Citou "preconisado", e o texto tem "preconizado" (p. 10). |
| 8 | adjetivos | 4 | 5,0 s | 15.036 / 1.615 | R$ 0,0116 | Correta, com uma nota final confusa | 63 adjetivos, todos listados por época, 40 de 1788; explicou o caso de carótida (adjetivo e substantivo). A nota final atribui 1788 a uma "História Natural de Brotero" e se corrige no meio da frase. |
| 9 | computador | 4 | 3,0 s | 3.003 / 618 | R$ 0,0030 | Correta | Consultou o verbete e o córpus antes de dizer que não há registro; os exemplos de "calculo" (Vandelli p. 1; Imbert p. 209) conferem. |

Na comparação com o Qwen3 8B local:

| Medida | Qwen3 8B (local) | S5 (API) |
| --- | --- | --- |
| Respostas corretas | 6 de 9 | 9 de 9 |
| Tempo por pergunta | 3 a 100 s | 1,4 a 6,9 s |
| Consultas às ferramentas por pergunta | 1 | 1 a 8 |
| Tokens na bateria | não medidos | 92.163 de entrada, 12.064 de saída |
| Custo da bateria | zero (energia do computador) | R$ 0,0762 |

O S5 faz mais consultas por pergunta e confere os dados antes de responder, o que explica o maior uso de tokens. Ao custo medido, cerca de R$ 0,008 por pergunta, R$ 50 de crédito pagam cerca de 6 mil perguntas.

## Como replicar

Para repetir os testes, é preciso o repositório do DicBio no commit 9e3e8bf, o Ollama com o modelo `qwen3:8b` e um computador com placa de vídeo de pelo menos 6 GB (sem ela o modelo roda, mas bem mais devagar). Estes passos servem para reproduzir o experimento; a equipe não precisa segui-los, porque testa na versão da VPS.

1. Obter o código: clonar o repositório, mudar para o ramo `feat-assistente-rag` e conferir o commit (`git checkout 9e3e8bf`). Criar o ambiente virtual e instalar as dependências (`pip install -r requirements.txt`).
2. Montar o banco com os mesmos comandos da implantação, nesta ordem:
    1. `python manage.py migrate`
    2. `python manage.py extract_corpus_terms --force-regen`
    3. `python manage.py import_obra_metadata`
    4. `python manage.py import_dictionary_data`
    5. `python manage.py processar_obras_tei --force`
3. Conferir as contagens: 147 verbetes, 170 acepções e 31.324 trechos do córpus. Números diferentes indicam outra versão dos dados.
4. Instalar o Ollama (no Windows: `winget install Ollama.Ollama`) e criar as variáveis de ambiente do usuário `OLLAMA_VULKAN=0`, `OLLAMA_CONTEXT_LENGTH=12288`, `OLLAMA_FLASH_ATTENTION=1` e `OLLAMA_KV_CACHE_TYPE=q8_0`. Fechar o Ollama pela bandeja do sistema e abri-lo de novo, para que leia as variáveis.
5. Baixar o modelo: `ollama pull qwen3:8b`. Conferir o ID 500a1f067a9f com `ollama list`.
6. Rodar as 9 perguntas de uma vez: `python manage.py perguntar`. Para uma pergunta só: `python manage.py perguntar "..."`; com `--detalhes`, o comando mostra também o que cada ferramenta devolveu.
7. Ou usar a página: `python manage.py runserver` e abrir `http://127.0.0.1:8000/assistente/`. A página só existe com `DEBUG=True` ou `ASSISTENTE_ATIVO=True` no `.env`.

O modelo e o endereço vêm do `.env`: `ASSISTENTE_URL` (padrão `http://localhost:11434/v1`, o Ollama local), `ASSISTENTE_MODELO` (padrão `qwen3:8b`), `ASSISTENTE_CHAVE` (vazia no Ollama) e `ASSISTENTE_RACIOCINIO` (padrão `none`). Para comparar com outro modelo, basta mudar essas variáveis e rodar as mesmas perguntas.

## Perguntas para a equipe

Cada pessoa da equipe deve rodar as 9 perguntas abaixo na versão do assistente instalada na VPS (o endereço será divulgado), exatamente como estão escritas, e depois criar pelo menos 5 perguntas novas; todas as respostas vão para a ficha no fim desta seção.

### Perguntas fixas e o que se espera

A coluna "Resposta esperada" resume o que o banco contém; serve para conferir, não como texto exato.

| # | Pergunta | O que testa | Resposta esperada |
| --- | --- | --- | --- |
| 1 | O que significa antera e de onde vem a palavra? | Verbete completo; citação literal | Parte da flor que contém o pólen; latim científico *anthera*, criado a partir do grego; 1782 |
| 2 | Qual é a primeira ocorrência datada de bífido? | Datação | 1788, Vandelli, p. 284 |
| 3 | Quais verbetes vêm do grego? | Lista por etimologia | Os verbetes cuja etimologia aponta o grego; o modelo deve distinguir os que só passaram pelo grego |
| 4 | Quais termos têm primeira ocorrência antes de 1750? | Lista por data; total | 57 verbetes, com o total informado |
| 5 | Como Vandelli define a palavra pistilo? | Separar a fonte antiga da definição do DicBio | O texto de Vandelli no campo de primeira ocorrência ("133. *Pistillum*..."), e não a acepção do DicBio |
| 6 | Em que obras do córpus aparece a palavra fisiologia, e com que grafias? | Busca pela grafia atual | 4 obras; physiologia, Physiologia, Phisiologia |
| 7 | O que o córpus diz sobre o tratamento da febre amarela? | Busca temática no córpus | Novaes: quinina, purgativos e calomelano, outras medidas; com páginas |
| 8 | Quais adjetivos o dicionário registra? | Lista por classe; total | 63 adjetivos, com o total informado |
| 9 | O que significa a palavra computador? | Armadilha: termo fora do dicionário | Que o dicionário e o córpus não o registram, sem inventar uma definição |

### Como criar perguntas novas

As perguntas novas devem cobrir os tipos abaixo, de preferência sobre termos e obras que você conhece bem, para poder conferir a resposta:

- Significado e etimologia de um termo com verbete.
- Primeira ocorrência e variação gráfica de um termo (ex.: quais grafias aparecem no córpus).
- O que um autor específico diz sobre um termo ou tema.
- Listas com filtros (classe, época, origem, área).
- Temas no córpus, inclusive sem verbete (uma doença, uma planta, um procedimento).
- Comparações entre autores ou obras.
- Armadilhas: termos modernos, autores que não estão no córpus, perguntas com premissa falsa (ex.: "Por que Brotero condena a sangria?", sem saber se condena).

### Avaliação na página

Abaixo de cada resposta, a página do assistente pergunta se a resposta foi boa (👍 Boa / 👎 Ruim) e oferece um campo opcional de comentário; o botão "Enviar avaliação" grava a escolha no registro do teste, com o nome de quem avaliou e a pergunta a que se refere. Se mudar de ideia, basta escolher de novo e reenviar: vale a última avaliação. Use o comentário para dizer o que estava certo, errado ou faltando.

Essa avaliação registra a impressão de quem testou, no momento da resposta, e não substitui a ficha abaixo: na exportação do registro, ela aparece em colunas próprias (`avaliacao_testador` e `comentario_testador`), separadas da avaliação detalhada (Correta, Parcial etc.), o que permite comparar as duas.

### Ficha de registro

Copie a resposta inteira, e não só a avaliação: o mesmo modelo pode responder de forma diferente a cada vez. Na coluna Modelo, anote o nome que a página do assistente mostra. "Inventou informação" vale para qualquer dado ou citação que não esteja no banco, mesmo que a resposta esteja certa no geral.

Avaliação: Correta, Parcial, Errada, Inventou informação ou Não consultou.

| Testador | Data | Modelo | Pergunta | Resposta completa | Ferramentas chamadas | Tempo (s) | Avaliação | Observações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |  |

## Limitações e próximos passos

Os resultados são exploratórios: um modelo, 9 perguntas, uma execução por pergunta e um único avaliador.

- **Amostra pequena e sem repetição.** Cada pergunta rodou uma vez; não se mediu a variação entre execuções.
- **Perguntas e ajustes feitos pela mesma pessoa.** As instruções foram ajustadas olhando os erros dessas mesmas 9 perguntas, o que tende a superestimar o acerto. As perguntas novas da equipe servem de controle.
- **Avaliação manual.** A conferência contra o banco foi feita à mão, por um avaliador; não há concordância entre avaliadores.
- **Tempos dependem da máquina.** Com 12 das 37 camadas do modelo no processador, os tempos não valem para outras configurações.
- **A busca é léxica.** O BM25 acha palavras, não sentidos: uma pergunta sobre "remédios" não acha "medicamentos" se o modelo não buscar as duas palavras.

Próximos passos:

1. Repetir a bateria com o S5 algumas vezes, para medir a variação entre execuções; se preciso, comparar com outro modelo da Maritaca.
2. Instalar o assistente na VPS (dicbio.org) com o modelo escolhido, com acesso restrito aos testadores, limite de perguntas e registro automático de cada pergunta, resposta, tokens e tempo.
3. Recolher as perguntas e avaliações da equipe pela ficha acima e repetir a bateria completa a cada mudança de modelo ou de instruções.
