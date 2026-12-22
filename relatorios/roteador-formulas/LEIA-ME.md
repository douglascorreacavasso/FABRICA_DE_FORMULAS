# Roteamento experimental das estratégias de fórmulas

O roteador escolhe entre os motores verdadeiros já disponíveis:
regressão rápida linear, descoberta nativa completa e biblioteca esparsa.
Usa como contexto dimensionalidade e resíduo de ajuste linear do conjunto
fornecido. As arestas guardam sucesso por contexto, estratégia e identificador
de prova, sem arquivar a tabela de dados no grafo. Peso dinâmico da política:
taxa de sucesso suavizada por Laplace, com penalidade leve de custo. A versão
UCB1 global compara os mesmos eventos, sem contexto. O orçamento de 1 ou 2
motores impede expansão aberta; para ao obter aprovação dos portões nativos.

A API existente `POST /api/discover` aceita `strategy: "route-learned"`
e `budget: 1` ou `2`. Mantém estratégia nativa por padrão e não usa
roteamento com restrições dimensionais explícitas (nesse caso, use sparse).
Segue a política atual de persistência de fórmulas; use `persist: false`
para só consultar. A descoberta não cadastra feedback automaticamente.
Banco do roteador é isolado: `estrategias-formulas.sqlite3` na pasta de dados.
Sem memória, mantém a ordem nativa antes da esparsa.

Para uma experiência selecionada fora de produção, em Python:
`fabrica.strategy_learning.feedback(path, id_prova, context(X,y), estrategia,
resposta_da_estrategia, nomes, X, desafio_X, desafio_y)`.
O desafio deve ser íntegro, posterior e independente; o código rejeita
linhas idênticas a X e exige 12 vetores externos distintos, mas não certifica
a proveniência, ausência de dependência nem que a resposta registrada veio
de um determinado experimento. Não use dados pessoais, apostas, previsões
financeiras ou resultados já observados para escolher a estratégia.

## Prova

45 tarefas de treino em nove famílias sintéticas de regressão elementar,
avaliadas nas três estratégias (135 eventos). Reserva disjunta por família:
45 tarefas em outras nove famílias, cinco casos por família. Cada fórmula
enfrenta 37 vetores externos que não participam de escolha ou ajustes.
O banco de treino é temporário e a reserva não grava nele. O replay escolhe
as estratégias antes de consultar os resultados externos e mede tempo dos
motores em execução real; os tempos não incluem o custo do roteamento e não
são promessa de desempenho em outra máquina. A API real também foi testada.

- Orçamento 1: contextual 45/45 acima do limiar de 95% de acerto externo,
  ordem nativa 35/45 e UCB1 global 44/45.
- Orçamento 2: os três 45/45; 45 tentativas contextuais, 55 nativas, 46 UCB1.
- UCB1 gastou menos tempo e menos candidatas. Não há vencedor universal;
  mantenha como opção de pesquisa. Não foi demonstrada generalização para
  fenômenos reais, segurança de extrapolação ou prova de identidade formal.

    PYTHONPATH=. OPENBLAS_NUM_THREADS=1 python relatorios/roteador-formulas/avaliar.py
    python -m unittest discover -s testes

A regressão executou 51 testes: 50 passaram, incluindo 3 novos e o endpoint
HTTP. A falha restante é o teste de atualização/rollback do instalador
shell, reproduzido também no checkout limpo do commit-base 8adb7a7
(timeout de 30 s). Não alteramos instaladores e não há homologação de
Windows nesta rodada. Consulte os três logs de teste.
