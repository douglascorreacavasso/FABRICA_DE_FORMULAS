# Protocolo de aceite V2.4.4

Status: código de distribuição revisado; **release não homologada**. A matriz automática não foi executada nesta sessão.

1. Construir no próprio sistema de destino via workflow `distribuicao.yml`. O aplicativo é pré-compilado; nenhuma instalação pública deve invocar pip, instalar Python ou compilar código. Os bootstraps históricos não são a rota de distribuição.
2. Verificar testes do código, importações, cálculo, recursos, SQLite, janela real e 15 desafios no programa instalado. Linux/macOS: verificar atualização e preservação dos dados ao desinstalar. Windows: validar o instalador Inno e o executável instalado, incluindo janela e propriedades do ícone. Os runners Windows são Server, não equivalem a Windows 10/11 limpos.
3. O job gate exige cinco artefatos com evidência do mesmo commit, versão e SHA-256. Falha, ausência ou alteração de um artefato impede a liberação. A tag de release precisa corresponder ao arquivo VERSION.
4. Antes de aprovar publicação, complementar CI com Windows 10/11 x64 sem Python/WebView2, Ubuntu limpo com sessão gráfica e macOS Intel/Apple Silicon reais. Testar permissões, atualizações, assinatura/Gatekeeper, rede, reinício, ícones, banco preservado, interrupção do instalador. Fedora, Debian, Windows ARM64 e outras combinações não são certificadas por esta matriz. A CI não substitui esses testes de aceite.
5. Configure o ambiente `release` com revisores obrigatórios, e `FF_RELEASE_APPROVED_SHA` com o SHA de commit aprovado após testes de aceite. Não contorne os requisitos de integridade ou proteções do sistema. A ausência de certificado de assinatura/notarização é um impedimento para distribuição irrestrita em ambientes com políticas estritas.

Referências: https://pyinstaller.org/en/stable/ ; https://docs.github.com/en/actions/reference/runners/github-hosted-runners ; https://learn.microsoft.com/microsoft-edge/webview2/concepts/distribution .
