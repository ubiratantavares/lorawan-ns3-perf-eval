

Camada física
✓Criadas diversas extensões da norma
✓Modificam a camada física do padrão original
✓Extensões propostas em documentos separados
✓Alteram partes do padrão IEEE 802.11 de 1999 e
introduzem novas funcionalidades
✓Camada composta por duas subcamadas
✓Subcamada de convergência
✓Physical Layer Convergence Procedure (PLCP)
✓Subcamada dependente do meio físico (PMD)

Camada física - PMD
✓Uso da banda ISM nas faixas de 2,4 e 5 GHz
✓Industrial, Scientific, and Medical
✓Exceto para infravermelho
✓Não exige licenciamento
✓Disponível no mundo todo
✓Problemas de interferência em 2,4 GHz
✓Portões de garagem
✓Telefones sem fio
✓Fornos de microondas

Camada física - PMD
## ✓802.11 (1997)
✓Infravermelho a 1 e 2 Mbps
✓FHSS a 1 e 2 Mbps
✓DSSS a 1 e 2 Mbps
## ✓802.11b (1999)
✓DSSS a 1, 2, 5,5 e 11 Mbps
## ✓802.11a (1999)
✓OFDM a 6, 9, 12, 18, 24, 36, 48 e 54 Mbps

Camada física - PMD
## ✓802.11g (2001)
✓ERP-DSSS e ERP-CCK a 1, 2, 5,5 e 11 Mbps
✓ERP-OFDM a 6, 9, 12, 18, 24, 36, 48 e 54 Mbps
✓ERP-PBCC a 22 e 33 Mbps
✓Não muito utilizado
## ✓DSSS-OFDM
✓Cabeçalho usa DSSS e dados usam OFDM
✓Não muito utilizado

Camada física
✓Técnicas de transmissão
✓Infravermelho (802.11)
✓FHSS em 2,4 GHz (802.11)
✓DSSS em 2,4 GHz (802.11)
✓HR-DSSS (802.11b)
✓OFDM em 5 GHz (802.11a)
✓OFDM em 2,4 GHz (802.11g)

Camada física - infravermelho
## ✓802.11
✓Comprimentos de onda de 850 a 950 nm
✓Alcance de 10 a 20 m
✓Recepção por visada direta ou transmissões
refletidas

Camada física - infravermelho
✓Codificação
## ✓16-PPM
✓4 bits de dados → 16 símbolos
## ✓4-PPM
✓2 bits de dados → 4 símbolos
✓Unidade básica de transmissão (slot) corresponde a
uma da M posições de um pulso → 250 ns
## Fonte: Rubinstein

Camada física - infravermelho
✓Problemas
✓Interferência da luz do dia
✓Não atravessa paredes
✓Taxas de transmissão baixas
## ✓1 Mbps
## ✓2 Mbps
✓Não é muito utilizada

Camada física - FHSS
## ✓802.11
✓Banda total dividida em canais de 1 MHz
✓Tempo em cada canal (dwell time) é de 390
unidades de tempo (quase 0,4 s)
✓26 sequências de saltos ortogonais
✓Padronizadas
✓Adesão a rede
✓Quadros de sinalização incluem
✓Estampa de tempo
✓Elemento de conjunto de parâmetros FH
✓Número do padrão de saltos
✓Índice de saltos

Camada física - FHSS
✓Modulação
✓2-GFSK (obrigatória)
✓1 bit de dados → 1 símbolo
## ✓4-GFSK
✓2 bits de dados → 1 símbolo
## Fonte: Rubinstein

Camada física - FHSS
✓Cabeçalho transmitido a 1 Mbps
✓Todas as estações podem compreender os quadros
✓Taxas de transmissão baixas

Camada física - DSSS
## ✓802.11
✓Código de 11 bits chamado código de Barker
## ✓{+1, -1, +1, +1, -1, +1, +1, +1, -1, -1, -1}
✓Tolerante ao problema dos múltiplos caminhos
✓14 canais de 22 MHz
✓11 nos EUA

Camada física - DSSS
✓Modulação
## ✓DBPSK
✓1 bit de dados → 1 símbolo
## ✓DQPSK
✓2 bit de dados → 1 símbolo
## Fonte: Rubinstein

Camada física - DSSS
✓Cabeçalho transmitido a 1 Mbps
✓Taxas de transmissão baixas

Camada física - HR-DSSS
✓High Rate DSSS
## ✓802.11b
✓Difícil distinguir entre um número maior de fases
✓Problema dos múltiplos caminhos
✓Sofisticação e custo da eletrônica

Camada física - HR-DSSS
✓Solução → 8-chip Complementary Code Keying
## (CCK)
✓Palavras de código de 8-chips
✓Não usa mais o código de Barker
✓Codifica 4 ou 8 bits de dados
✓Palavra de código não é fixa
✓Derivada dos bits de dados e de um gerador de chipping
✓Taxa de símbolos de 1,375 Msps
✓11 Mcps (chips por segundo)
✓Duração do símbolo corresponde a 8 chips
✓Modulação
## ✓DBPSK
## ✓DQPSK

Camada física - HR-DSSS
✓CCK a 5,5 Mbps
✓4 bits de dados → 1 símbolo
✓CCK a 11 Mbps
✓8 bits de dados → 1 símbolo

Camada física - HR-DSSS
✓Cabeçalhos transmitidos a 1 Mbps
✓Compatibilidade com o padrão anterior
✓Taxas básicas
## ✓1 Mbps
## ✓2 Mbps
✓Envio de quadros de controle, em difusão ou em
difusão seletiva
✓Infraestruturada → uma das taxas básicas
✓Ad hoc → 1 Mbps
✓Taxas de dados
## ✓5,5 Mbps
## ✓11 Mbps

Camada física - HR-DSSS
✓Taxas de dados

Camada física - IEEE 802.11b
Canais do IEEE 802.11b (EUA)
## Fonte: Rubinstein

Camada física - OFDM
## ✓802.11a
✓52 subportadoras
✓48 de dados
✓Canais de 16,6 MHz
✓Modulação
## ✓BPSK
✓1 bit de dados → 1 símbolo
## ✓QPSK
✓2 bits de dados → 1 símbolo
## ✓16-QAM
✓4 bits de dados → 1 símbolo
## ✓64-QAM
✓6 bits de dados → 1 símbolo

Camada física - OFDM
## ✓FEC
✓Taxas 1/2, 2/3 ou 3/4
✓Relação de bits de dados pelo total de bits
✓Duração de um símbolo
✓4 s (3,2 s + 0,8 s de intervalo de guarda entre
símbolos) → taxa de símbolos 250 ksps

Camada física - OFDM
✓Taxas de dados obrigatórias
## ✓6 Mbps
## ✓12 Mbps
## ✓24 Mbps
✓ACK enviado geralmente a 24 Mbps
## Fonte: Rubinstein

Camada física - IEEE 802.11a
Canais do IEEE 802.11a (EUA)
## Fonte: Rubinstein

Camada física - OFDM
✓Não é compatível com os padrões anteriores
✓Utiliza uma faixa de frequências diferente

Camada física - OFDM
## ✓802.11g
✓ERP-OFDM (Extended Rate PHY - OFDM)
✓Idem OFDM do 802.11a
## Fonte: Rubinstein

Camada física - OFDM - IEEE 802.11g
✓Taxas de dados obrigatórias
## ✓6 Mbps
## ✓12 Mbps
## ✓24 Mbps
✓(Além de 1, 2, 5,5 e 11 Mbps para manter a
compatibilidade com o 802.11b)
✓Taxa máxima
## ✓54 Mbps

Camada física - IEEE 802.11g
Canais do IEEE 802.11g (EUA)
## Fonte: Rubinstein

Camada física - PLCP
✓Diferentes procedimentos definidos para cada
extensão do IEEE 802.11
✓PPDUs
✓PDUs do PLCP
✓Algumas extensões possuem PPDUs
✓Curtas
✓Aumento da eficiência
✓Longas
✓Manutenção da compatibilidade com os padrões
anteriores
✓Exemplos a seguir

PPDU longa 802.11b HR-DSSS 11 Mbps
✓Preâmbulo (18 octetos)
✓SYNC (128 bits)
✓Sincronização
✓SFD (16 bits)
✓Delimitador de início de quadro
## Fonte: Rubinstein

PPDU longa 802.11b HR-DSSS 11 Mbps
✓Cabeçalho (6 octetos)
✓Sinal (8 bits)
✓Define a taxa de transmissão utilizada para a PSDU
✓Serviço (8 bits)
✓Indica o tipo de modulação e outras características
✓Comprimento (16 bits)
✓Tempo de transmissão em microssegundos
## Fonte: Rubinstein

PPDU longa 802.11b HR-DSSS 11 Mbps
✓Cabeçalho (cont.)
✓CRC (16 bits)
✓Protege os campos sinal, serviço e comprimento
## ✓PSDU
✓Enviada a 1, 2, 5,5 ou 11 Mbps
## Fonte: Rubinstein

PPDU 802.11g ERP-OFDM 54 Mbps
✓Preâmbulo
✓Sincronização
✓Sinal (24 bits)
✓Taxa (4 bits)
✓Reservado (1 bit)
✓Comprimento (12 bits)
✓Tamanho em octetos
## Fonte: Rubinstein

PPDU 802.11g ERP-OFDM 54 Mbps
✓Sinal (cont.)
✓Paridade (1 bit)
✓Tail (6 bits)
✓Colocados em zero
✓Dados
✓Serviço (16 bits)
## ✓PSDU
## Fonte: Rubinstein

PPDU 802.11g ERP-OFDM 54 Mbps
✓Dados (cont.)
✓Tail (6 bits)
✓Colocados em zero
✓Enchimento
✓Pode ser necessário para completar o número de bits de
um símbolo OFDM
## Fonte: Rubinstein

## Temporizações
✓SIFS = RxRFDelay + RxPLCPDelay +
MACProcessingDelay + RxTxTurnaroundTime
✓Tempo do fim do recebimento de um quadro ao
começo do envio de outro
✓RxRFDelay → tempo entre o fim do último símbolo e uma
PMD-DATA.indication
✓RxPLCPDelay → tempo para entregar dados ao MAC
✓MACProcessingDelay → tempo para processar o quadro
e preparar uma resposta
✓RxTxTurnaroundTime → tempo máximo para trocar de
recepção para transmissão

## Temporizações
✓SlotTime = CCATime + RxTxTurnaroundTime +
AirPropagationTime + MACProcessingDelay
✓Tempo para o quadro ser escutado por todos em um
mesmo slot
✓CCATime → tempo mínimo de detecção de portadora
✓RxTxTurnaroundTime → tempo máximo para trocar de
recepção para transmissão
✓AirPropagationTime → tempo (máximo) que o sinal leva
do transmissor ao receptor
✓MACProcessingDelay → tempo para processar o quadro
e preparar uma resposta
✓DIFS = SIFSTime + 2 x SlotTime
✓PIFS = SIFSTime + SlotTime

IEEE 802.11e
## ✓2005
✓Suporte a Qualidade de Serviço (QoS) na
subcamada MAC
✓Seguindo a abordagem do DiffServ
✓802.11 original
✓Serviço de melhor esforço
✓Parte do tempo de acesso ao meio desperdiçada com
✓Fragmentações
✓Espaços entre quadros
✓Reconhecimentos

IEEE 802.11e
✓Objetivo
✓Prover suporte a aplicações que precisam de QoS
✓Voz, áudio e vídeo
✓Define uma função de acesso chamada HCF
✓Hybrid Coordination Function
✓HCF inclui
✓Mecanismo de acesso baseado em contenção
✓Enhanced Distributed Channel Access - EDCA
✓Mecanismo controlado de modo centralizado
✓HCF Controlled Channel Access - HCCA

IEEE 802.11e
✓Tratamento diferenciado para classes de tráfego
(Traffic Classes - TCs) com diferentes requisitos
✓Diferença para redes IEEE 802.11
✓QSTAs → QoS enhanced Stations
✓QAP → QoS enhanced Access Point
✓QBSS → QoS enhanced BSS

IEEE 802.11e
✓Oportunidade de transmissão (Transmission
Opportunity - TXOP)
✓Intervalo de tempo limitado no qual a estação tem o
direito de transmitir uma série de quadros
✓Definida através de um tempo de início e de uma
duração máxima

IEEE 802.11e - EDCA
✓QoS baseada na prioridade de acesso ao meio
✓Diferenciação através de
✓Variação da quantidade de tempo que uma estação
escuta o meio livre antes do backoff ou da transmissão
✓Tamanho da janela de contenção a ser usada no
backoff
✓Duração da transmissão de uma estação após obter o
meio

IEEE 802.11e - EDCA
✓Oito prioridades
✓Seguindo o padrão IEEE 802.1D
✓Quatro instâncias da função de coordenação
✓Executadas em paralelo
✓Como se fossem MACs virtuais
✓Associadas a categorias de acesso (Access Categories
- ACs)
✓ACs identificam
✓Tráfego de fundo
✓Melhor esforço
✓Voz
✓Vídeo

IEEE 802.11e - EDCA
✓Diferenciação na prioridade entre as ACs dada
através de diferentes valores de parâmetros
## ✓AIFS
✓Arbitration Inter-Frame Space
✓Menor tempo entre o meio livre e o começo da
transmissão de um quadro ou do backoff
✓Equivale ao DIFS do DCF
## ✓CW
min
## ✓CW
max
✓Limite de TXOP

IEEE 802.11e - EDCA
✓ACs competem entre si pelas TXOPs e realizam
backoff de forma independente
✓Duas ou mais ACs podem ter seus temporizadores
expirados ao mesmo tempo
✓Estação resolve internamente esses conflitos
✓TXOP para a AC de maior prioridade
✓Outra(s) faz(em) backoff
✓Ganhadora pode transmitir o(s) quadro(s)
✓Escolha dos parâmetros geralmente associada
ao QAP
✓Valores padrões podem ser usados quando não há
## QAP

IEEE 802.11e - EDCA
Valores padrões para o DSSS e o HR-DSSS
AIFS = SIFSTime + AIFSN x SlotTime
## Fonte: Rubinstein

IEEE 802.11e - HCCA
✓Permite a reserva de TXOPs junto ao
coordenador híbrido (HC)
✓Semelhante ao PCF
✓Contudo
✓Varredura com QoS pode ocorrer durante o período de
disputa
✓Escalonamento de pacotes baseado nas especificações
dos tráfegos admitidos

IEEE 802.11e
✓Outras funcionalidades
✓Reconhecimento de blocos
✓Block Ack
✓Agregação de diversos reconhecimentos em um quadro
✓Aumenta a eficiência do meio
✓Dois tipos
✓Imediato
✓Atrasado
✓Não utilização de reconhecimentos
✓No Ack
✓Estabelecimento de enlace direto
✓Direct-Link Setup - DLS
✓Usa um enlace entre duas estações que não passa pelo
ponto de acesso

IEEE 802.11e - quadro de dados
✓Quadro de dados modificado
✓Inclusão do campo controle de QoS (2 octetos)
✓Categoria de tráfego do quadro
✓Tipo de ACK utilizado
✓Limite de TXOP
✓Outros
## Fonte: Rubinstein

IEEE 802.11i
## ✓2004
✓Novos mecanismos de segurança em
criptografia e distribuição de chaves
✓Criptografia
## ✓TKIP
## ✓CCMP

IEEE 802.11i - TKIP
✓Temporal Key Integrity Protocol
✓Opcional
✓Inicialmente chamado WEP2
✓Baseado no WEP
✓Implementado por software
✓Mantém a arquitetura e a operação básica do
## WEP
✓Com algumas alterações

IEEE 802.11i - TKIP
✓Principais alterações em relação ao WEP
✓Usa várias chaves mestras
✓Usa chaves temporárias derivadas das chaves mestras
para encriptar os quadros
✓Usa o número de sequência do quadro
✓Aumenta o IV para 48 bits
✓Usa gerenciamento de chaves para atualizar as chaves
mestras de maneira segura
✓Usa um novo código de integridade de mensagem
chamado Michael no lugar do CRC-32

IEEE 802.11i - CCMP
✓Protocolo CTR com CBC-MAC
✓CTR (Counter Mode) para privacidade
✓CBC-MAC (Cipher-Block Chaining with Message
Authentication Code) para autenticação e integridade
✓Baseado no modo CCM do algoritmo de
criptografia AES
✓Com chave e tamanho de bloco de 128 bits
## ✓CCM
✓Requer uma nova chave temporal para cada quadro
✓Usa um número de pacote
✓Equivalente ao número de sequência do TKIP