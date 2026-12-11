# Arquitetura técnica

## Fluxo

Entradas CSV ou características extraídas → biblioteca de candidatos → ajuste → seleção → avaliação independente → registro SQLite → consulta/exportação. A camada HTTP local fornece interface HTML e JSON. A camada desktop usa WebView2 para mostrar o mesmo aplicativo em uma janela, sem depender de navegador externo no modo normal. O processo HTTP é encerrado ao sair da janela.

| Módulo | Responsabilidade |
| --- | --- |
| `fabrica/engine.py` | validação de expressões AST, avaliação NumPy, descoberta clássica/avançada |
| `fabrica/composition.py` | composição, dimensões |
| `fabrica/research23.py` | busca esparsa, Pareto, equivalência, contraexemplos, dinâmica |
| `fabrica/inputs.py` | CSV e extração multimodal |
| `fabrica/storage.py` | persistência SQLite, catálogo e referências |
| `fabrica/server.py` | HTTP loopback, rotas e validação de Host/Origin |
| `fabrica/index.html` | interface operacional, temas e modo aula |
| `desktop.py` | janela Windows, ciclo de vida e smoke test |
| `fabrica/audit*.py` | baterias reproduzíveis de verificadores |
| `PROGRAMA/` | motores de pesquisa legados; não são executados pelo desktop atual |

## API local

A interface usa JSON. POST exige `Content-Type: application/json`; respostas com erros retornam objeto `erro`. Não há autenticação multiusuário; mantenha o serviço em loopback. Os endpoints são internos, sem compromisso de estabilidade externa.

| Método e rota | Campos básicos |
| --- | --- |
| GET `/` | interface local |
| GET `/favicon.ico`, `/icone.png` | ícone |
| GET `/api/library` | lista recente |
| GET `/api/concepts` | subexpressões registradas |
| GET `/api/audit` | relatório empacotado |
| POST `/api/discover` | csv, target, strategy, seed; units e target_units opcionais |
| POST `/api/evaluate` | expr, names, rows |
| POST `/api/compose` | expr, names, replacements |
| POST `/api/dimensions` | expr, names, units |
| POST `/api/equivalence` | a, b, names |
| POST `/api/challenge` | expr, names, rows, expected |
| POST `/api/dynamics` | t, X, dX, names |
| POST `/api/features` | name, data (Base64) |

Exemplo: `POST /api/evaluate` com `{"expr":"2*x+1","names":["x"],"rows":[[3]]}` retorna `{"resultados":[7.0]}`.

## Dados e empacotamento

Tabelas `formulas`, `concepts`, `formula_concepts`. O identificador de fórmula é SHA-256 do JSON canônico; não implica equivalência matemática. `FABRICA_DATA_DIR` permite selecionar uma pasta de dados alternativa antes de iniciar. A versão empacotada separa os arquivos instalados dos dados. O relatório é lido de `relatorios/RELATORIO_CICLOS.json` com fallback histórico. O pacote Windows inclui interface, ícones, bibliotecas Python e relatório; o acervo de pesquisa e os testes permanecem no repositório/arquivo de preservação, não no instalador.

## Integrações futuras

O contrato de exportação e o banco independente são a base para integração futura com Nerael. Ainda não há API de sincronização versionada, importação direta do grafo, composição autônoma a partir da memória ou modificação autônoma dos motores. Evite conectar diretamente as tabelas do Nerael sem uma camada de validação e migração.
