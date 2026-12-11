# Fábrica de Fórmulas

![Identidade visual da Fábrica de Fórmulas](assets/icone.png)

**Versão 2.4.2 — guia interativo, beta tester e janela Windows**

Projeto idealizado e desenvolvido por **Douglas Corrêa Cavasso**, com apoio de ferramentas de inteligência artificial na programação, pesquisa e revisão.

**Contato:** [douglas.cavasso@gmail.com](mailto:douglas.cavasso@gmail.com) · [Perfil GitHub](https://github.com/douglascorreacavasso)

## Objetivo

A Fábrica de Fórmulas foi concebida para descobrir, construir, combinar, verificar e catalogar relações matemáticas a partir de dados. Funciona como laboratório independente, sem exigir uma instalação do Nerael. Seu objetivo de longo prazo é fornecer à memória e ao grafo do Nerael fórmulas acompanhadas de evidências, restrições, variáveis e dependências, e cooperar com as fábricas de regras, receitas e metacognição. A integração direta ainda não foi homologada.

## Instalação e download

Abra a seção **Releases** deste repositório. Quando o workflow Windows concluir a compilação e a publicação, baixe `FabricaDeFormulas-Setup-x64.exe` e `SHA256SUMS.txt`. A página [index.html](index.html) é a apresentação pública; [instalacao.html](instalacao.html) é o guia de instalação. O link da página publicada é configurado automaticamente para o repositório real pelo workflow Pages. **Este pacote de código-fonte não inclui um EXE já compilado.**

- Windows 10/11 x64, Microsoft Edge WebView2 Runtime; instalação por usuário. O instalador planejado inclui o interpretador Python e bibliotecas empacotados.
- O aplicativo instalado abre em janela dedicada (WebView2), com servidor interno restrito a `127.0.0.1`. Não é um serviço remoto.
- Dados: `%LOCALAPPDATA%\FabricaDeFormulas\dados`. Faça backup com o programa fechado. Desinstalar não deve apagar essa pasta.
- O instalador não possui assinatura digital configurada. Confira a origem e o SHA-256 antes de executar.

### Executar sem compilar (desenvolvimento)

Python 3.10+ (3.11 recomendado), pip, internet para instalar dependências na primeira execução:

```powershell
# No Windows, na raiz:
.\ABRIR_FABRICA.bat
```

```bash
# Linux/macOS:
bash abrir_fabrica.sh
```

No Windows o modo fonte abre a janela desktop; Linux/macOS usam o navegador local. Para execução manual: `python -m pip install -r requirements.txt` e `python -m fabrica.server`. O modo desktop a partir do código no Windows exige `requirements-windows.txt` e `python desktop.py`.

## Recursos disponíveis

| Área | Funcionalidades |
| --- | --- |
| Descoberta | Famílias clássicas V2.1, avançadas V2.2, biblioteca esparsa V2.3; até 8 variáveis, 20 mil linhas |
| Simulador | Expressões restritas, composição por substituição e dimensões SI |
| Multimodal | Características mensuráveis de TXT/MD, imagens, WAV PCM, vídeos decodificáveis e grafos JSON |
| Pesquisa | Equivalência polinomial limitada, contraexemplos, descoberta dimensional, equações dinâmicas com derivadas fornecidas |
| Biblioteca | Registros em SQLite, exportação JSON, subexpressões de fórmulas validadas |
| Bancada | Relatórios de verificadores programáticos, não agentes LLM independentes |
| Modo aula | 15 desafios interativos com quatro etapas, execução real, variações, validação, relatório JSON e simulador de raio |
| Design | Temas violeta/dourado, claro/dourado e neon ciano, interface responsiva |

## Exemplo rápido

Na tela Descoberta, selecione o exemplo CSV e a estratégia desejada. O alvo é `y` (ou última coluna se vazio). O exemplo usa `y=2*x+1`. No simulador, informe `2*x+1`, variável `x` e linhas `[[3],[5]]`; os resultados esperados são 7 e 11. Para dados reais, inspecione as métricas e teste em exemplos externos; a validação empírica não constitui prova universal.

## Arquitetura e organização

```text
repositorio/
  index.html              # apresentação GitHub Pages
  instalacao.html         # instalação e acesso a Releases
  README.md               # documento principal
  VERSION                 # versão da distribuição
  assets/                 # identidade visual e página estática
  fabrica/                # motor atual, API local e interface
  PROGRAMA/               # motores legados e testes de CPU
  testes/                 # regressões dos motores atuais e distribuição
  docs/                   # manuais, arquitetura e histórico
  relatorios/             # evidências preservadas das rodadas
  instalador/             # PowerShell, Inno Setup e versão do executável
  .github/workflows/      # CI Windows, Release e Pages
  desktop.py              # inicializador Windows
  ABRIR_FABRICA.bat       # execução pelo fonte
  COMPILAR_WINDOWS.bat    # build local Windows
```

O ZIP de entrega inclui também `acervo_preservado/`, fora do repositório publicável: referências de terceiros e cópia histórica de integração. Esses materiais não são dependências do aplicativo atual e devem passar por revisão de direitos e privacidade antes de eventual publicação.

## Documentação

- [Manual de uso](docs/MANUAL.md)
- [Arquitetura e API](docs/ARQUITETURA.md)
- [Publicação no GitHub e instalador](docs/PUBLICACAO.md)
- [Testes e evidências](docs/VALIDACAO.md)
- [Privacidade e segurança](SECURITY.md)
- [Histórico de mudanças](CHANGELOG.md)
- [Referências científicas e atribuições](docs/REFERENCIAS.md)

## Histórico de testes e limites

Os relatórios históricos das versões V2.1–V2.3 registram 160.000 ciclos e 1.003.600 verificações automatizadas acumuladas, sem falhas nas respectivas baterias finais. Isso não comprova ausência de erros nem valida todo domínio matemático. Esta versão 2.4.2 reorganiza a distribuição e não representa uma nova rodada de 100 mil ciclos. Veja `relatorios/VALIDACAO_DISTRIBUICAO.txt` para os testes efetivamente executados nesta entrega. O build Windows e a verificação visual dependem da execução do workflow/ambiente Windows.

O motor atual usa bibliotecas finitas e busca limitada; não demonstra identidades gerais, não funde automaticamente todas as modalidades, não infere causalidade e não modifica autonomamente o código. Não é uma ferramenta de certificação científica ou de decisões de alto risco.

## Direitos e contribuições

Autoria do projeto: Douglas Corrêa Cavasso. Não foi escolhida uma licença de código aberto para o código autoral nesta distribuição; publicação no GitHub não equivale a conceder licença de reutilização. Dependências e materiais de terceiros mantêm suas respectivas licenças. Consulte [DIREITOS.md](DIREITOS.md) e contate o autor para questões de uso e contribuição.

## Primeiro contato e avaliação beta

O programa abre diretamente na tela Descoberta, pronto para trabalhar. No topo, clique **Como funciona** para acessar o guia de testes ou **Modo aula** para aprender conceitos matemáticos. Ambos são opcionais. **Voltar ao programa** retorna à última ferramenta sem apagar seus campos. Os 15 desafios explicam o propósito da fábrica em linguagem simples, mostram dados preparados, executam o motor local e permitem registrar sua aprovação/reprovação. O botão **Exportar relatório** gera JSON com os resultados e anotações. Consulte [Guia do beta tester](docs/BETA_TESTER.md). O modo guiado não modifica a biblioteca pessoal. O fluxo operacional segue disponível no menu. O workflow de Windows contém um teste adicional do ícone da janela e do primeiro cenário guiado. O binário continua condicionado a uma compilação bem-sucedida no Windows.
