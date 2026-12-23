# Fábrica de Fórmulas — rodada candidata de seleção e ESFINGE

Data: 23/12/2026. Base: `7d87b83fe8417f2082770b63c8e1db1666167169`. Nenhuma alteração na main, no Nerael ou na biblioteca de produção. A arquitetura existente é preservada.

## Corrigido

O seletor anterior ordenava acerto percentual, depois complexidade, depois MAE; sob uma tolerância permissiva, as famílias com 100% de acerto pareciam empatadas, embora a diferença no erro fosse grande. Agora a seleção mantém grupos de entradas distintas e compara acerto, erro absoluto médio por grupo e parcimônia. A penalidade heurística de complexidade usa a quantidade de grupos de validação, `0.30 * log(max(2,n))/n * complexidadeAST`, adicionada ao log do MAE normalizado pelo treino, com piso numérico relativo de 1e-12. Modelos até log(1,10) da melhor pontuação são desempate de parcimônia. É uma heurística de engenharia, não BIC ou confiança estatística calibrada. O holdout final não participa da seleção. Se um polinômio reduzido fica linear/cúbico, a família é nomeada de acordo.

O ESFINGE real, versão 0.1.0, de [MOTRIZ no commit b7d5206](https://github.com/douglascorreacavasso/MOTRIZ-Fabrica-de-Motores/blob/b7d5206a0f1d61c960220101b72b2efe4ba90fc2/motores/esfinge/0.1.0/motor.py) está integrado ao motor da Fábrica (mesmo autor; direitos preservados). A lógica original de divergência máxima foi ampliada para comparar as expressões efetivamente congeladas pela Fábrica, incluindo cosseno, que o ESFINGE anterior não gerava. O usuário só fornece pontos que podem ser medidos fora do domínio. O motor propõe um ponto, não faz medição automaticamente nem dispara ações físicas. O desempate com uma nova medição é seleção, continua candidato; nova prova externa em pelo menos três pontos distintos, separados do desempate, pode validar empiricamente apenas o intervalo testado. Não se assume extrapolação universal.

## Provas medidas

| Cenário | Baseline, MAE holdout | Candidato, MAE holdout | Família |
|---|---:|---:|---|
| Queda (30 pontos, seed 42) | 0,0173786064 | 0,0000027274 | cosseno → quadrática |
| Viga | 0,0002574047 | 0,0002574047 | lei cúbica com parcimônia |
| Força | 0,0000014363 | 0,0000014363 | linear |
| Plástico do quadrado | 1,776e-15 | 1,480e-16 | linear efetiva |

Todos os dados originais foram mantidos privados. Os valores resumidos são resultados técnicos, não incluem a árvore, o acervo ou os CSVs. Queda: 20/20 sementes escolheram cosseno no baseline; 20/20 escolheram quadrática na candidata. Mediana do MAE de holdout 0,0211753774 → 0,0000024652, pior MAE 0,0394039341 → 0,0000038176.

O ajuste da queda discreta do simulador IMPACTO foi 4,9033201425·t² + 0,1838790212·t + 0,0017010094. A lei ideal contínua de gravidade g≈9,8, partindo do repouso, é 4,9·t²; os termos extras são consequência do esquema temporal discreto/instante de saída e não devem ser confundidos com a lei ideal. O teste sintético puro de 4,9·t² recupera a quadrática exata em precisão numérica.

Entre os pontos possíveis 1,45; 1,9333; 2,9 s, ESFINGE escolheu 2,9 s. Medição nova no IMPACTO auditado: 41,7719, erro da quadrática 0,000027431, erro do cosseno 20,3290759. O desempate manteve candidata. Prova posterior em três pontos diferentes (1,2; 1,8; 2,4 s): baseline 0/3, MAE 4,333101954; candidata 3/3, MAE 0,00000932322. Isso é validação **simulada**, independente por amostra, não experimento físico nem garantia de extrapolação.

## Uso e limites

Na tela Descoberta, abra a seção ESFINGE; use famílias clássicas/composição, informe pontos possíveis em JSON e, opcionalmente, tolerâncias. A saída exibe a próxima medição, a divergência e o estado candidato de extrapolação. A biblioteca esparsa dimensional não usa esse seletor; API recusa parâmetros extras nessa estratégia. As novas funções programáticas `desempatar` e `provar_extrapolacao` são explícitas e não persistem resultados. Não há botão de execução física.

`python -m unittest discover -s testes -p 'test_esfinge_*.py' -v`: 21/21 testes (16 de matemática/segurança/divisão e 5 de API real em harness, banco de aprendizado mockado). Python e JS inline verificados sintaticamente. Nenhuma captura de interface nativa ou homologação Windows/macOS foi realizada nesta rodada. A matriz completa histórica/CI e o teste visual permanecem pendentes. Essa é uma branch candidata de código-fonte, não distribuição.
