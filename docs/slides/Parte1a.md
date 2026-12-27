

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

Comunicação sem fio
✓Usada desde o início do século passado
✓Telégrafo
✓Avanço da tecnologia sem fio
✓Rádio e televisão
✓Mais recentemente aparece em
✓Telefones celulares
✓Satélites
✓Redes sem fio

Redes sem fio - introdução
✓Apresentam as maiores perspectivas atualmente
✓Recebem os mais vultosos investimentos em
pesquisa e desenvolvimento
✓Permitem a interconexão de diferentes tipos de
dispositivos
✓Impressoras
✓Faxes
✓Telefones
✓Smartphones
✓Computadores pessoais
✓Outros

Redes sem fio - introdução
✓Podem ser divididas em
✓Redes para interconexão de sistemas ou redes
pessoais sem fio
✓Objetivo principal a eliminação de fios
✓Ex.: Bluetooth
✓Redes locais sem fio
✓Ex.: IEEE 802.11
✓Redes metropolitanas sem fio
✓Ex.: IEEE 802.16
✓Várias redes sem fio visam explorar a
mobilidade do usuário
✓Característica importante, intrínseca e exclusiva das
redes sem fio

Comunicação sem fio - introdução
✓Transmissão sem fio utiliza o ar como meio
✓Métodos de transmissão no ar
✓Rádio-frequência
✓Infravermelho
✓Luz

Comunicação sem fio - introdução
✓Principais problemas
✓Grande atenuação
✓Limitado alcance
✓Espectro de frequências disponível
✓Interferência
✓Dificuldade de se atingir altas taxas de transmissão
✓Segurança
✓Reflexões do sinal no interior de uma casa

Comunicação sem fio - conceitos básicos
✓Informações transferidas da origem ao destino
através de sinais eletromagnéticos
✓Sinais são função do tempo
✓Sinais são função da frequência
✓Consistem de componentes de várias frequências

Comunicação sem fio - domínio do tempo
✓Propriedade física é variada em função do
tempo
✓Voltagem
✓Corrente
✓Sinais analógicos x sinais digitais
✓Sinais periódicos x sinais aperiódicos

Sinais analógicos e digitais (fonte: Stallings)

Exemplo de sinal periódico (fonte: Stallings)

Comunicação sem fio - conceitos básicos
✓Senóide é o sinal analógico fundamental
✓Amplitude (A)
✓Valor máximo do sinal ao longo do tempo
✓Frequência (f)
✓Número de oscilações por segundo
✓Fase ()
✓Medida da posição relativa no tempo dentro de um
período

s(t) = A sen(2ft + ) (fonte: Stallings)

Exemplo de sinal periódico (fonte: Stallings)

Comunicação sem fio - domínio do tempo
✓Se o eixo horizontal é o tempo
✓Gráfico mostra o valor do sinal em um certo ponto do
espaço
✓Se o eixo horizontal é o espaço
✓Gráfico mostra o valor do sinal em um certo ponto do
tempo

Comunicação sem fio - domínio da frequência
✓Mais importante para o entendimento da
transmissão de dados
✓Sinal eletromagnético pode ser composto de
diversas frequências

s(t) = (4/)[sen(2ft) + (1/3)sen(2(3f)t)] (fonte: Stallings)

Comunicação sem fio - domínio da frequência
✓Frequência fundamental
✓Quando todas as frequências são múltiplas inteiras de
uma frequência (chamada fundamental)
✓Período do sinal
✓Período da frequência fundamental

Duas componentes de s(t) (fonte: Stallings)

Comunicação sem fio - domínio da frequência
✓Espectro
✓Faixa de frequências que um sinal contém
✓No exemplo anterior, de f a 3f
✓Largura de banda (banda passante) absoluta
✓Largura do espectro de um sinal
✓No exemplo anterior, 3f - f = 2f
✓Muitos sinais têm uma banda passante infinita
✓Banda passante efetiva (ou só banda passante)
✓Banda estreita de frequências na qual a maioria da
energia do sinal está contida

Comunicação sem fio - domínio da frequência
✓Análise de Fourier
✓Qualquer sinal periódico razoavelmente estável é
composto de (possivelmente infinitas) componentes
em várias frequências
✓Cada componente é um seno ou um cosseno
✓Sinais são limitados pela banda passante

Sinais e amplitudes de média quadrática (fonte: Tanenbaum)
Obs: Energia proporcional ao quadrado da amplitude RMS

Sinais e amplitudes de média quadrática (fonte: Tanenbaum)

Comunicação sem fio - conceitos básicos
✓Relação entre taxa de dados e banda passante
✓Quanto maior a banda passante, maior a capacidade de
carregar informação
✓Sistemas de transmissão limitam a banda passante
✓Ex:. telefone
✓Taxa de bits de b bps
✓Para enviar 8 bits: 8/b s
✓Frequência do primeiro harmônico: b/8 Hz
✓Corte em 3000 Hz → harmônico mais alto é 24000/b

Relação entre a taxa de dados e os harmônicos (fonte: Tanenbaum)
Obs: Pode-se aumentar a taxa usando outras codificações diferentes da on-off

Comunicação sem fio - conceitos básicos
✓Alguns problemas podem distorcer ou corromper
um sinal
✓Ex.: ruído
✓Capacidade ou taxa máxima de dados de um
canal
✓Nyquist
✓Não leva em consideração o ruído
✓Shannon
✓Leva em conta o ruído

Comunicação sem fio - conceitos básicos
✓Nyquist
✓Taxa máxima = 2H log
## 2
V bps, onde H é a frequência
de corte e V é o número de níveis discretos
✓Ex.: telefone
✓H = 3000 Hz, V = 32
✓Taxa máxima é de 30000 bps
✓Aumento de V
✓Torna mais difícil a identificação dos níveis
✓Ruído etc.

Comunicação sem fio - conceitos básicos
✓Relação sinal/ruído (S/N)
## ✓S/N
dB
= 10 log
## 10
(potência do sinal/potência do ruído)
✓Shannon
✓Taxa máxima = H log
## 2
## (1 + S/N)
✓Relação S/N não dada em dB
✓Ex.: telefone
✓H = 3000 Hz, S/N
dB
= 30 dB = 1000
✓Taxa máxima é de 30000 bps
✓Somente o ruído térmico é considerado
✓Na prática, as taxas obtidas são menores do que a taxa
máxima

Comunicação sem fio - conceitos básicos
✓Sinais são transmitidos em meios físicos,
também chamados meios de transmissão
✓Meios físicos
✓Guiados
✓Ex.: cabo coaxial, cabo de pares trançados etc.
✓Não guiados
✓Ex.: espaço livre
✓Não há confinamento das ondas eletromagnéticas

Comunicação sem fio - conceitos básicos
✓Cada meio físico possui características próprias
em relação a
✓Banda passante
✓Atenuação
✓Sensibilidade a ruídos
✓Custo
✓Outros

Comunicação sem fio - conceitos básicos
✓Características fundamentais dos sinais
✓Comprimento de onda ()
✓Distância entre dois valores máximos ou mínimos
consecutivos
✓Velocidade de propagação (v)
✓v =  x f
✓Índice de refração do meio (n)
✓n = c / v, onde c é a velocidade da luz no vácuo (3 x 10
## 8

m/s)

Comunicação sem fio - conceitos básicos
✓Propagação de uma onda em meios com índices
de refração diferentes pode gerar
✓Refração
## ✓sen (
## 2
## ) = (n
## 1
/ n
## 2
) sen (
## 1
## )
✓Reflexão
✓Ângulo de incidência = ângulo de reflexão (
## 1
## )
fonte: Rubinstein
## 
## 1
## 
## 1
## 
## 2
n
## 1
n
## 2
n
## 2
> n
## 1

Comunicação sem fio - refração
✓Velocidade de uma onda eletromagnética é
função do meio pela qual ela viaja
✓Vácuo
✓v = c
✓Ár, água, vidro e outros meios transparentes ou
parcialmente transparentes
✓v < c

Comunicação sem fio - reflexão
✓Ocorre quando um sinal encontra uma superfície
grande comparada ao comprimento de onda do
sinal
✓ Em ambientes fechados
✓Ondas se refletem em paredes e móveis
✓Em ambientes abertos
✓Ondas se refletem em prédios, casas, montanhas e
carros

Comunicação sem fio - espectro
✓Características de um sinal eletromagnético
dependem da sua frequência
✓Diversas faixas de frequência podem ser usadas

Espectro eletromagnético para telecomunicações (fonte: Stallings)

Comunicação sem fio - espectro
✓Espectro dividido em quatro partes principais
✓Hz a 1 GHz
✓1 GHz a 300 GHz
✓300 GHz e 400 THz
✓Acima de 400 THz
✓Rádio (termo comum)
✓De 3 kHz a 300 GHz

Comunicação sem fio - espectro
✓Transmissões cabeadas e rádio
✓De Hz a 1 GHz
✓Usada em pares trançados e cabos coaxiais
✓Usada em transmissões sem fio
✓Podem percorrer longas distâncias e penetrar
facilmente em prédios
✓Interferência é um problema
✓Licenciamento necessário
✓Ex.: rádio AM

Comunicação sem fio - espectro
✓Micro-ondas
✓De 1 a 300 GHz
✓Serve para transmissões ponto-a-ponto e difusão
✓Usadas em comunicações via satélite

Comunicação sem fio - espectro
Banda ISM nos Estados Unidos (fonte: Tanenbaum)

Comunicação sem fio - espectro
✓Infravermelho
✓De 3 x 10
## 11
a 4 x 10
## 14
## Hz
✓Pode ser usado em aplicações locais ponto-a-ponto
em áreas confinadas
✓Comunicação de curto alcance
✓Não penetra em paredes
✓É seguro
✓Sofre interferência da luz do dia
✓Não necessita de licença

Comunicação sem fio - espectro
✓Luz
✓Acima de 400 THz
✓Lasers usados
✓Não necessita de licença
✓Não atravessa chuva ou neblina espessa

Comunicação sem fio - antenas
✓Antena é um condutor elétrico ou um sistema de
condutores
✓Necessário para a transmissão e a recepção de sinais
através do ar
✓Na transmissão
✓Antena converte energia elétrica em energia
eletromagnética
✓Antena irradia essa energia no ar
✓Na recepção
✓Antena capta energia eletromagnética do ar
✓Antena converte essa energia em energia elétrica

Comunicação sem fio - antenas
✓Uma única antena pode ser usada para
transmissão e recepção
✓Antena irradia potência em todas as direções
✓Mas não apresenta o mesmo desempenho em todas
as direções
✓Em geral, quanto maior a frequência, mais
direcional é o feixe gerado pela antena
✓Antenas podem ser
✓Omnidirecionais
✓Direcionais

Comunicação sem fio - antenas
✓Omnidirecional
✓Maioria das antenas
✓Alcance de transmissão cobre uma área circular em
torno do transmissor
✓Duas estações se comunicando → estações na
vizinhança devem permanecer caladas
✓Para não haver interferência

Comunicação sem fio - antenas
✓Direcional
✓Pode minimizar o problema de interferência
✓Área coberta pode ser aproximada por um setor
circular
✓Antena gera um feixe focado
✓Reutilização espacial pode ser mais explorada
✓Ganhos de transmissão e de recepção são maiores
✓Alcance de transmissão é maior

Comunicação sem fio - antenas
Modos omni e direcionais de antenas (fonte: Rubinstein)

Comunicação sem fio - antenas
✓Padrão de irradiação
✓Maneira comum de caracterizar o desempenho de uma
antena
✓Representação gráfica das propriedades de irradiação
da antena
✓Normalmente representado com um corte em duas
dimensões
✓Tamanho real de um padrão de irradiação é arbitrário
✓O que importa é a distância em cada direção relativa à
posição da antena
✓Distância relativa determina a potência relativa
radiada na direção

Padrões de irradiação idealizados (fonte: Stallings)

Comunicação sem fio - antenas
✓Padrão de recepção
✓Equivalente ao padrão de irradiação na antena
receptora
✓Tipos de antenas
✓Isotrópica
✓Omnidirecional
✓Dipolos
✓Hertz (/2)
✓Comprimento da antena é metade do comprimento
de onda do sinal que pode ser transmitido de maneira
mais eficiente
✓Marconi (/4)
✓Parabólica

Antenas dipolos (fonte: Stallings)

Padrões de irradiação em três dimensões (fonte: Stallings)

Antena parabólica (fonte: Stallings)

Comunicação sem fio - antenas
✓Ganho
✓Medida da direcionalidade da antena
✓Geralmente definido como a potência em uma direção
particular comparada à produzida em qualquer direção
por uma antena omnidirecional perfeita (isotrópica)
✓Aumento em uma direção significa redução em outras
✓Não se refere a obter mais potência de saída do que
de entrada, mas sim à direcionalidade

Comunicação sem fio - problemas
✓Problemas de transmissão sem fio
✓Atenuação
✓Perda no espaço livre
✓Ruídos
✓Desvanecimento
✓Absorção atmosférica

Comunicação sem fio - atenuação
✓Potência de um sinal cai com a distância
✓Redução chamada de atenuação
✓Sinal recebido deve ter uma potência suficiente
para que o circuito do receptor possa detectá-lo
e interpretá-lo
✓Sinal muito forte pode sobrecarregar o circuito
✓Distorção
✓Sinal deve manter um nível suficientemente mais
alto do que o ruído para ser recebido sem erros

Comunicação sem fio - atenuação
✓Além de uma determinada distância, a
atenuação torna-se muito forte
✓Usam-se repetidores
✓Atenuação varia com a frequência
✓É maior nas frequências mais altas
✓Técnicas para equalizar a atenuação através de uma
banda de frequências são usadas

Comunicação sem fio - perda no espaço livre
✓Tipo particular de atenuação em transmissões
sem fio
✓Sinal se espalha conforme a distância aumenta
→ atenuação cada vez maior a medida que o
sinal se afasta da antena transmissora
✓Sinal se dispersa por uma área cada vez maior
## ✓L = P
t
## / P
r

## ✓L
dB
= 10 log (P
t
## / P
r
## )

Comunicação sem fio - ruídos
✓Alterações sofridas pelo sinal transmitido entre a
transmissão e a recepção
✓Quatro tipos principais
✓Térmico
✓Intermodulação
✓Diafonia (crosstalk)
✓Impulsivo

Comunicação sem fio - ruído térmico
✓Devido à agitação térmica dos elétrons
✓Uniformemente distribuído através do espectro
de frequências
✓Ruído branco

Comunicação sem fio - ruído por intermodulação
✓Devido ao compartilhamento de um mesmo meio
de transmissão entre sinais de diferentes
frequências
✓Produz sinais em uma frequência que é a soma
ou a diferença entre as frequências originais ou
entre múltiplos dessas frequências
✓Ocorre quando há não-linearidade no
transmissor, no receptor ou no sistema de
transmissão interveniente
✓Não-linearidade pode ser causada por
✓Mau funcionamento de componentes
✓Potência de sinal excessiva
✓Natureza dos amplificadores utilizados

Comunicação sem fio - diafonia
✓Linha cruzada como na telefonia
✓Pode ocorrer quando sinais indesejados são
recebidos por antenas de micro-ondas
✓Efeito dominante nas bandas ISM

Comunicação sem fio - ruído impulsivo
✓Consiste de pulsos ou picos irregulares de
ruídos de curta duração e relativamente grande
amplitude
✓Gerado por trovões, centelhamento de relés e
em lâmpadas fluorescentes e falhas no sistema
de comunicação

Comunicação sem fio - desvanecimento
✓Fading
✓Variação temporal da potência do sinal recebido
✓Causada pelo mudanças no meio de transmissão ou
no(s) caminho(s)
✓Em um ambiente fixo
✓Afetado por mudanças nas condições atmosféricas
✓Ex.: chuva (rainfall)
✓Em um ambiente móvel
✓Afetado pelas mudanças na localização relativa de
vários obstáculos

Comunicação sem fio - múltiplos caminhos
✓Sinal recebido pelo receptor é composto de
sinais vindo de diferentes direções e caminhos
✓Diferente das comunicações cabeadas
✓Mecanismos de propagação
✓Reflexão
✓Difração
✓Dispersão

Comunicação sem fio - reflexão
✓Ocorre quando um sinal encontra uma superfície
grande comparada ao comprimento de onda do
sinal
✓Sinais podem ser recebidos mesmo que não haja
visada direta

Comunicação sem fio - difração
✓Ocorre no canto de um corpo impenetrável que
obstrui a passagem e é grande quando
comparado ao comprimento de onda do sinal
✓Quando a onda encontra a quina, se propaga em
diferentes direções
✓Tendo a quina como fonte
✓Sinais podem ser recebidos mesmo que não haja
visada direta

Comunicação sem fio - dispersão
✓Também chamada espalhamento
✓Ocorre no canto de um corpo impenetrável que
obstrui a passagem e é pequeno ou de mesma
ordem de grandeza quando comparado ao
comprimento de onda do sinal
✓Quando a onda encontra a quina, se propaga
em diferentes direções
✓Tendo a quina como fonte
✓Sinais podem ser recebidos mesmo que não
haja visada direta

Exemplo de reflexão (R), dispersão (S) e difração (D)  (fonte: Stallings)

Comunicação sem fio - múltiplos caminhos
✓Propagação por múltiplos caminhos gera
múltiplas cópias do sinal
✓Fases podem atuar de modo construtivo ou destrutivo
✓Interferência intersimbólica pode ocorrer

Interferência intersimbólica  (fonte: Stallings)

Comunicação sem fio - absorção atmosférica
✓Vapor d’água e oxigênio contribuem para a
atenuação
✓Vapor d’água
✓Pico de atenuação em 22 GHz
✓Atenuação menor em frequências menores que 15
GHz
✓Oxigênio
✓Pico de atenuação em 60 GHz
✓Atenuação menor em frequências menores que 30
GHz

Comunicação sem fio - absorção atmosférica
✓Chuva e neblina (fog) causam a dispersão de
ondas que gera atenuação
✓Isso pode ser uma causa principal de perdas
✓Em áreas com muita chuva
✓Distâncias envolvidas devem ser pequenas ou
✓Bandas de frequências mais baixas devem ser
usadas