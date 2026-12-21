# A fazer

- [ ] Semedo: definir os lemas e criar os verbetes dos termos marcados (139 formas sem verbete, em `relatorios/lemas_sem_verbete.csv`); até lá, ficam sem verbete e sem link.
- [ ] RDF: trocar os URIs `dicbio.fflch.usp.br` pelo URI permanente.
- [ ] RDF: rodar `scripts/numerar_tags.py` quando o grafo for finalizado (incluir antes o Carvalho e o Imbert no `MAPA_OBRAS`).
- [ ] Equipe: atualizar os membros em `documentacao/textos/tecnicos/equipe.md` (incluir os da FFLCH).
- [ ] UFRGS: logotipo (o texto já está no prefácio).
- [ ] Novaes: completar os 205 verbetes provisórios (ocultos).
- [ ] Testes: os 2 testes de `verbetes/tests.py` (`ImportarOcorrenciasTests`) falham porque `import_dictionary_data` lê `data/DadosDoDicionario.csv` para ocultar os provisórios, e o teste não cria esse arquivo na pasta temporária. Corrigir o teste ou o comando, sem mudar a implantação.
- [ ] Assistente: a avaliação na página é só Boa/Ruim + comentário. Depois de ver os comentários dos testes, considerar categorias como as da ficha do relatório (Correta, Parcial, Errada, Inventou informação, Não consultou) ou uma escala, gravadas no mesmo registro (`assistente/registro.py`, linhas `tipo: avaliacao`).
- [ ] Córpus: as tarefas do córpus (transcrição, conferência, grafia, imagens, Bluteau, textos da UFRGS) estão no `A_FAZER.md` do repositório corpusHistoricoMedicina.
