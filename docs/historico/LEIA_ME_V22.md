# Fábrica de Fórmulas V2.2

Versão incremental independente do Nerael. Leia também LEIA_ME_V2.md (histórico). No Windows execute ABRIR_FABRICA.bat; Linux/macOS: ./abrir_fabrica.sh. Python 3.10+ e internet para instalação inicial das dependências. A nova dependência SciPy é verificada pelo inicializador. Operação posterior local. Interface em http://127.0.0.1:8765.

## Alterações
- Busca composicional esparsa: biblioteca de termos univariados e pares de variáveis, seleção gulosa por resíduo no treino, ajuste linear e comparação na seleção independente. Busca avançada só é acionada se as famílias clássicas não tiverem um candidato com 100% de acerto em treino e seleção; o usuário pode selecionar estratégia clássica.
- Frequência e taxa exponencial ajustadas com grade e minimização escalar; sem garantia de ótimo global.
- Composição por substituição simultânea de AST segura, sem eval e sem simplificação que elimine restrições de domínio.
- Validação dimensional das sete dimensões SI, expoentes racionais, constantes literais adimensionais. Não converte unidades nem infere dimensões de coeficientes ou impõe unidades durante descoberta.
- Acurácia por entradas distintas: todas as linhas de um grupo precisam passar. Duplicatas não inflacionam diretamente a métrica de homologação; ajuste ainda é ponderado por linhas. Relatório inclui acurácia por linha e por grupo. Validação final exige três grupos distintos e nenhum resultado não finito.
- Rejeição de nomes reservados de Python e tolerâncias inválidas; cópia imutável dos nomes no interpretador.
- Validação de Host local e Origin; novas rotas /api/compose e /api/dimensions. Interface inclui seletor de estratégia e ferramentas no simulador; status de erro corrigido.

## Evidências
RELATORIO_CICLOS.json e AUDIT50_LOG.txt: execução completa de 50.000 ciclos, 402.500 participações, 0 falhas na bateria. Oito especialistas em cada ciclo, descoberta em 2.000 ciclos (500 completas e 1.500 lineares rápidas), persistência em 500. A bancada interrompe no primeiro ciclo com falha e registra checkpoint a cada 1.000. PILOTO_V22.json: ensaio de 1.000 ciclos anterior, não somado aos 50.000.
COMPARACAO_V21_V22.json: sete cenários sintéticos escolhidos para avaliar as novas famílias, 0/7 validados na V2.1 contra 7/7 na V2.2; não é benchmark universal.
TESTES_V22.txt: 19 testes aprovados; TESTES_LEGADOS_V22.txt: 22 testes originais aprovados. API_TESTES_V22.txt: 12 verificações HTTP. JavaScript verificado com node --check; sem homologação visual em navegador. DIAGNOSTICO_CUDA_V22.txt: tentativa de descoberta ampla de testes falhou por mcrmeta.accelerator ausente no pacote original. CUDA e instalação Windows real não homologadas.
RELATORIO_CICLOS_V21.json: relatório anterior preservado.

Reprodução: python -m fabrica.audit50 --cycles 50000 --seed 221250 --out RELATORIO_NOVA_EXECUCAO.json
Testes: python -m unittest discover -s testes -v ; em PROGRAMA: python -m unittest -v test_motores_v28_1

Bancada programática, não agentes LLM independentes nem autocorreção autônoma do código. As correções foram feitas antes da rodada final; nenhum erro na rodada final exigiu alteração. Cenários de teste não exaustivos. Não foram instalados motores externos completos nem feita alteração no GitHub ou Nerael. Fusão multimodal, grafo persistente de dependências, metacognição autônoma, prova formal e CUDA permanecem pendentes.
