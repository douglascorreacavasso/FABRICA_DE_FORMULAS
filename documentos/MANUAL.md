# Fábrica de Fórmulas — manual e homologação consolidada

**Idealização e desenvolvimento: Douglas Corrêa Cavasso.** Contato: douglas.cavasso@gmail.com.

Versão de referência: 2.4.4, candidata em revisão. O código-fonte não é um instalador. A página pública somente libera pacotes correspondentes à Release aprovada.

## Operação
A fábrica pesquisa relações matemáticas locais, compõe expressões, analisa dimensões, testa candidatas com dados independentes, extrai características de arquivos e armazena evidências em SQLite. Na abertura, a área Descoberta está disponível imediatamente. Como funciona e Modo aula são opcionais. Exemplo: no simulador, expressão 2*x+1 e x=3 produz 7. Validação empírica não é prova universal.

## Arquitetura e continuidade
- [Motores e arquitetura](../docs/ARQUITETURA.md)
- [Manual operacional](../docs/MANUAL.md)
- [Treinamento e desafios](../docs/BETA_TESTER.md)
- [Referências científicas](../docs/REFERENCIAS.md)
- [Histórico consolidado](../CHANGELOG.md)
- [Segurança e privacidade](../SECURITY.md)
- [Publicação e compilação](../docs/PUBLICACAO.md)
- [Protocolo técnico](../docs/HOMOLOGACAO.md)
- [Captura histórica do ambiente operacional](../docs/capturas/inicio.png)

## Distribuição e recuperação
O instalador deve ser compilado em ambiente da plataforma e incorporar Python e bibliotecas. Nunca substitua um instalador final por scripts de desenvolvimento. Os lançadores procuram somente o pacote correspondente na raiz ou em release/. A ausência do pacote é informada sem executar arquivo inexistente. Em Windows o WebView2 pode ser necessário. A instalação deve preservar os dados e registrar logs; o teste CI Windows foi ampliado para reinstalação da mesma versão, verificação e desinstalação. Isso não comprova atualização de uma versão antiga nem rollback Windows.

## Estado da revisão de 11/12/2026
- REPROVADO: distribuição anterior pelo erro de instalação relatado; inicializadores antigos apontavam para arquivos retirados da raiz.
- APROVADO na base local anterior à revisão: 48 testes Python em Linux, sem validação nativa Windows/macOS.
- NÃO TESTADO: novos inicializadores em Windows, reinstalação nativa, instalador gráfico em ambiente limpo, aprovação visual da barra de tarefas, tradução integral, desempenho prolongado, assinatura/notarização, portabilidade e atualização entre versões reais.
- NÃO APLICÁVEL: aplicativo móvel nativo nesta distribuição desktop; interface web responsiva não equivale a app móvel.
- Acompanhe [Actions](https://github.com/douglascorreacavasso/FABRICA_DE_FORMULAS/actions) e [Releases](https://github.com/douglascorreacavasso/FABRICA_DE_FORMULAS/releases). Não considere a candidata homologada sem evidências.

## English summary
A desktop mathematical discovery lab. Use the operational workspace directly, or choose the optional guided tutorials and lessons. Source downloads are not installers. Native release artifacts must pass platform checks and release approval. The complete English application and full native validation are not certified yet.

### Resultado nativo observado na primeira execução
A execução 48803704435 registrou sucesso nos runners Windows 2022 e 2025. O Ubuntu 24.04 compilou o aplicativo, mas falhou ao iniciar Qt/xcb (código -6), com bibliotecas libxcb-shape, libxcb-icccm e libxcb-keysyms ausentes e avisos de libpulse/libva. A revisão seguinte acrescenta essas dependências ao runner e verifica o plugin antes de trocar a instalação Linux; a instalação de bibliotecas via apt exige confirmação. A correção ainda precisa passar na nova execução. Windows Server em CI não equivale a Windows 10/11 desktop real.
