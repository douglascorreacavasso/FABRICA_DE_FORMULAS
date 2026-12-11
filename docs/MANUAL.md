# Manual de operação

## 1. Instalação

Veja [instalação](../instalacao.html) e [publicação](PUBLICACAO.md). O modo instalado é Windows x64; o código fonte pode ser executado via navegador local. Não exponha a porta do motor à rede externa.

## 2. Descoberta matemática

Use CSV UTF-8 delimitado por vírgulas, com cabeçalhos únicos, nomes ASCII de variáveis iniciados por letra, sem nomes reservados, até oito variáveis de entrada e 20.000 linhas. Valores devem ser numéricos finitos; use ponto decimal. Exemplo (use pelo menos 30 valores distintos em trabalhos reais):

```csv
x,y
0,1
1,3
2,5
3,7
```

O exemplo acima ilustra o formato, não contém amostras suficientes para homologação robusta. A tela inclui um exemplo de 30 linhas. O alvo pode ser indicado ou assume a última coluna. Compare as estratégias clássica, avançada e esparsa; observe erro, tolerância, domínio e separação treino/seleção/teste. Dados repetidos não equivalem a evidências independentes.

## 3. Multimodal

Selecione arquivos suportados: TXT/MD, PNG/JPG/JPEG/WEBP/BMP, WAV PCM de 8/16/32 bits, MP4/AVI/MOV/MKV decodificáveis, JSON de grafo com `nodes` e `edges`. Limite de 20 MB por entrada; imagens limitadas a 20 milhões de pixels. O sistema mede propriedades simples (contagens, cores, RMS, brilho, conectividade). Exporte JSON; organize características comparáveis e um alvo em CSV antes da descoberta. Não há interpretação semântica ou fusão automática.

## 4. Simulador

Use `+ - * / **`, parênteses e funções `sin`, `cos`, `exp`, `log`, `sqrt`, `abs`, `tanh` e constante `pi`. Por exemplo `sin(x)+2*x`. Envie as variáveis em ordem e linhas JSON, ex.: `[[0],[1],[2]]`. Valores indefinidos podem retornar nulo. Não use sintaxe de Python arbitrária. Trigonometria em radianos.

Para composição, `{"x":"x**2"}` substitui x na expressão atual. Para dimensões use vetores de sete expoentes, na ordem massa, comprimento, tempo, corrente, temperatura, quantidade de matéria, intensidade luminosa. Ex.: `{"x":[0,1,0,0,0,0,0]}`. Constantes literais são adimensionais. Não há conversão de unidades.

## 5. Pesquisa V2.3

- Equivalência: compara polinômios no subconjunto suportado. Uma conclusão não certificada não significa necessariamente desigualdade.
- Contraexemplos: informe `expr`, `names`, `rows`, `expected` como JSON; divergências refutam o ajuste aos exemplos, não identificam automaticamente a fórmula correta.
- Descoberta dimensional: usa o CSV da tela Descoberta, unidades das entradas e do alvo; coeficientes adimensionais.
- Equações dinâmicas: informe `t`, `X`, `dX`, `names`, com tempo estritamente crescente e no mínimo 30 amostras. As derivadas precisam ser fornecidas; não existe reconstrução de trajetórias robusta automática.
- Subexpressões: consulte referências catalogadas de resultados empiricamente validados. Reutilização autônoma ainda pendente.

## 6. Biblioteca, backup e aula

A biblioteca exibe até 200 registros recentes e permite exportar a listagem JSON. Isso não substitui o backup completo do SQLite. Feche todas as instâncias e copie a pasta de dados inteira, incluindo arquivos auxiliares SQLite se existirem. No código fonte, a pasta é `dados/` na raiz; no Windows instalado, `%LOCALAPPDATA%\FabricaDeFormulas\dados`. Para migrar uma instalação antiga, copie a pasta antiga para o novo local apenas após backup, com ambas as versões fechadas; não sobrescreva bases diferentes sem verificar. O modo aula explica fundamentos e limites de validação.

## 7. Diagnóstico

Se o modo fonte não abrir, confira Python, dependências e porta 8765; use `python -m fabrica.server --port 8766`. Se a versão desktop não abrir, verifique WebView2 e `desktop.log`. Para relatar bugs, informe versão, sistema, passos e dados sintéticos mínimos; não publique informações privadas.
