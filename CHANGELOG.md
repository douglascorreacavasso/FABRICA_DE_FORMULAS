# Revisão de distribuição — 11/12/2026 (candidata 2.4.4)

- Corrige nomes e ausência de pacotes nos inicializadores Windows/Linux/macOS.
- Vincula o site ao repositório oficial e acrescenta capturas históricas e documentação consolidada.
- Amplia CI Windows com reinstalação, preservação de dados, verificação pós-reinstalação, desinstalação e coleta de logs.
- Corrige dependências Qt/xcb ausentes identificadas nos logs nativos de Ubuntu; adiciona diagnóstico prévio no pacote Linux e consentimento para dependências de sistema.
- Não declara homologação nativa nem publica Release sem aprovação.

## V2.4.3 — candidata bloqueada

- Leitura UTF-8 explícita, processos nativos com código real, fallback Python/WebView2, isolamento de dependências, nova verificação da janela antes/depois da troca e logs persistentes. Publicação retida até homologação.

# 2.4.1 — Área de trabalho primeiro

- Abertura direta em Descoberta, sem aula ou tutorial obrigatório.
- Como funciona e Modo aula são dois modos independentes, acessíveis pelo topo.
- Retorno à última ferramenta, preservando campos e resultados.
- Painéis de entrada e resultado reorganizados e resumo de métricas reais.
- Testes do navegador e smoke test Windows atualizados.

# Histórico

## 2.3.1 — distribuição Windows e GitHub
- Página pública, guia de instalação e documentação técnica; autoria e contato.
- Identidade visual violeta/dourada, ícones PNG/SVG/ICO.
- Preparação de desktop WebView2, build PyInstaller, Inno Setup por usuário, CI Windows e GitHub Pages.
- Dados instalados separados da aplicação e relatórios reorganizados.
- Preservação dos motores V2.3, legados, registros e acervo de referências.
- Build Windows pendente de execução no ambiente apropriado; não é uma rodada matemática nova.

## 2.3
Busca esparsa, Pareto, equivalência polinomial, contraexemplos, dimensões, dinâmica e subexpressões. Relatório histórico de 100.000 ciclos.

## 2.2
Composição avançada, ajuste de frequências e exponenciais, análise dimensional e validação reforçada. Relatório histórico de 50.000 ciclos.

## 2.1
Motor complementar, extração multimodal, interface e persistência. Relatório histórico de 10.000 ciclos.

## 2.4.0 — Interface e beta tester
- Novo ícone de curva matemática (SVG/PNG/ICO em sete resoluções), identidade nativa Windows, atalhos com AppUserModelID consistente e ícone aplicado à janela WinForms.
- Tela inicial renovada, botão Como funciona sempre disponível, 15 desafios com explicação, exemplos prontos, execução real, resultado esperado, aprovação/reprovação, anotações e exportação.
- Cenários de descoberta usam `persist:false` para não gravar na biblioteca pessoal; o fluxo manual mantém o comportamento de gravação anterior.
- Opção de levar os dados do exemplo à ferramenta real, conferência externa e leitura arredondada apenas para apresentação.
- Build Windows inclui recursos do guia e teste visual automatizado de janela, ícone e primeiro desafio após instalação. Ainda depende de execução em Windows.

## V2.4.2 — Distribuição desktop e raiz curta

- Raiz publicável direta, `index.html`, `index.js`, downloads autocontidos; acervo histórico separado.
- Bootstrap Windows PE x64 com ícone incorporado, instaladores Linux/macOS; inicializadores, verificadores e desinstaladores.
- Instalação online de runtime, bibliotecas, WebView2/Qt e build local, transação de atualização com verificação e rollback.
- Limite de conexões, tempo de leitura, validação de Host/Origin/Content-Length, porta estável e tratamento de falhas.
- 100.000 ciclos de verificadores programáticos e bateria real de regressão e navegação; homologação nativa pendente.

## V2.4.4 — Distribuição pré-compilada (código de homologação)
- Instaladores online retirados da distribuição pública; pipeline nativo e bloqueio de release por commit, hashes e aprovação.
- Empacotador POSIX pré-compilado sem Python no destino; validação antes/depois e rollback.
- Corrigidos caracteres de controle no HTML; seleção manual Intel/Apple Silicon.
- Teste nativo de interface ampliado de um para quinze desafios; não executado nesta sessão.
- Sem alteração nos motores matemáticos. Release não homologada.
