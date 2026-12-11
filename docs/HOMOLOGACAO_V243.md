# Protocolo obrigatório de homologação — V2.4.3

**Estado: bloqueado.** Douglas Corrêa Cavasso. Não tratar este pacote como release final.

## Incidentes reais V2.4.2

- `test_paginas`: `Path.read_text()` usa codificação padrão do Windows; HTML UTF-8 vira mojibake. Correção: encoding explícito e regressão que simula CP1252.
- `python-setup.exe ()`: código de saída não registrado. Não é possível determinar o motivo real da falha de instalação do Python a partir do log fornecido. Correção: ProcessStartInfo/Process, handle, espera limitada, código numérico, logs nativos e teste do runtime de verdade. Se reinicialização requerida, só prosseguir se o runtime funcionar.

## Recuperação

1. Detectar sistema/arquitetura, sessão gráfica, espaço, instância ativa, versões existentes do Python. O Python precisa ser 64 bits, 3.11–3.14, com SSL, SQLite, venv e ensurepip.
2. Windows: procurar runtimes no perfil e registro; se não houver uma combinação funcional, baixar Python 3.13.17 ou 3.14.11 dos endereços oficiais, validar SHA-256, instalar em pasta própria, testar. WebView2: verificar registro; tentar bootstrapper, depois standalone x64, ambos com assinatura Microsoft válida.
3. macOS: procurar runtimes instalados; tentar pacotes oficiais universal2 3.13.17 / 3.14.11, verificar SHA-256 e assinatura. Linux: apt (Debian/Ubuntu) com alternativas libasound; dnf (Fedora, rota experimental); selecionar Python existente. Não modifica PATH global. Linux ARM, Windows 32-bit/ARM64 nativo e outras distribuições não homologados.
4. Resolver versões de bibliotecas no PyPI oficial dentro dos intervalos do requirements. Cada rota recebe venv independente; nova resolução sem cache se a primeira falhar. Dependências nativas via wheels; proxy-tools é a exceção de código Python puro. Não instala pacotes arbitrários, não desativa TLS, SmartScreen ou Gatekeeper.
5. Executar pip check, imports, regressões, empacotamento, teste de cálculo/SQLite e teste de janela real. Se uma rota falhar, registrar e tentar próxima; nunca ignorar falhas. A janela deve abrir no modo operacional e permitir o primeiro teste guiado, sem aula obrigatória.
6. Instalar em área temporária, verificar novamente o pacote e a janela no destino. Restaurar versão anterior se a verificação falhar. Os dados ficam separados. Falhas de integridade não são contornadas; rede indisponível, falta de permissões, reinício obrigatório e falta de espaço podem requerer intervenção.
7. Logs: Windows `%LOCALAPPDATA%\FabricaDeFormulas\install.log`, `build-detail.log` e `python-*.log`; Linux `~/.local/share/FabricaDeFormulas/` ou XDG_DATA_HOME; macOS `~/Library/Application Support/FabricaDeFormulas/`. Enviar logs após remover dados pessoais desnecessários.

## Matriz de aceite nativa (todas pendentes)

| Cenário | Evidência exigida |
|---|---|
| Windows 10/11 x64 limpo, sem Python e WebView2 | instalar pelo EXE, código 0, janela, ícone na barra de tarefas, 15 desafios, verificar, reiniciar, desinstalar |
| Windows com Python 3.11/3.12/3.13/3.14 e versões conflitantes | seleção, resolução e logs; Python do usuário não alterado |
| Windows com caminhos longos, espaços, acentos, usuário sem admin | instalar e executar sem erro ou identificar restrição real |
| Ubuntu 24.04 / Debian 13 x64, Python limpo | preparar deps, compilar, testar Qt, atalho, 15 desafios |
| Fedora x64 | validar rota dnf em máquina própria |
| macOS Intel e Apple Silicon | verificar pacote, janela Cocoa/WebKit, ícone, 15 desafios |
| Rede intermitente, proxy corporativo, DNS/TLS, cache corrompido, disco cheio | retentar quando seguro, bloquear integridade inválida, mensagens e logs |
| Atualização interrompida, instalação anterior em uso, reinício, desinstalação | preservar banco pessoal, restaurar versão anterior, testar abertura |

Executar workflow **Homologar instaladores multiplataforma**. Windows-2025 tenta runtime privado mesmo quando há Python preinstalado. Runners não equivalem a computadores totalmente limpos; complementar manualmente as condições acima. O workflow de build Windows produz instalador Inno Setup como artefato de CI; nenhum instalador operacional pré-compilado aprovado está nesta candidata. A compilação no computador de destino ainda é um risco; o objetivo para release é distribuir os bundles pré-compilados e homologados por plataforma, reduzindo a necessidade do Python no computador do usuário.

Somente depois da aprovação explícita do responsável configurar `FF_HOMOLOGADO=2.4.3` e publicar manualmente. Não declarar ausência universal de defeitos.

## Referências técnicas
- https://www.python.org/downloads/release/python-31317/
- https://www.python.org/downloads/release/python-31411/
- https://docs.python.org/3/using/windows.html
- https://learn.microsoft.com/microsoft-edge/webview2/concepts/distribution
- https://learn.microsoft.com/powershell/module/microsoft.powershell.management/start-process
- https://pyinstaller.org/en/stable/
