# Evidências locais V2.4.4

- 48/48 testes Python (incluindo 5 novos testes de gate e instalador POSIX).
- 22/22 testes legados.
- 100.000 ciclos de navegação e seleção: 800.000 verificações.
- 100.000 ciclos do gate JavaScript: 400.000 verificações.
- Smoke test real do desktop em modo headless: servidor, matemática, recursos, SQLite.
- Chromium: 15/15 desafios reais, fluxo operacional direto, modos opcionais, retorno com dados, responsividade, temas, exportação. Transporte de teste via ponte Python para API local real; não é janela nativa WebView2/Qt/Cocoa.
- O script de instalação POSIX foi executado em Linux com executável de teste instrumentado: integridade, primeira instalação, atualização, falha após substituição, rollback e preservação de dados. Não equivale a instalar o aplicativo empacotado.
- Não foi possível instalar PyInstaller/pywebview/Qt no ambiente (DNS de pypi.org indisponível). Não há Windows, macOS, Wine, nem PowerShell nesta sessão. Não foram compilados os binários operacionais. Matriz CI não executada, assinatura/notarização e teste em computadores reais não realizados.
- Não foi feita publicação ou alteração no GitHub.
