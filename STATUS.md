<!-- PLANO-MELHORIAS-2026-12-21 -->
# STATUS — Fábrica de Fórmulas

**Status oficial:** ATIVO (uma das 4 fábricas — evolui separada)
**Atualizado em:** 21/12/2026 (plano de melhorias consolidado)

**Prioridade no plano:** Etapa 4

## Checklist (lista fechada — sem feature nova no meio)

- [ ] Fechar o ciclo interno: extrair → criar → editar → melhorar → identificar
- [ ] Versionar o payload de saída (campo `versao_payload`) para não quebrar as outras fábricas sem aviso
- [ ] Criar 1 caso de teste dourado (entrada fixa → saída esperada)
- [ ] Grafo: cópia de segurança antes de qualquer migração; não reescrever o modelo à força
- [ ] Integrador das 4 fábricas fica para DEPOIS — não iniciar agora

## Por quê

Unificar antes de cada fábrica estar sólida só espalha bug; o grafo é aprendizado que vai pro Nerael.

<!-- EXECUCAO-2026-12-21 -->
## Execução 21/12/2026

- Varredura estática (compilação Python + sintaxe JS): 0 arquivos quebrados. Nenhum código alterado.
- FEITO 22/12: caso dourado com `versao_payload` — testes/test_dourado.py + testes/dourado/formulas_v1.json: 7 famílias em discover(), números arredondados a 6 casas. Determinístico (3 sementes). Gerado no Linux: se falhar no 1º teste no Windows por diferença de plataforma, regere com `set DOURADO_REGERAR=1`.

---
Plano mestre: `DOCUMENTA-O-BASE/PLANO-MELHORIAS-2026-12.md`
