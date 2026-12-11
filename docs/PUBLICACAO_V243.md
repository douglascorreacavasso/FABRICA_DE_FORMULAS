# Publicação — V2.4.3

**Bloqueada por determinação do autor até homologação nativa.** Consulte [HOMOLOGACAO.md](HOMOLOGACAO.md). Os workflows de compilação e homologação produzem evidências, mas não publicam Releases automaticamente. Pages só roda manualmente e se a variável de repositório `FF_HOMOLOGADO` for exatamente `2.4.3`; não a configure antes de aprovar todos os cenários.

## Histórico do procedimento anterior (não aplicar antes da aprovação)

# Publicação GitHub e instalação — V2.4.2

## Repositório

1. Faça backup da versão anterior e do histórico Git. Extraia o ZIP publicável em um diretório curto (ex.: `C:\Git\Formulas`). O `index.html`, `index.js`, `README.md`, `.github` e os três instaladores devem ficar **diretamente na raiz**. Não crie outra pasta interna `repositorio`.
2. O ZIP separado do acervo histórico deve permanecer fora da pasta Git. Não se trata de uma dependência do programa. Se estiver atualizando um repositório antigo, os arquivos antigos que não existem no novo ZIP devem ser removidos do diretório de trabalho (não apague `.git`). Revise as exclusões no GitHub Desktop. `core.longpaths=true` pode ajudar a remover entradas longas antigas, mas não é exigência para a nova árvore curta. Se um commit local anterior ainda estiver bloqueado, apenas copiar os novos arquivos por cima não reescreve o commit anterior.
3. No GitHub Desktop, adicione o repositório existente ou inicialize a pasta extraída. Inclua `.github`, `.gitignore`, `.gitattributes`, scripts e binários de instalação. Faça o commit, depois o push. Não publique dados pessoais, credenciais, bancos locais nem acervo externo sem verificar direitos.
4. Em GitHub → Settings → Pages, escolha GitHub Actions como fonte. O workflow `pages.yml` copia apenas páginas, assets, `index.js`, instaladores e SHA256 para o site. O download online já funciona quando essa página estiver publicada: não depende de uma Release inexistente.
5. Execute `Homologar instaladores multiplataforma` em Actions. Ele usa os três instaladores entregues, testa instalação, verificação, desinstalação e, em Windows/Linux, tenta validar a janela. Confira logs e resultados. A matriz cobre Windows x64, Ubuntu x64, macOS Intel e Apple Silicon; seu consumo de minutos depende do plano GitHub.
6. Execute `Compilar e testar instalador Windows` para produzir um setup pré-compilado via Inno Setup. Ao publicar a tag `v2.4.2`, o workflow Windows publica a Release somente se seu job de compilação/teste passar. A matriz multiplataforma é um workflow separado; confira seus resultados antes de anunciar suporte homologado. A página oferece o bootstrap online na raiz e o link de Releases separadamente.

## Instalação online

Os três arquivos são reais e incluem o código e os recursos de interface necessários. O instalador baixa dependências oficiais, verifica integridade do conteúdo e prepara o runtime. No Windows o executável online é PE x64, não é o aplicativo final; ele gera `FabricaDeFormulas.exe` na máquina. Linux/macOS produzem respectivamente o binário Linux e o bundle `.app` no destino. Não é necessário instalar compiladores manualmente para as plataformas e versões de Python com wheels disponíveis; `proxy-tools`, dependência Python pura, pode ser construída de seu pacote-fonte. Em caso de falta de wheels, a instalação deve falhar de maneira clara, não recorrer a compilação arbitrária de dependências nativas.

A instalação inicial exige internet, espaço livre e autorização quando necessário. Linux: Debian/Ubuntu x86_64 com `apt`, `sudo` e ambiente gráfico. macOS: Intel/Apple Silicon com sistema compatível com Python, wheels e WebKit, acesso a `sudo` se o Python oficial estiver ausente. Windows: 10/11 x64 (não ARM nativo). Não há assinatura comercial ou notarização; não contorne proteções do sistema. Os logs ficam no diretório de dados de cada plataforma.

## Arquivos e regeneração

- `instalador/gerar.py`: gera os três instaladores online com payload local; requer Go e Python no ambiente de desenvolvimento. `instalador/bootstrap/gerar_icone.py` gera o recurso COFF com Clang. O recurso ICO está incorporado no PE entregue.
- `instalador/transaction.py`: rotina compartilhada de troca verificada e rollback.
- `instalador/build.ps1`: empacotamento Windows convencional. Requer Inno Setup e Python no ambiente de desenvolvimento, não na máquina do usuário do setup pré-compilado.
- `SHA256SUMS.txt`: confira os instaladores antes da execução. Em Linux, `sha256sum -c SHA256SUMS.txt`; em macOS, `shasum -a 256 -c SHA256SUMS.txt`; em PowerShell, `Get-FileHash .\Instalar-Windows-x64.exe -Algorithm SHA256` e compare com o manifesto.
- `bash Instalar-Linux.sh --verify-payload`, `bash Instalar-macOS.command --verify-payload` e `Instalar-Windows-x64.exe --verify-payload`: apenas extraem/verificam o conteúdo; não instalam dependências.

### Fontes técnicas

- https://learn.microsoft.com/pt-br/microsoft-edge/webview2/concepts/distribution — detecção/instalação WebView2.
- https://www.pyinstaller.org/en/stable/ — compilação no sistema de destino.
- https://pywebview.flowrl.com/guide/installation — backends por plataforma.
- https://www.python.org/downloads/release/python-31317/ — hashes e distribuição Python oficial. Esta versão tem instaladores binários; foi sucedida por uma atualização de segurança sem instaladores binários da mesma série. Reavaliar runtime e versões antes de distribuição de produção.
- https://docs.github.com/en/actions/reference/runners/github-hosted-runners — matriz de runners.

## Estado da homologação

Veja `relatorios/VALIDACAO_V242.md`. A geração do bootstrap Windows, testes de fonte, verificação dos payloads, testes HTTP, navegador e Git foram executados no Linux. A instalação nativa completa depende dos ambientes alvo e da disponibilidade de dependências e não foi certificada nesta sessão.
