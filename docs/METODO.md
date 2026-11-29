# Método: votação ponderada por competência

1. Separar treinamento e teste externos, preservando grupos de duplicatas.
2. No treinamento, fazer três folds de validação para obter previsões de classe fora da amostra.
3. Ajustar padronização e K-Means (K=3) nos atributos do treinamento externo, sem usar o teste.
4. Medir a acurácia de cada modelo nas previsões de validação, globalmente e por cluster.
5. Normalizar as acurácias para obter pesos.
6. Reajustar os cinco classificadores no treinamento externo.
7. Para cada amostra de teste, obter cinco classes previstas e identificar seu cluster.
8. Somar os pesos dos votos de cada classe. A classe com maior soma vence.

```text
competencia[m,r] = acertos de validação do modelo m na região r / tamanho da região r
peso[m,r] = competencia[m,r] / soma_m(competencia[m,r])
voto[c,x] = soma_m(peso[m,regiao(x)] * indicador(predicao_m(x) == c))
classe(x) = 1 se voto[1,x] > 0,5; caso contrário, 0
```

O híbrido global usa acurácias em toda a referência; o local usa a região de K-Means.
Sem competência positiva local, usar pesos globais; sem competência global, pesos uniformes.
Os modelos são treinados globalmente, não por cluster. Empate favorece classe 0.

Os votos não são probabilidades calibradas. Não há Platt, Yeo-Johnson, referência majoritária,
suavização, seleção de K ou ajuste de limiar. A competência OOF é uma estimativa que será
transferida aos modelos finais, treinados com mais dados.

Acurácia é a medida principal de Friedman; se H0 for rejeitada a 5%, aplicar Nemenyi.
São sete métodos e dez bases como blocos, usando médias de 15 folds. Métricas por classe são
descritivas. Ver [protocolo](PROTOCOLO.md) e [diagrama](DIAGRAMA_ARQUITETURA.md).
