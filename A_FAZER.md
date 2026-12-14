# A fazer

- [ ] Semedo: definir os lemas e criar os verbetes dos termos marcados (139 formas sem verbete, em `relatorios/lemas_sem_verbete.csv`); até lá, ficam sem verbete e sem link.
- [ ] RDF: trocar os URIs `dicbio.fflch.usp.br` pelo URI permanente.
- [ ] RDF: rodar `scripts/numerar_tags.py` quando o grafo for finalizado (incluir antes o Carvalho e o Imbert no `MAPA_OBRAS`).
- [ ] Equipe: atualizar os membros em `documentacao/textos/tecnicos/equipe.md` (incluir os da FFLCH e da UFRGS).
- [ ] UFRGS: logotipo (o texto já está no prefácio).
- [ ] Imagens: verificar as licenças de Santucci (Duke), Novaes (National Library of Medicine) e Brotero (autorização da Universidade de Coimbra ou Google Books). Até lá, "Imagem indisponível".
- [ ] Brotero 2: decidir o que fazer com as pp. 138 e 302, em branco.
- [ ] Novaes: completar os 205 verbetes provisórios (ocultos).
- [ ] Carvalho: conferir o relatório `carvalhoavisotranskribus/scripts/relatorios/hifen_palavras_raras.txt` (em `corpus_digital/obras`, fora do Git).
- [ ] Brotero 2: conferir os 26 relatórios de `brotero2transkribus/revisao/` (em `corpus_digital/obras`, fora do Git).
- [ ] Grafia: conferir `data/grafia/formas.csv` (preencher `conferida` nas linhas revistas, a começar pelas `regras: …` mais frequentes). A forma atual pode ter mais de uma palavra (aindaque → ainda que).
- [ ] Línguas: conferir `relatorios/linguas_nao_marcadas.csv` (gerado por `scripts/listar_linguas_nao_marcadas.py`; as frases vêm primeiro). Frases e termos latinos isolados → `<foreign xml:lang="la">` (francês: `fr`; grego: `grc`); nomes científicos de plantas e animais → `<name type="taxon">`; o `<form xml:lang="la">` dos verbetes de Brotero e Vandelli fica como está.
- [ ] Frases: conferir os `<s>` marcados automaticamente por `scripts/marcar_sentencas.py` (ainda sem `xml:id`) e depois numerá-los, continuando a numeração dos `<s>` que já existiam.
- [ ] Testes: os 2 testes de `verbetes/tests.py` (`ImportarOcorrenciasTests`) falham porque `import_dictionary_data` lê `data/DadosDoDicionario.csv` para ocultar os provisórios, e o teste não cria esse arquivo na pasta temporária. Corrigir o teste ou o comando, sem mudar a implantação.
- [ ] Assistente: a avaliação na página é só Boa/Ruim + comentário. Depois de ver os comentários dos testes, considerar categorias como as da ficha do relatório (Correta, Parcial, Errada, Inventou informação, Não consultou) ou uma escala, gravadas no mesmo registro (`assistente/registro.py`, linhas `tipo: avaliacao`).
