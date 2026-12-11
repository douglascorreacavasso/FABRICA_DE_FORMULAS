# 6 – fabricas de formulas

*Pasta criada pelo Claude em 13/11/2026. Texto do Douglas copiado do documento "LISTA DESENVOLVER DOMINGO" (v5) sem mudar palavras; o resto é organização e sugestão.*

**Estado:** já existe (desenho atual abaixo)

## Regras
- Vale o processo geral: ver `00 - LEIA-ME.md` na pasta de cima.

## Desenho atual (o que existe hoje)

### Local: `C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\FABRICA_REGRAS_V1\MOTORES_MCR_V28\motores_v28_1`
(não foi movido; só inventariado)

- Total (sem .venv, node_modules, backups): 25 arquivos, 2.0 MB
- Tipos: .py 10, .json 9, .txt 6

| Item | Tipo | O que diz o próprio arquivo |
| --- | --- | --- |
| `RESULTADOS/` | pasta (15 arq.) |  |
| `estresse_10mil.py` | arquivo | 10 mil casos inéditos por programa, com oráculo (Claude, 11/11/2026). |
| `estresse_governanca.py` | arquivo | 10 mil ataques de governança (famílias da auditoria V28.1 da outra IA) contra os motores V28.2 do Claude. |
| `estresse_meta.py` | arquivo | 10 mil tarefas em sequência para o motor de metacognição (Claude, 11/11/2026). |
| `mcr_melhorias.py` | arquivo | MCR-META 3.1 — melhorias sobre o MCR-META V3 de outra IA (Claude, 11/11/2026). O original fica intocado em original_mcr. |
| `meta.py` | arquivo | MMC-28.1 — Motor de Metacognição (Claude, 11/11/2026). O 4º motor: aprende COMO os outros três devem aprender. |
| `mfo.py` | arquivo | MFO-28.1 — Motor de Fórmulas (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `mrc.py` | arquivo | MRC-28.1 — Motor de Receitas (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `mre.py` | arquivo | MRE-28.1 — Motor de Regras (Claude, 11/11/2026; parte do protótipo V28 de outra IA, ampliado). |
| `test_motores_v28_1.py` | arquivo | Os 16 testes do protótipo V28 portados para a V28.1 (mesmo comportamento) + testes das partes novas. |
| `teste_cuda.py` | arquivo | Versão CUDA: 10 mil comparações GPU (float32) x CPU (float64) da correlação por janela do MCR, e medida de velocidade. |

### Local: `C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\FORMULAS_HUMANAS_V1`
(não foi movido; só inventariado)

- Total (sem .venv, node_modules, backups): 18 arquivos, 1.7 MB
- Tipos: .py 16, .json 1, .html 1

| Item | Tipo | O que diz o próprio arquivo |
| --- | --- | --- |
| `atualizar_fontes_no_A.py` | arquivo | Atualiza no Nerael A (linha 304) as cópias embutidas das bibliotecas: _FH_FONTE (formulas_humanas_v1.py) e _RC_FONTE (receitas_v1.py). |
| `depois_304_formulas.py` | arquivo | RACIOCINADOR EXECUTOR LÓGICO POR MESA (pedido do Douglas: 29/10 04h20 "um programa de raciocínio lógico para cada uma das mesas, |
| `esferas_dados.json` | arquivo |  |
| `formulas_dos_testes.py` | arquivo | FÓRMULAS DE CADA ITEM DOS TESTES FINAIS (Claude, 05/11; pedido do Douglas: "liste, para cada item, a fórmula direta e a |
| `formulas_humanas_v1.py` | arquivo | FÓRMULAS HUMANAS V1 (pedido do Douglas, 05/11: "dar a esse bebê o conhecimento de um adolescente: todas as fórmulas comprovadas, |
| `gerar_documento_formulas.py` | arquivo | Gera o DOCUMENTO DE TODAS AS FÓRMULAS do Nerael (Claude, 05/11; pedido do Douglas): números, por que não são 3 milhões, a mecânica |
| `importar_formulas_outra_ia.py` | arquivo | IMPORTA as fórmulas que o Douglas trouxe de outra IA (05/11) para o formato padrão, SEM testar nem executar (pedido dele). |
| `importar_lote.py` | arquivo | IMPORTA UM LOTE de fórmulas/receitas de outra IA (Claude, 05/11; Douglas: "arrumando o formato igual ao seu e retirando duplicados; |
| `importar_perfis_visuais.py` | arquivo | IMPORTA os 100 perfis visuais do GPT (100_PERFIS_AVANCADOS_PARA_IA_VISUAL.md) sem duplicar (Claude, 05/11 noite). |
| `importar_v26c.py` | arquivo | IMPORTA a leva V26C do GPT (05/11): 1.000.000 de candidatas F = x^p·y^q + z^r·w^k (p,q,r 1..25; k = família 1..64) + 64 receitas. |
| `instalar.py` | arquivo | Instala no Nerael A o biblioteca de fórmulas humanas (linha 304). Claude, 05/11. |
| `montar.py` | arquivo | Liga a biblioteca de FÓRMULAS HUMANAS ao raciocinador por mesa (linha 304) como operador 'formula' (Claude, 05/11). |
| `montar_site_esferas.py` | arquivo | Gera o SITE DAS ESFERAS (Claude, 05/11; pedido do Douglas: "sites esferas"): o planeta de camadas — cada faixa um anel, do centro |
| `promover_pendentes.py` | arquivo | PROMOVE as fórmulas trazidas de outra IA (Douglas, 05/11: "as que não existem crie e tire as que já existem"). |
| `raciocinador_rowid304_ANTES_fontes.py` | arquivo | RACIOCINADOR EXECUTOR LÓGICO POR MESA (pedido do Douglas: 29/10 04h20 "um programa de raciocínio lógico para cada uma das mesas, |
| `raciocinador_rowid304_ANTES_formulas.py` | arquivo | RACIOCINADOR EXECUTOR LÓGICO POR MESA (pedido do Douglas: 29/10 04h20 "um programa de raciocínio lógico para cada uma das mesas, |
| `site_esferas.html` | arquivo | title>Esferas do Nerael</title |
| `test_formulas_humanas.py` | arquivo | Testes da biblioteca de fórmulas humanas (Claude, 05/11): cada fórmula montada por hiperlink bate com a conta de referência; |

## Fábrica: MFO-28.1 — Motor de Fórmulas
Arquivo principal: `mfo.py` (cópia em `COPIA_13NOV2026\motores_v28_1`).

![fluxo atual](fluxo_atual.png)

### Como funciona hoje
1. Pares (x, y), às vezes com erro
2. Separa treino e holdout
3. Ajuste de moldes (a·x+b, a·x²+…) com RANSAC
4. Busca enumerativa de expressões (vetorizada, sem duplicatas)
5. Frações e números reais (ex.: 9/5)
6. Pontos que não batem viram exceções registradas
7. Valida no holdout
8. CPU (numpy) ou GPU (torch), mesma resposta

### Pesquisa de melhorias (13/11/2026)
- **[PySR](https://github.com/MilesCranmer/PySR)** — regressão simbólica rápida (Julia) com várias variáveis e operadores configuráveis; ótima para comparar com a busca enumerativa.
- **[AI Feynman](https://github.com/SJ001/AI-Feynman)** — acha fórmulas físicas usando simetria, separabilidade e análise de unidades (2.0: Pareto entre tamanho e erro).
- **Ideia de melhoria:** hoje é 1 variável (x); passar para várias variáveis e unidades, e escolher pela fronteira tamanho × erro em vez de um limite fixo de nós.

## Descrição do Douglas

*[+] Ainda sem descrição. Espaço para você acrescentar o contexto.*

## Próximos passos (processo geral)
1. Pesquisa completa (net + GitHub) e mimetismo das ferramentas.
2. Desenho da arquitetura detalhada nesta pasta.
3. Bancadas de ataque (50 mil/15 agentes; 1 milhão de cenários; 100 mil/30 agentes) ou as do projeto.
4. Revisão final e entrega para teste do Douglas.