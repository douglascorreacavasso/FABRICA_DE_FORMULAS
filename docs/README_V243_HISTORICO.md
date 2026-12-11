# Fábrica de Fórmulas — V2.4.3

**Laboratório matemático desktop independente** | Windows • Linux • macOS

> **CANDIDATA DE HOMOLOGAÇÃO — publicação bloqueada.** Não distribuir aos beta testers antes da aprovação nativa dos sistemas.

![Ícone da Fábrica de Fórmulas](assets/icone.png)

Idealizado e desenvolvido por **Douglas Corrêa Cavasso**, com apoio de ferramentas de inteligência artificial. Contato: **douglas.cavasso@gmail.com**. GitHub: https://github.com/douglascorreacavasso. Confirme o endereço antes da publicação.

## Para que serve

Descobrir relações matemáticas em dados, propor fórmulas, testar sua validade empírica, compor expressões, investigar dimensões e guardar conhecimento com evidências. O objetivo de longo prazo é fornecer conhecimento estruturado à memória e ao grafo do Nerael. Esta fábrica funciona independentemente dele; não altera o banco do Nerael.

## Baixar, instalar e abrir

A página `index.html` é a apresentação pública do **aplicativo de computador**, não a própria aplicação online. O botão de download usa `index.js` para reconhecer o sistema operacional e oferecer o instalador correspondente, inclusive antes de publicar uma Release. Há também escolha manual de plataforma. Os downloads são arquivos autocontidos com código do aplicativo, não links vazios.

| Sistema | Instalador online incluído na raiz | Abrir / verificar |
|---|---|---|
| Windows 10/11 x64 | [Instalar-Windows-x64.exe](Instalar-Windows-x64.exe) | `ABRIR_FABRICA.bat` / `VERIFICAR_WINDOWS.bat` |
| Linux Debian/Ubuntu x86_64 | [Instalar-Linux.sh](Instalar-Linux.sh) | `bash abrir_fabrica.sh` / `bash verificar.sh` |
| macOS Intel ou Apple Silicon | [Instalar-macOS.command](Instalar-macOS.command) | `bash abrir_fabrica.sh` / `bash verificar.sh` |

O instalador online prepara as dependências e constrói a aplicação nativa no computador de destino: Windows procura Python já existente e tenta runtimes oficiais alternativos, WebView2 bootstrapper/standalone, bibliotecas e PyInstaller; Linux prepara Python/venv, bibliotecas de sistema e Qt; macOS utiliza Python oficial e WebKit/Cocoa. Não é necessário instalar Java, C#, C++ ou um pacote JSON separado — a aplicação não depende deles como pré-requisitos manuais. A primeira instalação exige internet, espaço em disco e, quando necessário, autorização administrativa. Em Linux e macOS, execute pelo Terminal (`bash Instalar-Linux.sh` ou `bash Instalar-macOS.command`) caso o navegador não preserve o bit executável. Não desative SmartScreen, Gatekeeper ou outras proteções. O instalador Windows online é um PE x64 real, com ícone, compilado em Go; **o EXE da aplicação em si é gerado pelo instalador no Windows**, não está pré-compilado neste ZIP. Os pacotes não possuem assinatura comercial/notarização.

Antes de substituir uma instalação existente, a rotina transacional testa a nova aplicação e testa novamente após mover para o destino; em caso de falha, restaura a versão anterior. A pasta de dados do usuário é separada. O teste de verificação inicia o servidor local em porta temporária, valida os recursos de tela, calcula uma expressão e confirma o SQLite em dados temporários. A janela normal abre na porta local fixa 8765; feche a instância anterior antes de atualizar. Consulte [instalação detalhada](instalacao.html) e [publicação](docs/PUBLICACAO.md).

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
SHA256SUMS.txt          Integridade dos instaladores
Instalar-Windows-x64.exe  Bootstrap real Windows
Instalar-Linux.sh       Instalador autocontido
Instalar-macOS.command  Instalador autocontido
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

A V2.4.2 registrou 100.000 ciclos históricos de distribuição. Nesta candidata V2.4.3, a recuperação foi testada por 100.000 cenários de injeção de falhas, 500 transações reais de arquivos e 100.000 ciclos de navegação/seleção do sistema. Resultados e limites: [relatório V2.4.3](relatorios/VALIDACAO_V243.md), [protocolo de homologação](docs/HOMOLOGACAO.md). Não são instalações nativas nem agentes de IA independentes. A publicação automática foi bloqueada. Para a liberação, a matriz nativa deve passar e o responsável deve confirmar o resultado.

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
