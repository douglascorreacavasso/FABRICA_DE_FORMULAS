# Fábrica de Fórmulas – candidato CAIN R24 (aritmética pura)
Base instalada R22 = integração simbólica R19, revalidada pelo EXE real com SHA 2d7d8a0780f498a3c8ae6f9ec014472326df50726438253150d4c2adfceec869. Fonte candidata sobre 2623e2ffc30bb2abe7532f9fe6593ff392a12be0 na mesma branch do PR1. Sem alteração da versão instalada.

## Contrato
- Mantém 4 inteiros 1–99, alvo inteiro de magnitude <=100000, operadores + − × ÷, reutilização de cada entrada uma vez.
- R19 vem primeiro. Só invoca R24 após abstenção real ou opção manual de variações no painel existente. O R24 planner autêntico planeja as cinco estruturas binárias de quatro folhas, com replay independente e orçamento 300; usa 46 transições neste ensaio. Cada estrutura é percorrida por receptor Fraction limitado a permutações e 4^3 operadores, total máximo 7680 avaliações aritméticas.
- Cada expressão precisa usar precisamente as quatro entradas e coincidir com o alvo em Fraction independente e avaliação numérica nativa. Canonização de + e × elimina rearranjos comutativos/associativos; outras equivalências algébricas podem permanecer. Não é descoberta de lei ou algoritmo matemático inédito.
- Se primeiro método resolve e opção manual desligada, nenhuma memória R24 é criada. Em abstenção, somente nova fórmula verificada pode ser retornada. Sem promoção automática ou escrita na biblioteca nativa.
- Memória isolada por projeto em cain_r24/formulas/hash/experiencia.sqlite; grafo R17 autêntico e MLP v2 com 8 descritores anteriores ao ensaio: quatro valores, alvo, tipo de árvore, duplicações, exclusões. Rótulo objetivo = existência de estrutura distinta e verificável em busca limitada. Recibos reproduzidos antes de consulta, ranking anterior consultivo, sem pontuação de produção. Sem pulses 3D. Treino guardado só com evidência suficiente; ensaio 10 registros/2 ciclos cold-start, nenhum treino prometido. Memória R19 já existente preservada separadamente.

## Validação
- 7/7 grupos locais incluindo HTTP real, 33/33 hashes CAIN, entrada inválida, fallback, opt-in, reinício/dedup, isolamento, adulteração, controles impossíveis. Fechamento dos pipes do cliente R19 corrigido após ResourceWarning na primeira QA; reexecução sem avisos.
- [1,2,3,4] alvo 24: alternativas verificadas novas em relação à expressão R19, por exemplo (1+3)*(2+4)=24. [3,3,8,8] alvo 24: se R19 já produziu 8/(3−8/3), R24 não encontrou nova estrutura e abstém.
- Holdout civil 8 casos fixos (6 solucionáveis, 2 impossíveis), comparador independente DP por subconjuntos. R19 8/8, R24 com receptor 8/8, DP 8/8. Logo NÃO há ganho comprovado de qualidade/precisão. R24 fica opcional para diversidade estrutural ou fallback, nunca substitui o original. Contadores de transições CAIN e avaliações aritméticas são distintos, não alegar aceleração.
- CI específica de aritmética pura. Scripts futuros de empacotamento incluem cain24, sem build ou homologação executável nesta etapa. Fonte apenas. Sem loteria, finanças, predição, corpus ou dados reais.

