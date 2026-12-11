# Fábrica de Fórmulas V2.3
Execute ABRIR_FABRICA.bat (Windows) ou abrir_fabrica.sh (Linux/macOS). Python 3.10+ e dependências existentes. Primeira instalação pode precisar de internet. Servidor local 127.0.0.1.

## Novidades
- Descoberta: seletor biblioteca esparsa e Pareto V2.3. A V2.2 continua padrão, V2.1 disponível.
- Pesquisa V2.3: equivalência formal limitada, contraexemplos externos, descoberta dimensional usando CSV da tela Descoberta, equações dinâmicas com derivadas fornecidas e catálogo de subexpressões.
- Banco SQLite: migração aditiva de tabelas de conceitos e vínculos; registros históricos permanecem. Subexpressões só indexadas ao salvar fórmulas empiricamente validadas; não há reutilização automática ou prova universal.
- Correção de comparação numérica para erro/tolerância que transbordam. Expressões polinomiais usam constantes racionais exatas e orçamento limitado.
- Busca esparsa normalizada sobre biblioteca finita; separação treino/seleção/teste; não lê teste ao selecionar. Não é descoberta irrestrita, nem certificação física. Coeficientes adimensionais no modo dimensional. Sem conversão de unidades.

## Evidências
RELATORIO_CICLOS.json: 100000 ciclos, 521000 participações; 0 falhas finais. Lote 1 atingiu limite de execução; contabilizados apenas 45000 ciclos do checkpoint. Lotes 2-4 20000,20000,15000 com sementes independentes. PILOTO_V23_FALHA01.json: ausência de razões na biblioteca; corrigida. PILOTO_V23.json: 1000 ciclos depois da correção. Não são agentes LLM e não há alterações autônomas de código por ciclo. Os 100000 ciclos testam 5 verificadores em todos os ciclos e os demais periodicamente. Logs preservados. Relatórios V2.1/V2.2 preservados.

Reprodução: python -m fabrica.audit100 --cycles 45000 --seed 230100 --out reproducao1.json; repetir com 20000/230101, 20000/230102, 15000/230103. Recomenda-se OPENBLAS_NUM_THREADS=1 para CPU. Não sobrescrever relatórios originais. Python -m unittest discover -s testes -v; em PROGRAMA, python -m unittest test_motores_v28_1 -v.

Testes: 27 atuais e 22 legados passaram. 11 requisições HTTP passaram, sintaxe JS verificada. Comparação V2.2/V2.3 em 3 problemas direcionados: 0/3 vs 3/3. Sem homologação visual do navegador, Windows real, CUDA, integração Nerael ou GitHub. Não é prova de ausência de defeitos. Robustez a ruído, integração de trajetórias, busca evolutiva geral, fusão multimodal automática, inferência dimensional de coeficientes e reutilização automática de conceitos são pendentes.
