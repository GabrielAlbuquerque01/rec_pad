# Diagramas para o Lucidchart

Dois diagramas em Mermaid, conferidos com `src/experiment.py`:

| Arquivo | Uso |
|---|---|
| `1_arquitetura_hibrido.mmd` | Slide "Arquitetura do híbrido": decisão de uma nova amostra nos dois híbridos |
| `2_visao_geral_projeto.mmd` | Visão geral: da pergunta do projeto ao Friedman–Nemenyi |
| `*_en.mmd` | Mesmos diagramas em inglês, sem acentos |
| `*_preview.png` | Como o Mermaid desenha cada um |

## Como importar

1. No Lucidchart, buscar **Diagram as code** (lupa no canto superior esquerdo) e escolher **New diagram**.
2. **+New Mermaid diagram**, colar o conteúdo do `.mmd` sem cercas Markdown e clicar em **Generate**.
3. Se aparecer *Syntax error*, usar a versão `_en.mmd`. A ajuda do Lucid diz que o código Mermaid só é
   compatível com inglês; os rótulos com acento passaram no Mermaid 11.14, mas não foram testados no Lucid.

O Lucid refaz o posicionamento e pode ignorar cores. Depois de gerar, vale ajustar à mão a posição
das trilhas e reaplicar a paleta do template: azul `#003F7F`, fundo `#E8EFF8`, pesos em cinza tracejado.

## Revisão do diagrama atual do slide

O diagrama do slide 7 (`slides/build/architecture.py`) **está correto no que mostra**: modelos treinados
no treino externo, roteador com o próprio pré-processamento e K-Means de 3 clusters, pesos vindos da
validação interna fora da amostra, votação ponderada e fallback para os pesos globais.

O que falta para explicar o projeto:

- **Só aparece o híbrido local.** O global, que é a base da pergunta do projeto (local supera global?),
  não está no desenho. O diagrama 1 coloca os dois lado a lado, com as mesmas cinco previsões.
- **A regra de decisão fica fora do desenho.** "Soma dos pesos que votam 1 > 0,5; empate vai para 0"
  agora está nos losangos.
- **"Padronização do roteador"** simplifica demais. O roteador usa o mesmo pré-processamento dos
  modelos: mediana, remoção de constantes e padronização.
- **O quadro tracejado não tem legenda.** No diagrama 1, os pesos estão em cilindros tracejados
  ("aprendidos antes do teste"), e o diagrama 2 mostra de onde eles vêm.

Os arquivos `docs/hibrido_inferencia.mmd` e `docs/hibrido_treinamento.mmd` estão corretos, mas têm as
mesmas lacunas: a inferência mostra só o híbrido local, e o treinamento não separa global de local.

## Fala sugerida para o diagrama 1

A nova amostra segue duas trilhas. Na de cima, os cinco classificadores votam 0 ou 1. Na de baixo,
o roteador indica em qual das três regiões ela está. O híbrido global soma os votos usando um único
conjunto de pesos. O híbrido local usa os pesos da região da amostra. Em ambos, o peso de cada modelo
é a sua acurácia em previsões fora da amostra, dividida pela soma. Se a soma dos pesos que votam 1
passar de 0,5, a classe é 1. A comparação entre os dois responde à pergunta do projeto.
