# Validação efetiva — V2.4.2

## Aprovado no ambiente disponível (Linux x86_64)

- 100.000 ciclos combinados de verificadores programáticos: 1.400.404 verificações, zero falhas na bateria final. Relatório `ATAQUE_DISTRIBUICAO_100K.json`.
- 1.000 cenários adicionais de transação de arquivos: instalação nova/atualização, falha antes/depois da troca, restauração da versão anterior e preservação de dados. Relatório `TESTE_TRANSACAO_1000.json`.
- 35 testes atuais e 22 legados, aprovados. Logs `TESTES_V242.txt` e `TESTES_LEGADOS_V242.txt`.
- 15/15 desafios reais no Chromium via ponte à API Python local. Abertura operacional direta, modos opcionais, retorno preservando dados, exportação e responsividade. `VALIDACAO_GUIA_BROWSER_V242.json`.
- Inicializador Python em modo smoke: interface, ícone, cálculo, API, SQLite. O teste headless não valida janela nativa.
- Bootstrap Windows compilado em Go para PE x64. Tabela de recursos PE contém sete imagens de ícone e grupo de ícones. Extração testada com o mesmo código Go compilado para Linux.
- Ambos os scripts online autocontidos extraíram e verificaram o payload em Linux; SHA-256 dos três instaladores conferido. Sintaxe shell, JavaScript e YAML conferida.
- A tentativa complementar de testar a página pública em Chromium ficou bloqueada/atingiu o limite; lógica JavaScript de detecção e downloads testada na bancada de 100 mil ciclos.

## Pendente — não declarar homologado

O ambiente não tem Windows/macOS, Wine ou as dependências de empacotamento e janela desktop; não foi possível instalar o aplicativo final nativamente nas três plataformas, nem testar WebView2/Qt/WebKit nativos, instalação de dependências em sistema limpo, assinatura, notarização ou barra de tarefas Windows. O EXE entregue é o instalador online real, não o aplicativo Windows pré-compilado. A instalação final exige internet. A CI de plataformas está configurada, ainda não executada. Os testes programáticos não são agentes LLM nem 100 mil instalações completas. Não houve alteração no GitHub do autor.
