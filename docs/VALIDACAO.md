# Validação e reprodução

O relatório `../relatorios/VALIDACAO_DISTRIBUICAO.txt` descreve os testes desta reorganização. Os demais relatórios foram preservados da V2.3 original e versões anteriores. Não confunda resultados históricos com nova execução.

```bash
python -m unittest discover -s testes -v
cd PROGRAMA
python -m unittest test_motores_v28_1 -v
```

Para reproduzir a rodada matemática V2.3, execute na raiz `python -m fabrica.audit100 --cycles 45000 --seed 230100 --out reproducao1.json` e repita para 20.000/230101, 20.000/230102, 15.000/230103. Use arquivos de saída diferentes dos relatórios originais. CPU: `OPENBLAS_NUM_THREADS=1` pode evitar paralelismo excessivo. Os testes não são agentes LLM nem garantem ausência de falhas.

Windows: o workflow inclui smoke test do EXE empacotado e instalado e instalação/desinstalação silenciosa. Isso não substitui uma revisão visual e funcional em Windows real; CUDA e integração Nerael permanecem pendentes.
