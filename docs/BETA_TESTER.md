# Guia do beta tester — Fábrica de Fórmulas V2.4.1

**Para qualquer pessoa, sem programação.** O objetivo é verificar se o software encontra relações matemáticas em dados, calcula, testa e guarda resultados. Não é uma IA que interpreta automaticamente todas as mídias: imagens, texto, áudio, vídeo e grafos geram medidas que podem depois ser organizadas em tabelas.

## Antes de começar

No Windows 10/11 x64, instale o Setup da Release validada. O ZIP de código-fonte não contém EXE compilado. Se estiver testando a partir do código, use `ABRIR_FABRICA.bat` (requer Python e dependências na primeira execução) ou compile conforme `PUBLICACAO.md`. A interface abre numa janela própria. Confirme se aparece o novo ícone roxo/dourado na barra de tarefas, menu Iniciar e atalho. Anote se o ícone não aparecer. Em uma instalação anterior, não apague o banco; não exclua dados para testar.

## Como testar (quatro passos em cada cenário)

1. Abra o programa: a tela Descoberta já está pronta para uso. Se quiser testar com orientação, clique **Como funciona** no topo e depois **Começar passo a passo**. **Modo aula** abre uma área independente de aprendizado. **Voltar ao programa** retorna à última ferramenta sem apagar os campos.
2. Leia a história. Clique **Ver dados**. Veja os exemplos prontos e o resultado esperado. Alguns cenários permitem gerar outras variações, sem digitar nada.
3. Clique **Ir para execução** e depois **Executar teste agora**. O motor real será chamado. Uma confirmação verde significa que a checagem automática daquela hipótese passou; uma mensagem vermelha significa que o resultado não foi confirmado. Os testes de erro só passam quando a operação inválida é recusada pelo motivo esperado.
4. Clique **Avaliar resultado**. Escolha Aprovar (se a conferência automática passou e você achou fácil de usar) ou Reprovar (se encontrou erro, confusão, tela cortada ou resultado ruim). Escreva observações e clique **Salvar e finalizar**. É possível abrir a ferramenta operacional com os dados preenchidos na etapa 3 para repetir manualmente. O guia não grava descobertas na biblioteca, mas a ferramenta Descoberta manual grava.

## Cenários

| Desafio | O que você confere |
|---|---|
| Calcule um preço | 3 itens custam 7; 5 itens custam 11 na amostra base. |
| Descubra uma fórmula | Preço linear e 3 previsões externas, além de métricas de teste. |
| Descubra a área | Relação quadrática, conferida em valores novos. |
| Combine duas fórmulas | Substituição por outra expressão e resultado 19 no exemplo base. |
| Fórmulas iguais? | Equivalência formal polinomial. |
| Encontre um erro | Um contraexemplo contraditório identificado. |
| Confira unidades | Velocidade tem dimensão comprimento/tempo. |
| Bloqueie uma unidade errada | Soma de distância e tempo recusada. |
| Meça um texto | Contagem de palavras e palavras distintas. |
| Meça um grafo | Nós e conexões. |
| Meça uma imagem | Dimensões, pixels e RGB de uma imagem sintética. |
| Meça um áudio | Duração, canais, taxa e RMS de WAV sintético. |
| Meça um vídeo | FPS, quadros e variação de brilho de vídeo sintético. |
| Recuse dados insuficientes | Repetição não vira falsa evidência. |
| Descubra uma mudança | Equação dinâmica com estado e derivada fornecidos. |

Depois de avaliar, clique **Exportar relatório**. Envie `relatorio-beta-fabrica-formulas.json` a Douglas Corrêa Cavasso (`douglas.cavasso@gmail.com`, endereço indicado na documentação anterior). O relatório contém as entradas sintéticas, respostas reais do motor, resultado automático, avaliação humana e observações; não contém a biblioteca pessoal. O progresso é armazenado na interface local (localStorage da origem WebView); exporte antes de trocar de computador, porta ou apagar dados da aplicação.

## Testes manuais complementares

- Redimensione a janela, alterne os três temas, percorra o menu, confira o botão Como funciona.
- Abra Descoberta pelo exemplo, clique em Descobrir e salvar, abra Biblioteca, confira a expressão e exporte. Reabra o software: confirme persistência do registro.
- Teste um arquivo próprio pequeno, sem informações pessoais, na tela Dados multimodais. Confira mensagens de formato não suportado.
- Minimize e restaure a janela e confira se o ícone da barra de tarefas continua correto. Teste instalação e desinstalação em ambiente descartável; confira se dados permanecem.

Um cenário aprovado não comprova ausência de bugs. O roteiro guiado valida casos específicos. O relatório de teste não substitui sua avaliação visual, nem prova matemática universal.
