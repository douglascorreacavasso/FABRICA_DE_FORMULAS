# V2.4.3 — relatório de correção e validação parcial

**Status: candidata, NÃO HOMOLOGADA para distribuição pública.**

| Bateria executada nesta sessão | Resultado |
|---|---|
| Testes atuais em Linux | 43/43 |
| Testes dos motores legados | 22/22 |
| Injeção de falhas no seletor real | 100.000 ciclos; 400.000 verificações |
| Transações de arquivo reais (falhas antes e depois de trocar) | 500; 1.500 verificações |
| Navegação e roteamento de SO em JS | 100.000 ciclos; 800.000 verificações |
| Smoke test do código desktop (HTTP, ícone, cálculo e SQLite; não janela nativa) | Aprovado |
| Bootstrap PE x64 | Compilado em Go; extração testada usando a mesma fonte compilada para Linux |
| Payload Linux/macOS | SHA-256 e extração testados no Linux |
| Instalador final e janela nativa Windows/macOS/Linux | Pendente |

Resultados brutos: `TESTES_V243.txt`, `LEGADO_V243.txt`, `RECOVERY_100K_V243.json`, `NAVEGACAO_100K_V243.json`, `GERACAO_V243.txt`, `SMOKE_V243.txt`.

A bateria de recuperação injeta erros, não baixa/instala Python 100 mil vezes. 33.906 cenários sintéticos não tinham rota viável: corretamente retornaram falha, sem declarar instalação bem-sucedida. 66.094 encontraram uma rota viável. Nenhuma asserção falhou. Os testes legados e o motor foram mantidos. A tentativa de obter PyInstaller pelo pip neste ambiente não encontrou distribuição disponível; não foi possível compilar o aplicativo nativo Linux. PowerShell e Wine não estão disponíveis. Nenhum teste de execução Windows/macOS foi realizado. A nova interface não foi alterada nesta etapa; os testes JS validam seu estado e o smoke test valida a API, não renderização visual.

Os dois incidentes informados pelo autor foram corrigidos no código: UTF-8 explícito e processo com handle/código numérico. A causa exata do erro original do instalador Python permanece desconhecida. A correção ainda depende de reprodução em Windows. Os workflows de homologação são preparados, não executados. A publicação automática de Releases foi removida e Pages requer aprovação manual explícita. Consulte `docs/HOMOLOGACAO.md`.
