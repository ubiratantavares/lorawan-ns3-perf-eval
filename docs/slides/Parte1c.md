

Técnicas de transmissão
✓Parte da camada física
✓Bits podem ser codificados ou modulados
✓Codificações
✓Trabalham em banda básica
✓Preservam as faixas de frequências originais dos dados
✓Modulações
✓Modificam a faixa de frequências dos dados

## Codificações
## ✓NRZ
## ✓NRZI
✓Manchester
## ✓4B/5B
## ✓PAM
## ✓PPM
✓Outras

## PPM
✓Modulação por posição de pulso (Pulse Position
## Modulation)
## ✓M-PPM
✓Log
## 2
M bits codificados através da transmissão
de um único pulso entre M deslocamentos no
tempo

## PPM
✓Ex.: 4-PPM (bits → símbolos PPM)
## ✓00 → 0001
## ✓01 → 0010
## ✓10 → 0100
## ✓11 → 1000

## PPM
✓Pode sofrer problemas de interferência por
múltiplos caminhos
✓Usada na transmissão por infravermelho do
## IEEE 802.11

## Modulação
✓Ondas quadradas das codificações compostas
de diversas frequências
✓Atenuação e velocidade de propagação no
meio variam com a frequência →
✓Codificação em banda básica é mais usada em
pequenas distâncias e baixas velocidades
✓Alguns meios como fibra óptica exigem que o
sinal ocupe uma determinada faixa
✓Podem existir diversas estações que devem
acessar um mesmo meio físico

## Modulação
✓Também chamada chaveamento (keying)
✓Transforma os bits em uma maneira apropriada
para transmissão
✓Geralmente através da transposição dos dados em
sinais de frequências mais altas
✓Uso de uma portadora de mais alta frequência
✓Senóide é geralmente usada como portadora
✓Variação da amplitude, da frequência ou da fase
determina o tipo de modulação

## Modulações
## ✓ASK
## ✓FSK
## ✓PSK
## ✓QAM
✓Outras

## ASK
✓Amplitude Shift Keying
## ✓M-ASK
✓Varia a amplitude da portadora entre M valores
## ✓BASK
✓Binary ASK
✓Usa duas amplitudes (M = 2)
## Fonte: Rubinstein

## FSK
✓Frequency Shift Keying
## ✓M-FSK
✓Varia a frequência da portadora entre M valores
## ✓BFSK
✓Binary FSK
✓Usa duas frequências (M = 2)
## Fonte: Rubinstein

## FSK
## ✓GFSK
✓Gaussian FSK
✓Pulsos
✓Passam por um filtro gaussiano de modo a diminuir o
espectro dos mesmos
✓Depois são modulados em frequência
✓Usada no IEEE 802.11 original e no Bluetooth

## PSK
✓Phase Shift Keying
## ✓M-PSK
✓Varia a fase da portadora entre M valores

## PSK
## ✓BPSK
✓Binary PSK
✓Usa duas fases (M = 2)
✓Deslocamento em função de transições de sequências
de bits
✓Transição → fase é deslocada de 180

## Fonte: Rubinstein

## PSK
## ✓DPSK
✓Differential PSK
## ✓DBPSK
✓Diferential Binary PSK
✓Usa duas fases (M = 2)
✓Deslocamento em relação à fase do fim do bit anterior
✓Bit 0 → fase é mantida
✓Bit 1 → fase é deslocada de 180      Fonte: Rubinstein

## PSK
## ✓QPSK
✓Quadrature PSK
✓Usa quatro fases separadas de /2
✓Mais eficiente que a BPSK
✓Transmite dois bits em um único símbolo
## Fonte: Rubinstein

## PSK
## ✓DQPSK
✓Vários tipos de modulação PSK usados no IEEE
802.11 e no IEEE 802.16

## QAM
✓Quadrature Amplitude Modulation
## ✓M-QAM
✓Pode variar a amplitude e a fase da portadora
entre M valores
✓Quanto maior o número de símbolos, maior a
probabilidade de ocorrerem erros
✓Em função do ruído e da atenuação
✓Torna-se difícil a distinção entre os símbolos
✓QAM usada no IEEE 802.11 e no IEEE 802.16

## QAM
## 8-QAM
## 16-QAM
## Fonte: Rubinstein

## QAM
## 32-QAM
## Fonte: Rubinstein

Outras técnicas de transmissão
✓Podem ser usadas junto com as modulações
✓Espalhamento de espectro
✓Modulação por divisão de frequências ortogonais

Espalhamento de espectro
✓Spread Spectrum
✓Espalham um sinal em uma largura de banda
superior à exigida pelo sinal original
✓Objetivo
✓Minimizar o efeito da interferência em frequências
específicas
✓Minimizar o efeito da interferência causada por
múltiplos caminhos
✓Custo
✓Desperdício de banda

Espalhamento de espectro
✓Ineficiente quanto à utilização da banda para um
usuário (rede)
✓Vantagem
✓Permite que vários usuários (redes) usem
simultaneamente a mesma banda sem interferências
significativas entre eles → torna-se eficiente em termos
de banda
✓Usam sequências pseudoaleatórias
✓Parecem aleatórias
✓Podem ser reproduzidas pelos receptores

Espalhamento de espectro
Modelo geral de espalhamento de espectro (fonte: Stallings)

Espalhamento de espectro
✓Dois tipos
✓Espalhamento de espectro por saltos de frequência
✓Espalhamento de espectro por sequência direta

## FHSS
✓Frequency Hopping Spread Spectrum
✓Utiliza saltos de frequência para implementar o
espalhamento
✓Usa uma modulação com uma portadora que
salta de frequência em frequência em função do
tempo
✓Transmissor e receptor ficam em cada um
desses canais por um certo tempo e saltam para
outro canal

Exemplo de FHSS (fonte: Stallings)

FHSS usando FSK ou BPSK (fonte: Stallings)

FHSS usando FSK ou BPSK (fonte: Stallings)

## FHSS
✓Permite a coexistência de várias redes em uma
mesma área
✓Através do uso de diferentes padrões pseudoaleatórios
chamados sequências de saltos
✓Usado no Bluetooth e nas primeiras versões do
## IEEE 802.11

## DSSS
✓Direct Sequency Spread Spectrum
✓Consiste na multiplicação do sinal por uma
sequência pseudoaleatória com taxa de
transmissão bem maior
✓Geralmente é realizado um XOR dos dados com
a sequência binária
✓Bit
✓0 → sequência
✓1 → complemento da sequência

Exemplo de DSSS (fonte: Stallings)
## 
## 

DSSS usando BPSK (fonte: Stallings)

DSSS usando BPSK (fonte: Stallings)

DSSS usando BPSK (fonte: Stallings)

## DSSS
✓Número de bits da sequência (fator de
espalhamento) determina a banda passante do
sinal resultante

Espectro ocupado pelo DSSS (fonte: Stallings)

Espectro ocupado pelo DSSS (fonte: Stallings)

## DSSS
✓Usado no IEEE 802.11

## OFDM
✓Orthogonal Frequency Division Multiplexing
✓Divide o espectro em múltiplas sub-bandas de
frequências bem estreitas
✓Envia alguns bits em cada sub-banda
✓Todas as sub-bandas são dedicadas a uma
única fonte
✓Diferentemente do FDM

## OFDM
✓Efeito de espalhamento de espectro é similar às
outras técnicas
✓Sinal usa diversas frequências
✓Espalhamento em bandas estreitas
✓Maior eficiência espectral
✓Maior imunidade à interferência de frequências
específicas
✓Permite não usar canais onde a interferência é alta
✓Subportadoras chegam a se sobrepor
✓Subportadoras ortogonais
✓Centradas nos zeros das subportadoras adjacentes

Exemplo de OFDM (fonte: Stallings)

Exemplo de OFDM (fonte: Stallings)

## OFDM
✓Geralmente as subportadoras são moduladas
para transmissão

OFDM (fonte: Stallings)

## OFDM
✓Maior imunidade a ruídos e interferências
✓Subportadoras são independentes
✓Pode-se descartar uma ou mais subportadoras e
utilizar as restantes para a transmissão dos dados
✓Usado no IEEE 802.11 e no IEEE 802.16

## Bibliografia
✓Rubinstein – Capítulos 2 e 4
✓Stallings – Capítulos 1, 2, 5, 6, 7 e 11
✓Tanenbaum – Capítulos 1, 2 e 4
✓Kurose – Capítulos 1 e 7