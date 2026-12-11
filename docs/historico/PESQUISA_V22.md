# Pesquisa e integração V2.2 — 11/12/2026

Implementação própria, sem copiar nem instalar os motores externos abaixo. Mantém os candidatos legados e acrescenta busca limitada de composição e parâmetros.

| Fonte | Técnica estudada | Implementação / limite |
|---|---|---|
| https://github.com/astroautomata/PySR e https://pysr.ai/dev/options | Complexidade, operadores restritos | AST restrita e seleção por complexidade já existentes, ampliadas com composição. Sem motor genético Julia. |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC7159912/ | AI Feynman: simetrias, separabilidade, composição | Combinações de funções e seleção esparsa de componentes; não implementa recursão completa ou redes neurais do AI Feynman. |
| https://cavalab.org/srbench/ | Avaliação padronizada | Comparação local V2.1/V2.2 com mesmos dados e semente, oráculo em pontos novos para 500 buscas. Não executado o benchmark oficial. |
| https://nasa.github.io/bingo/_apidocs/bingo.symbolic_regression.html | Ajuste linear de parâmetros | Mínimos quadrados e ajuste de frequência/taxa por busca de grade e minimização escalar SciPy. |
| https://link.springer.com/article/10.1007/s10710-019-09371-3 | Estimação não linear de parâmetros | Ajuste limitado de um parâmetro não linear; não uma implementação integral do Operon. |
| https://doi.org/10.1098/rsta.2024.0594 | Detecção de duplicatas de árvores e cache | Referência futura; cache de árvores não implementado nesta leva. |
| https://www.nature.com/articles/s41598-023-28328-2 | Conhecimento de domínio e restrições | Validador dimensional SI independente, com expoentes racionais. Não aplica restrições dimensionais automaticamente durante regressão. |
| https://link.springer.com/article/10.1007/s11831-026-10681-w | Diversidade, busca multiobjetivo e controle de sobreajuste | Diversidade de termos, seleção por desempenho e complexidade; não implementado algoritmo Pareto completo. |

As fontes são referências técnicas, não garantias de desempenho. O método usa um vocabulário limitado, até oito variáveis, no máximo cinco termos escolhidos na etapa esparsa, e busca parametrizada univariada limitada. Não é descoberta simbólica irrestrita nem prova formal.
