

Programa de Pós-Graduação em Engenharia Eletrônica
Faculdade de Engenharia
Universidade do Estado do Rio de Janeiro
## Prof. Marcelo Gonçalves Rubinstein
Redes de Computadores sem Fio

## Programa
✓Introdução a Redes de Computadores sem Fio
## ✓IEEE 802.11
✓Bluetooth
✓Avaliação de Desempenho
✓Redes de Sensores
## ✓IEEE 802.16

Conceitos básicos
✓Experimento
✓Qualquer processo que permite fazer observações
✓Espaço amostral
✓Conjunto de todos os possíveis resultados de um
experimento
✓Evento
✓Qualquer subconjunto do espaço amostral
✓Pode ser manipulado como um conjunto
✓União, interseção
✓Eventos independentes
✓Ocorrência de um evento não afeta a probabilidade do
outro evento

Conceitos básicos
✓Probabilidade
✓Associa um número a cada evento
✓Atribuição baseada em ponderações
✓Igual probabilidade
✓Frequência relativa
)(1)(AnãoPAP−=
## )()()()(ABPBPAPBAP−+=+

Conceitos básicos
✓Probabilidade condicional
✓Se A é independente de B
✓Teorema de Bayes
## )(
## )(
## )|(
## BP
## ABP
## BAP=
## )()()(BPAPABP=
## 0
## )
## (
## ,
## )
## (
## )
## (
## )
## |
## (
## )
## |
## (
## 
## =
## B
## P
## B
## P
## A
## P
## A
## B
## P
## B
## A
## P

Conceitos básicos
✓Exemplos da sena e da infecção da apostila do
## Prof. Suruagy

Conceitos básicos
✓Variável aleatória
✓Consequência (quantificável) dos possíveis resultados
de um experimento pode se apresentar como um
número
✓Função que mapeia o espaço amostral no conjunto de
números reais
✓Tem um valor de um conjunto de valores com uma
probabilidade específica
✓Ex.: Jogue duas moedas e registre o número de caras

Conceitos básicos
✓Função de distribuição cumulativa
✓Cumulative Distribution Function (CDF)
✓Mapeia um dado valor a à probabilidade da variável ser
menor ou igual a a
✓Exemplo das moedas (Suruagy)
## )
## (
## )
## (
a
x
## P
a
## F
x
## 
## =

Conceitos básicos
✓Função densidade de probabilidade
✓Probability Density Function (pdf)
✓Derivada da CDF
✓Dada a pdf f (x), a probabilidade de x estar no intervalo
## (x
## 1
## ,x
## 2
) é dada por
✓Área abaixo de f (x) entre x
## 1
e x
## 2
✓Figura das transparências do Raj Jain
dx
x
dF
x
f
## )
## (
## )
## (
## =
## 
## =
## −
## =
## 
## 
## 2
## 1
## )
## (
## )
## (
## )
## (
## )
## (
## 1
## 2
## 2
## 1
x
x
dx
x
f
x
## F
x
## F
x
x
x
## P

Conceitos básicos
✓Função de massa de probabilidade
✓Probability Mass Function (pmf)
✓Usada no lugar da pdf quando a variável aleatória é
discreta
✓Para uma variável aleatória discreta x com n valores e
suas respectivas probabilidades
✓A probabilidade de x estar no intervalo (x
## 1
## ,x
## 2
) é dada por
✓Figura das transparências do Raj Jain
## 
## 
## 
## =
## −
## =
## 
## 
## 2
## 1
## )
## (
## )
## (
## )
## (
## 1
## 2
## 2
## 1
x
x
x
i
i
i
p
x
## F
x
## F
x
x
x
## P

Conceitos básicos
✓Média ou valor esperado
✓Medida do centro ou meio da distribuição de
probabilidades
✓Soma de todos os valores possíveis ponderados pelas
probabilidades de ocorrência de cada um dos valores
## 
## 
## =
## +
## 
## −
## =
## =
## =
n
i
i
i
dx
x
xf
x
p
x
## E
## 1
## )
## (
## )
## (
## 

Conceitos básicos
✓Variância
✓Uma forma de medir a variação dos valores
## ✓(x - )
## 2
representa o quadrado da distância entre x e
sua média
✓Valor esperado desta quantidade é a variância de x
✓Tradicionalmente a variância é denotada por 
## 2

## 
## 
## 
## 
## =
## +
## 
## −
## −
## =
## −
## =
## −
## =
n
i
i
i
i
dx
x
f
x
x
p
x
## E
x
## 1
## 2
## 2
## 2
## )
## (
## )
## (
## )
## (
## )
## (
## )
## (
## Var
## 
## 
## 

Conceitos básicos
✓Desvio padrão
✓Raiz quadrada da variância
✓Dado por 
✓Coeficiente de variação
✓Coefficient of Variation (C.O.V.)
✓Razão entre o desvio padrão e a média
## 
## 
## =
## C.O.V.

Conceitos básicos
✓Covariância
✓Dadas duas variáveis aleatórias x e y
✓Se as variáveis são independentes, a covariância é zero
✓Reverso não é sempre verdade
✓Coeficiente de correlação ou correlação
✓Valor normalizado da covariância
✓Varia entre -1 e +1
## 
)()()())((),(Cov
## 2
yExExyEyxEyx
yxxy
## −=−−==
y
x
xy
xy
y
x
## 
## 
## 
## 
## 2
## )
## ,
## (
n
## Correlatio
## =
## =

Conceitos básicos
✓Média e variância de somas
✓Sendo
## ✓x
## 1
, x
## 2
, ..., x
k
variáveis aleatórias
## ✓a
## 1
, a
## 2
, ..., a
k
constantes arbitrárias (pesos)
✓Para variáveis independentes
## )
## (
## )
## (
## )
## (
## )
## (
## 2
## 2
## 1
## 1
## 2
## 2
## 1
## 1
k
k
k
k
x
## E
a
x
## E
a
x
## E
a
x
a
x
a
x
a
## E
## +
## +
## +
## =
## +
## +
## +
## 
## 
## )
## (
## Var
## )
## (
## Var
## )
## (
## Var
## )
## (
## Var
## 2
## 2
## 2
## 2
## 1
## 2
## 1
## 2
## 2
## 1
## 1
k
k
k
k
x
a
x
a
x
a
x
a
x
a
x
a
## +
## +
## +
## =
## +
## +
## +
## 
## 

Conceitos básicos
✓Quantil
✓Valor de x no qual a CDF é igual a  é chamado -
quantil ou 100-percentil
✓Dado por x
## 
✓Mediana
✓Percentil 50 de uma variável aleatória
✓Moda
✓Valor mais provável de uma variável aleatória
✓Valor de x que possui a maior probabilidade
✓Valor de x no qual pdf é máxima
## 
## 
## 
## =
## =
## 
## )
## (
## )
## (
x
## F
x
x
## P

Conceitos básicos
✓Figuras das transparências do Raj Jain

Conceitos básicos
✓Exemplo de Bernoulli (Suruagy)

Conceitos básicos
✓Distribuição normal
✓Muito utilizada em análise de dados
✓Soma de um grande número de observações
independentes de uma mesma distribuição tende a
uma distribuição normal
✓Também conhecida como distribuição gaussiana
## ✓pdf
✓Parâmetros
✓ → média
✓ → desvio padrão
## +
## 
## 
## 
## −
## =
## −
## −
x
e
x
f
x

## ,
## 2
## 1
## )
## (
## 2
## 2
## 2
## )
## (
## 
## 
## 
## 

Conceitos básicos
✓Distribuição normal (cont.)
✓Variável normal dada por N(, )
✓Alguns resultados
## ()
6827,0=+−xP
## (
## )
## 9545
## ,
## 0
## 2
## 2
## =
## +
## 
## 
## −
## 
## 
## 
## 
x
## P
## (
## )
## 9973
## ,
## 0
## 3
## 3
## =
## +
## 
## 
## −
## 
## 
## 
## 
x
## P
## (
## )
## (
## )
## 
## 
## 
## =
## 
x
## P
x
## P
## (
## )
## (
## )
## 
## 
x
x
## P
x
x
## P
## 
## −
## =
## 
## 1

Conceitos básicos
✓Distribuição normal (cont.)
✓Distribuição normal com  = 0 e  = 1 chamada
✓Distribuição normal unitária ou distribuição normal padrão
✓Resultados
## +
## 
## 
## 
## −
## =
## −
z
e
z
f
z

## ,
## 2
## 1
## )
## (
## 2
## 2
## 
## (
## )
## (
## )
## 
## 
z
z
## P
z
z
## P
## 
## =
## −
## 
## (
## )
## (
## )
## 0
## 0
## 
## =
## 
z
## P
z
## P
## (
## )
## (
## )
## 
## 
z
z
## P
z
z
## P
## 
## −
## =
## 
## 1
## (
## )
## (
## )
## (
## )
## 1
## 2
## 2
## 1
z
z
## P
z
z
## P
z
z
z
## P
## 
## −
## 
## =
## 
## 

Conceitos básicos
✓Distribuição normal (cont.)
✓Transformação z
✓ = 0 e  = 1
✓Se é necessário calcular
✓Área abaixo da pdf normal entre 0 e z é apresentada na
forma de tabela
✓Apêndice do livro do Raj Jain (Tabela A.1)
## 
## −
## =
x
z
## 
## 
## 
## 
## =
## 
## 
## 
## 
## 
## 
## 
## −
z
x
## P
## (
## )
## 
## 
## =
## 
z
z
## P
## (
## )
## 
## 
## =
## 
x
x
## P

Conceitos básicos
✓Distribuição normal (cont.)
✓Duas principais razões para a popularidade
✓Soma de n variáveis normais independentes é uma
variável normal
✓Soma de um grande número de observações
independentes de quaisquer distribuições tende a uma
distribuição normal
✓Teorema do limite central

Resumindo os dados
✓População
✓Consiste da totalidade das observações
✓Normalmente as características da população
são desconhecidas
✓Ex.: média ()
✓Amostragem de n observações
✓Média (  )
✓Estimativa da média da população
x

Resumindo os dados
✓Medidas de tendência central
✓Média aritmética ou média
✓Obtida através da soma de todas as observações e
divisão pelo número de observações
✓Muito afetada por valores atípicos (outliers)
✓Mesmo peso para cada observação
✓Soma das médias é a média das somas
✓Linearidade
✓Mediana
✓Obtida ordenando-se de modo crescente todas as
observações e tomando-se a observação que se
encontra no meio da série

Resumindo os dados
✓Medidas de tendência central (cont.)
✓Moda
✓Valor ou categoria que, em uma distribuição, ocorre com
mais frequência
✓Figura 12.1 do livro do Raj Jain

Seleção entre a média, a mediana e a moda

Usos errados das médias
✓Uso da média de valores significativamente
diferentes
✓Uso da média sem levar em consideração o
espalhamento (skew) da distribuição
✓Multiplicação das médias de variáveis
correlacionadas para obter a média de um
produto
✓Exemplo 12.1 do Raj Jain
✓Obtenção da média de uma razão com bases
diferentes
✓Exemplo 12.3 do Raj Jain

Resumindo a variabilidade
✓Dados dois sistemas com um mesmo
desempenho médio, geralmente prefere-se
aquele cujo desempenho não varia muito
✓Medidas de variabilidade ou índices de
dispersão
✓Amplitude total
✓Variância ou desvio padrão
✓Percentis 10 e 90
✓Metade da amplitude interquartis
✓Desvio médio absoluto

Amplitude total
✓Range
✓Variabilidade medida pela diferença entre os
valores máximo e mínimo
✓Depende dos valores extremos
✓Mínimo pode ser zero
✓Máximo pode ser um ponto atípico
✓Útil se e somente se existe uma razão para se
acreditar que a variável é limitada

Variância ou desvio padrão
✓Variância de n observações
✓Prefere-se o desvio padrão pois possui a mesma
unidade da média
✓O C.O.V é ainda melhor por ser adimensional
## 
## ==
## =−
## −
## =
n
i
i
n
i
i
x
n
xxx
n
s
## 11
## 22
## 1
onde ,)(
## 1
## 1

Percentis 10 e 90
✓Semelhantes à amplitude total
✓Funcionam mesmo que a variável não seja
limitada
✓Cálculo do -quantil (100-percentil)
✓Ordenam-se as observações
✓Obtém-se o                  i-ésimo elemento no conjunto,
onde  indica arredondamento para o inteiro mais
próximo
✓Para quantis exatamente entre dois inteiros, utilizar o
menor inteiro
## ]1)1[(+−n
## [.]

Metade da amplitude interquartis
✓Semi-InterQuartile Range (SIQR)
## 22
## SIQR
## 25.075.013
xxQQ−
## =
## −
## =

Desvio médio absoluto
✓Mean absolute deviation
✓Não requer multiplicação ou raiz quadrada
## 
## =
## −=
n
i
i
xx
n
## 1
## 1
deviation  absoluteMean

Resumindo a variabilidade
✓Exemplo 12.4 do Raj Jain

Seleção do índice de dispersão

## Bibliografia
✓Raj Jain – Capítulo 12
✓Sheldon M. Ross, “A Course in Simulation”,
Macmillan, 1990 - Capítulos 1, 2 e 7
✓Douglas C. Montgomery e George C. Runger,
“Applied Statistics and Probability for Engineers”,
Wiley, 2003 - Capítulos 1, 2, 6 e 7
✓José Augusto Suruagy Monteiro, “Revisão de
Probabilidade e Estatística”, Apostila da
## Universidade Salvador