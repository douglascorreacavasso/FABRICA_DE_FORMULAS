# Fábrica de Fórmulas V2.1

Aplicativo independente do Nerael. O arquivo original foi extraído integralmente quanto aos arquivos regulares; o material de referência e a cópia de novembro permanecem no pacote. Não execute scripts históricos de instalação no banco do Nerael sem revisão. As alterações legadas estão em PROGRAMA/mfo.py e PROGRAMA/mcrmeta (compatibilidade parcial de sinais; o comparador original e o acelerador não estavam no pacote).

## Abrir no Windows
1. Extraia o ZIP para uma pasta com permissão de escrita.
2. Instale Python 3.10+ (recomendado 3.11 ou 3.12) se necessário.
3. Execute ABRIR_FABRICA.bat. A primeira execução instala dependências pela internet em `.venv` local. Depois disso o programa opera localmente.
4. O navegador abre http://127.0.0.1:8765. Para outro porto, execute `.venv\Scripts\python.exe -m fabrica.server --port 8766`.
5. Feche o terminal ou use Ctrl+C para encerrar. Linux/macOS: `sh abrir_fabrica.sh`.

## Operação
- Descoberta: CSV numérico com cabeçalho, 1–8 variáveis de entrada e uma saída (última coluna por padrão). Pelo menos 12 entradas distintas, máximo 20.000 linhas. Para homologação empírica são necessárias pelo menos três linhas de teste. Divisão por entradas distintas em treino, seleção e teste; não é prova formal nem teste temporal independente.
- Multimodal: extração mensurável de TXT/MD, imagens, WAV PCM, vídeo (amostragem) e grafo JSON com nodes e edges. Exportação JSON; para descobrir fórmulas entre características, prepare tabela com variáveis e alvo. Sem compreensão semântica automática ou fusão direta de modalidades. Limite 20 MB por arquivo.
- Simulador: sintaxe aritmética restrita; `sin`, `cos`, `exp`, `log`, `sqrt`, `abs`, `tanh`, `pi`, `**`. Resultado nulo quando não finito.
- Biblioteca: SQLite em `dados/formulas.sqlite3`; cópia de segurança com aplicativo encerrado. Consulta/exportação das 200 entradas mais recentes. Não integra automaticamente o banco do Nerael.
- Modo aula inicial e três temas. Não há instalador nativo assinado; os scripts não foram testados em Windows real.

## Repetir testes
`python -m unittest discover -s testes -v`
`cd PROGRAMA` e `python -m unittest test_motores_v28_1 -v` (retorne à raiz depois).
`python -m fabrica.audit --cycles 10000` (na raiz; interrompe ao encontrar falha e registra relatório; não reescreve código automaticamente). O relatório distribuído contém 10.000 ciclos/80.100 verificações programáticas executadas, não agentes IA independentes. Oito especialidades em cada ciclo e uma de persistência a cada 100. Descoberta rápida predominantemente linear; 100 ciclos de famílias não lineares. Sem alegação de cobertura exaustiva.

## Limitações / evolução
Metacognição original, integração GPU, métodos de descoberta arbitrária, provas formais, análise dimensional, composição via grafo, biblioteca histórica integrada, aprendizado autônomo de estratégias, fusão multimodal e correção autônoma de código não estão homologados/implementados na nova interface. O navegador Chromium do ambiente impediu navegação local por política administrativa; testes HTTP realizados, não homologação visual. Não foi executado o estresse histórico integral nem CUDA. Resultados anteriores continuam históricos. Não foram realizadas alterações no GitHub.
