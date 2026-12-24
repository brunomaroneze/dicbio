# A fazer

- [ ] Semedo: definir os lemas e criar os verbetes dos termos marcados (139 formas sem verbete, em `relatorios/lemas_sem_verbete.csv`); até lá, ficam sem verbete e sem link.
- [ ] RDF: trocar os URIs `dicbio.fflch.usp.br` pelo URI permanente.
- [ ] RDF: rodar `scripts/numerar_tags.py` quando o grafo for finalizado (incluir antes o Carvalho e o Imbert no `MAPA_OBRAS`).
- [ ] Equipe: atualizar os membros em `documentacao/textos/tecnicos/equipe.md` (incluir os da FFLCH).
- [ ] UFRGS: logotipo (o texto já está no prefácio).
- [ ] Novaes: completar os 205 verbetes provisórios (ocultos).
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
