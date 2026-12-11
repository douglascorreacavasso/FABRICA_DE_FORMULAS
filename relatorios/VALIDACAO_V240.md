# Validação V2.4.0

## Execuções concluídas
- 33/33 testes atuais (TESTES_V240.txt), 22/22 testes legados CPU (TESTES_LEGADOS_V240.txt).
- 15/15 cenários guiados executados no Chromium por automação de cliques, com respostas do servidor HTTP Python real. A navegação direta a localhost é bloqueada por política administrativa deste ambiente; o harness carrega o HTML/CSS/JS original em página de teste e usa uma ponte de transporte Python para a API real. O armazenamento local foi simulado nesse harness, com restauração de estado verificada. Isto não é uma homologação de WebView2/Windows.
- Exportação JSON real via browser headless, retorno ao laboratório, variação de preço, preservação da biblioteca durante testes guiados e gravação na descoberta manual, temas e responsividade 390/768/1440, sem erros JavaScript durante a rodada concluída. Evidências: VALIDACAO_GUIA_BROWSER.json e docs/capturas.
- Uma tentativa complementar de percorrer todas as 36 variações adicionais atingiu o limite da ferramenta; não contabilizada como execução concluída. Os 15 cenários base e uma variação adicional foram confirmados na rodada anterior completa.
- Sintaxe Python/JavaScript verificada. Não houve nova rodada de 100 mil ciclos; os relatórios históricos permanecem preservados.

## Pendências
- Compilação de EXE/Setup, instalação, desinstalação, janela WebView2 e aparência real do ícone na barra de tarefas exigem Windows. O ambiente Linux não oferece toolchain Windows, Wine ou rede para obter os binários. A automação Windows está preparada para build e smoke tests, mas ainda não foi executada. Não há EXE neste ZIP. Não houve push ao GitHub.
- Validação beta humana ainda pendente, contato herdado da versão anterior deve ser confirmado antes de publicação.

## Reprodução
`python -m unittest discover -s testes -v`; `python -m unittest discover -s PROGRAMA -p 'test_motores_v28_1.py' -v`. Para o harness: `pip install playwright`; `playwright install chromium`; execute `python ferramentas/validar_guia_browser.py` (ou defina CHROMIUM_PATH para Chromium instalado). O script usa porta local 18765; mantenha-a livre.
