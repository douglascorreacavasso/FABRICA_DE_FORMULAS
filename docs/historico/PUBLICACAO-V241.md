# Publicação no GitHub e geração do instalador

## 1. Raiz do repositório

Extraia o ZIP. Abra `repositorio/` como raiz do projeto; envie seu conteúdo, incluindo a pasta oculta `.github`, e não a pasta `acervo_preservado/`. O acervo é uma cópia de segurança local com referências externas e fontes antigas. Revise o e-mail público, os direitos de distribuição e os arquivos antes de publicar. Não envie bancos locais, segredos, `.venv`, `dist`, `build` ou instaladores no histórico Git.

No GitHub Desktop: File > Add local repository (ou Create a New Repository usando a pasta como raiz), revise arquivos, crie commit, clique Publish repository. Escolha visibilidade conforme intenção. O nome do repositório pode ser escolhido livremente; o workflow Pages injeta o endereço real.

## 2. Criar o instalador automaticamente

1. Abra a aba Actions do repositório. Habilite Actions, se necessário.
2. Selecione **Compilar e testar instalador Windows** e Run workflow. O runner Windows usa Python 3.11, PyInstaller e Inno Setup.
3. O workflow executa testes do motor atual, compila o executável, faz smoke test, cria Setup, instala silenciosamente em uma pasta temporária do runner, repete o smoke test e desinstala.
4. Se a execução passar, baixe o artefato `FabricaDeFormulas-Windows-x64`. Extraia o ZIP de artefatos; o instalador e o SHA-256 estão em `release/`. Se falhar, revise o log; nenhum instalador deve ser considerado homologado.
5. Para publicar automaticamente: crie e envie a tag `v2.4.1` correspondente ao arquivo `VERSION`:

```bash
git tag v2.4.1
git push origin v2.4.1
```

A tag aciona novamente a compilação; o job de publicação depende do sucesso dos testes e usa `gh release create`. Em caso de Release/tag preexistente, ajuste a versão ou publique manualmente os artefatos validados. Não sobrescreva silenciosamente versões já distribuídas.

## 3. Publicar o site

Em Settings > Pages, selecione Source: GitHub Actions. Execute **Publicar página do projeto**. O workflow publica apenas `index.html`, `instalacao.html` e `assets/`, e ajusta o endereço de Releases ao repositório real. A página não executa os motores e não expõe dados locais. Consulte o endereço em Settings > Pages. O botão Releases direciona à versão publicada mais recente, onde o visitante baixa o Setup.

## 4. Compilar no computador Windows

Instale Python 3.11 x64 e Inno Setup 6.3 ou superior. Use PowerShell na raiz:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File instalador\build.ps1
```

Alternativamente execute `COMPILAR_WINDOWS.bat` após garantir que `python` aponta à versão x64 desejada. O script instala dependências, roda testes, compila a pasta `dist/FabricaDeFormulas` com PyInstaller e monta `release/FabricaDeFormulas-Setup-x64.exe`. O build manual não instala nem desinstala uma cópia de teste automaticamente; a opção `-TestInstaller` é reservada a uma VM/runner descartável para não alterar instalações existentes.

## 5. Homologação antes de distribuir

Em Windows limpo, confira inicialização, iconografia no menu Iniciar, redimensionamento, temas, cálculo e descoberta, importação de mídia, biblioteca, exportação, persistência após reiniciar, atualização e desinstalação preservando a base. Verifique o WebView2 Runtime (Windows 10/11). O instalador não inclui nem instala WebView2 e não tem assinatura Authenticode configurada. Se desejar publicar amplamente, considere assinatura e registre o hash SHA-256. Verifique licenças de dependências empacotadas e preserve avisos.

## 6. Versionamento

Atualize `VERSION`, `fabrica/__init__.py`, textos da interface, `instalador/FabricaDeFormulas.iss`, `instalador/versao.txt`, `CHANGELOG.md` e páginas. O nome do asset é estável para facilitar a localização. O build Windows foi configurado nesta entrega, mas não executado no ambiente Linux. A homologação real depende do workflow.

## 7. Teste adicional da janela Windows (V2.4.1)

O workflow Windows utiliza `-TestInstaller -TestUI`. Após instalar em diretório temporário, inicia a janela nativa, verifica a presença do ícone e as propriedades ShowIcon/ShowInTaskbar, carrega os 15 desafios, executa o primeiro cálculo guiado e fecha. A publicação é bloqueada em caso de falha ou timeout (90 segundos). A prova gerada será `smoke-ui-windows.txt`. A presença visual correta na barra de tarefas e a interação real do usuário ainda devem ser conferidas manualmente no Windows; consulte `BETA_TESTER.md`. Referências: https://learn.microsoft.com/pt-br/windows/win32/shell/appids , https://pywebview.flowrl.com/api/ e https://jrsoftware.org/inno-setup/documentation/topic_iconssection.htm .
