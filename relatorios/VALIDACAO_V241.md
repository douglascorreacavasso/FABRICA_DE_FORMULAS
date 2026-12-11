# Validação V2.4.1 — Correção de navegação e design

- Inicialização: Descoberta matemática é a única tela visível, sem obrigação de aula ou guia.
- Dois botões no cabeçalho: Como funciona (15 desafios) e Modo aula (conceitos e simulação). A navegação lateral contém somente ferramentas operacionais.
- Voltar ao programa retorna à última ferramenta; os campos de entrada e resultados permanecem no DOM. Ao clicar explicitamente em abrir ferramenta com dados de um desafio, o exemplo preenche os campos, como antes.
- Interface: painéis lado a lado em telas largas, ação de descoberta no topo, resumo de expressão e métricas provenientes da API real; resposta JSON integral preservada.
- Testes unitários e integração: 33/33; testes legados: 22/22. Logs separados.
- Testes Chromium: uso do simulador antes de qualquer aula; dois modos separados; retorno preservando entrada e resultado; inicialização direta mesmo com progresso salvo; 15/15 cenários confirmados pelo motor real; exportação, persistência simulada do progresso no harness, descoberta manual, variação, 3 temas e responsividade 390/768/1440 px sem overflow horizontal. Arquivo VALIDACAO_GUIA_BROWSER_V241.json e capturas em capturas_v241/.
- O Chromium foi executado com HTML/CSS/JS reais e ponte para API HTTP Python real, pois a política do ambiente bloqueia navegação localhost no Chromium. Não equivale a homologação da janela WebView2 Windows.
- Sintaxe JavaScript e Python do launcher verificadas. O teste nativo do workflow foi atualizado para conferir tela inicial e ativar os modos pelo cabeçalho. O EXE/Setup não foi compilado ou homologado nesta sessão Linux.
- Nenhuma nova rodada de estresse de 100 mil ciclos: esta revisão trata da experiência de uso. Motores, acervo e relatórios anteriores mantidos.
