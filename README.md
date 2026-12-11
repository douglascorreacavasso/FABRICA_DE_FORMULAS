# Fábrica de Fórmulas — V2.4.4

**Laboratório matemático desktop independente** | Windows • Linux • macOS

> **CANDIDATA DE HOMOLOGAÇÃO — publicação bloqueada.** Não distribuir aos beta testers antes da aprovação nativa dos sistemas.

![Ícone da Fábrica de Fórmulas](assets/icone.png)

Idealizado e desenvolvido por **Douglas Corrêa Cavasso**, com apoio de ferramentas de inteligência artificial. Contato: **douglas.cavasso@gmail.com**. GitHub: https://github.com/douglascorreacavasso. Confirme o endereço antes da publicação.

## Para que serve

Descobrir relações matemáticas em dados, propor fórmulas, testar sua validade empírica, compor expressões, investigar dimensões e guardar conhecimento com evidências. O objetivo de longo prazo é fornecer conhecimento estruturado à memória e ao grafo do Nerael. Esta fábrica funciona independentemente dele; não altera o banco do Nerael.

## Distribuição e instalação

Esta árvore contém **código-fonte de engenharia**, não a versão operacional pronta. A distribuição V2.4.4 utiliza pacotes compilados nos respectivos sistemas em CI. Não compila Python nem bibliotecas na máquina do beta tester. Os antigos bootstraps online foram retirados da raiz publicável; seu código permanece em `instalador/bootstrap/` para desenvolvimento, não como rota de instalação pública.

| Plataforma alvo | Nome do pacote gerado após CI |
|---|---|
| Windows x64 | `FabricaDeFormulas-Setup-x64.exe` |
| Ubuntu 24.04 x64 | `FabricaDeFormulas-Linux-x64.sh` |
| macOS Intel | `FabricaDeFormulas-macOS-x64.command` |
| macOS Apple Silicon | `FabricaDeFormulas-macOS-arm64.command` |

A página `index.html` é informativa. O botão de download permanece bloqueado sem Release correspondente e evidência da matriz de CI. Em macOS a arquitetura deve ser escolhida manualmente. O Windows pode exigir WebView2; Linux e macOS exigem bibliotecas nativas e sessão gráfica. O pacote não possui assinatura comercial/notarização. Não desative proteções do sistema. Consulte [protocolo](docs/HOMOLOGACAO.md) e [publicação](docs/PUBLICACAO.md).

## Como funciona

Ao abrir o aplicativo, você entra diretamente em **Descoberta**, com o ambiente operacional normal. Os dois botões no topo são independentes e opcionais: **Como funciona** oferece 15 desafios com dados prontos, execução real, aprovação/reprovação, variações e relatório JSON; **Modo aula** ensina conceitos matemáticos. **Voltar ao programa** retorna à última ferramenta, preservando os campos e resultados. Não há treinamento obrigatório. Consulte [guia do beta tester](docs/BETA_TESTER.md).

| Área | Funções |
|---|---|
| Descoberta | Famílias clássicas, avançadas e esparsas; até oito variáveis; conjuntos separados |
| Simulador | Cálculo seguro, composição e análise dimensional SI |
| Dados multimodais | Características mensuráveis de textos, imagens, WAV, vídeos e grafos JSON |
| Pesquisa avançada | Equivalência polinomial limitada, contraexemplos, equações dinâmicas com derivadas fornecidas |
| Biblioteca | Memória local SQLite, evidências, subexpressões, exportação JSON |
| Bancada | Relatórios reproduzíveis de testes programáticos |

Exemplo: no simulador, use `2*x+1`, variável `x`, linhas `[[3],[5]]`: os resultados esperados são 7 e 11. Uma validação empírica não é prova universal. A fábrica ainda não realiza descoberta simbólica irrestrita nem fusão multimodal autônoma.

## Estrutura da raiz publicável

```text
index.html              Apresentação GitHub Pages
index.js                Detecção de sistema e downloads
instalacao.html         Instruções
README.md               Documentação inicial
VERSION                 Versão
release/                Binários gerados em CI (não presentes no ZIP de fonte)
ABRIR_FABRICA.bat       Inicializador Windows
VERIFICAR_WINDOWS.bat   Verificação Windows
DESINSTALAR_WINDOWS.bat Desinstalação Windows
abrir_fabrica.sh        Inicializador Linux/macOS
verificar.sh            Verificação Linux/macOS
desinstalar.sh         Desinstalação Linux/macOS
desktop.py             Aplicação desktop compartilhada
assets/                Ícones e estilos
fabrica/               Motores e interface operacional
instalador/            Fontes, gerador e transação de instalação
PROGRAMA/              Motores legados
testes/                Regressões
ferramentas/           Auditorias e verificadores
relatorios/            Evidências históricas e atuais
docs/                  Manuais
.github/workflows/     CI Windows, plataformas e Pages
```

O ZIP do repositório tem esses arquivos diretamente na raiz. O acervo histórico completo e os repositórios de terceiros foram preservados **em um ZIP separado**, não dentro do projeto publicável. Não extraia esse acervo na pasta Git: não é dependência operacional, contém caminhos longos e exige revisão de licenças antes de redistribuição. Para substituir um repositório antigo, preserve um backup, remova os arquivos antigos que não pertencem à nova estrutura e confirme a lista de exclusões no GitHub Desktop antes do commit.

## Validação e limitações

A nova arquitetura elimina a compilação no destino como rota pública. A matriz CI foi escrita para compilar, instalar, verificar a janela com 15 desafios, atualizar e desinstalar nos runners correspondentes, com manifesto e hashes por commit. O estado atualizado da matriz nativa deve ser consultado em [GitHub Actions](https://github.com/douglascorreacavasso/FABRICA_DE_FORMULAS/actions). A distribuição permanece bloqueada enquanto não houver Release aprovada. Os inicializadores procuram os nomes reais dos pacotes pré-compilados e informam a ausência de arquivos, sem tentar compilar no computador do usuário. Consulte [evidências locais](relatorios/v244/VALIDACAO.md). Nenhum teste local prova funcionamento universal.

## Capturas e documentação consolidada

![Ambiente operacional — captura histórica](docs/capturas/inicio.png)

[Manual consolidado e critérios de homologação](documentos/MANUAL.md) · [English overview](#english-overview)

## Dados e direitos

Dados em `%LOCALAPPDATA%\FabricaDeFormulas\dados`, `~/.local/share/FabricaDeFormulas/dados` (ou `XDG_DATA_HOME`) e `~/Library/Application Support/FabricaDeFormulas/dados`. Desinstalação preserva os dados; faça backup com o programa fechado. O servidor escuta apenas em localhost, não publique sua API na internet.

- [Manual de operação](docs/MANUAL.md)
- [Arquitetura](docs/ARQUITETURA.md)
- [GitHub e publicação](docs/PUBLICACAO.md)
- [Segurança](SECURITY.md)
- [Histórico](CHANGELOG.md)
- [Referências](docs/REFERENCIAS.md)
- [Autoria e direitos](DIREITOS.md)

Não foi atribuída licença aberta ao código autoral sem autorização. Dependências e materiais de terceiros conservam suas próprias licenças.

## English overview

Formula Factory is a local desktop mathematical research lab by Douglas Corrêa Cavasso. It discovers candidate equations from data, evaluates expressions, checks dimensions, analyzes measurable multimedia features, and stores evidence in SQLite. The operational workspace opens immediately; optional guided tutorials and lessons are available in the top bar. This repository is source code, not a ready-to-install release. Native Windows x64, Ubuntu x64 and macOS Intel/Apple Silicon packages must pass CI and the required release review before distribution. See [Actions](https://github.com/douglascorreacavasso/FABRICA_DE_FORMULAS/actions), [Releases](https://github.com/douglascorreacavasso/FABRICA_DE_FORMULAS/releases) and [manual](documentos/MANUAL.md). Full English application translation is not yet certified.
