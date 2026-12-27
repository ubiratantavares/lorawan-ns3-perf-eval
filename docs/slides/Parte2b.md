

Mecanismo PCF
✓Opcional
✓Usado para tráfegos de tempo real
✓Coordenador de ponto (no ponto de acesso)
consulta cada estação
✓Transmissão sem contenção
✓Tempo de acesso dividido em períodos de
superquadros
✓Período livre de contenção (Contention Free Period -
## CFP)
✓Período de contenção (Contention Period - CP)
✓Usa o DCF

Mecanismo PCF - CFP
✓Coordenador de ponto faz consultas (polling)
✓Cada estação só pode transmitir quando receber
uma consulta
✓Geralmente as estações recebem dados quando
são consultadas
✓No fim do CFP começa um CP
## Fonte: Rubinstein

Mecanismo PCF
✓Coordenador inicia e controla o CFP
✓Coordenador escuta o meio livre por PIFS
✓Point Coordination InterFrame Space
## ✓SIFS < PIFS < DIFS
✓Início de um CFP
✓Difusão de um sinal de beacon
## ✓CFP
maxduration
adicionada aos respectivos NAVs

Mecanismo PCF
✓CFP pode terminar através do envio de um CF
end

pelo coordenador
✓Por exemplo quando a rede está com pouca carga
✓Início de um CFP pode ser adiado
✓Transmissão no modo DCF
✓Duração do CFP muda
## Fonte: Rubinstein

Mecanismo PCF
✓Chega a vez de uma estação transmitir
✓Coordenador envia um quadro de dados (se existir)
dentro de um quadro de consulta (piggyback)
✓Resposta
✓ACK após SIFS (com dados se for o caso)

Mecanismo PCF
## ...

Mecanismo PCF
## ...

Mecanismo PCF
✓Após transmitir a todas as estações de uma lista
de consultas, coordenador pode enviar quadros
a qualquer estação
✓Se ainda houver tempo
✓Estações pedem para entrar na lista de
consultas através de quadros de pedidos de
associação com o ponto de acesso
✓Pedidos incluem um campo que indica se a estação é
capaz de responder a enquetes durante o CFP

Mecanismo PCF
✓Problemas
✓Geração de atraso indesejado
✓Diminuição do CFP quando uma estação continua
transmitindo após o tempo previsto para o superquadro
✓Limitação da duração máxima do CFP que pode provocar
o adiamento de uma transmissão para o próximo CFP
✓Sobrecarga devido ao polling

## Fragmentação
✓Diminui a probabilidade de erros
✓Suporte para a fragmentação de quadros em
transmissões ponto-a-ponto e remontagem do
quadro
✓Receptores devem ter suporte a fragmentação
✓Fragmentação é opcional nos transmissores
✓Fragmentation
threshold

## Fragmentação
✓Fragmentos enviados em rajada
✓Se não houver interrupção devido a limitação de
ocupação do meio na camada física
✓Fragmento enviado SIFS após o ACK do fragmento
anterior
✓Duração nos quadros RTS e CTS (caso utilizados)
✓Indica o tempo necessário para a recepção do ACK do
próximo fragmento
✓Duração nos quadros de dados e ACK
✓Indica a duração total do próximo fragmento e do ACK
✓Fragmentos enviados como quadros individuais
no CFP

## Fragmentação
Exemplo de fragmentação no IEEE 802.11
## Fonte: Rubinstein

## Fragmentação
Exemplo de fragmentação com RTS e CTS no IEEE 802.11
## Fonte: Rubinstein

## Quadros
✓Transmitido em taxa variável
✓Dados
✓Transmitidos em uma taxa básica
## ✓RTS
## ✓CTS
## ✓ACK

Quadro de dados
✓Controle de quadro (2 octetos)
✓Subdividido em 11 campos
✓Versão (2 bits)
✓Tipo (2 bits)
✓Dados
✓Controle
✓Gerenciamento
✓Subtipo (4 bits)
✓Função do quadro
## Fonte: Rubinstein

Quadro de dados
✓Controle de quadro (cont.)
✓Para DS (1 bit)
✓Quadro destinado ao sistema de distribuição
✓De DS (1 bit)
✓Quadro deixando o sistema de distribuição
✓MF (1 bit)
✓Mais fragmentos do quadro
✓Repetir (1 bit)
✓Retransmissão de um quadro
## Fonte: Rubinstein

Quadro de dados
✓Controle de quadro (cont.)
✓Potência (1 bit)
✓Transmissor está no modo dormindo
✓Mais (1 bit)
✓Transmissor tem mais quadros para o receptor
✓WEP (1 bit)
✓Ordem (1 bit)
✓Sequência de quadros deve ser processada em ordem
## Fonte: Rubinstein

Quadro de dados
✓Duração (2 octetos)
✓Tempo de ocupação pelo quadro e sua confirmação
✓Usado no NAV
✓Endereço 1 ( 6 octetos)
✓Receptor físico
✓Endereço 2 (6 octetos)
✓Transmissor físico
✓Endereço 3 (6 octetos)
✓Lógico
## Fonte: Rubinstein

Quadro de dados
✓Sequência (2 octetos)
✓Número de sequência de quadro (12 bits)
✓Número de sequência de fragmento (4 bits)
✓Endereço 4 (6 octetos)
✓Lógico
✓Dados
✓Não precisa de tamanho mínimo
✓Tamanho máximo de 2312 octetos
✓CRC (4 octetos)
## Fonte: Rubinstein

Quadro de dados
✓Endereçamento
✓Ad Hoc
✓De DS = 0
✓Para DS = 0
✓Endereços DA, SA, BSSID
✓Infraestruturada, de PA
✓De DS = 1
✓Para DS = 0
✓Endereços DA, BSSID, transmissor lógico
✓Infraestruturada, para PA
✓De DS = 0
✓Para DS = 1
✓Endereços BSSID, SA, receptor lógico

Quadro de dados
✓Endereçamento (cont.)
✓Infraestruturada, dentro do DS sem fio
✓De DS = 1
✓Para DS = 1
✓Endereços RA, TA, DA, SA

## Endereçamento
Exemplo de endereçamento (fonte: Kurose)

Quadro RTS
✓Controle de quadro
✓Duração
✓Tempo em microssegundos para enviar CTS, dados e
## ACK
## ✓RA
✓Endereço de destino
## Fonte: Rubinstein

Quadro RTS
## ✓TA
✓Endereço de origem
## ✓FCS
## ✓CRC
## Fonte: Rubinstein

Quadro CTS
✓Controle de quadro
✓Duração
✓Tempo em microssegundos para enviar dados e ACK
## ✓RA
✓Endereço de destino
## ✓FCS
## ✓CRC
## Fonte: Rubinstein

Quadro ACK
✓Controle de quadro
✓Duração
✓0 se MF = 0 no quadro de dados anterior
✓Tempo em microssegundos para enviar dados e ACK
se MF = 1 no quadro de dados anterior
## ✓RA
✓Endereço de destino
## ✓FCS
## ✓CRC
## Fonte: Rubinstein

Quadro CF-Poll
✓Controle de quadro
✓Duração
## ✓DA
## ✓BSSID
## ✓SA
✓Sequência
✓Dados (pode não conter)
## ✓FCS
## Fonte: Rubinstein

Quadros CF-End ou CF-End+ACK
✓Controle de quadro
✓Duração
## ✓0
## ✓RA
✓Endereço de difusão
## ✓BSSID
## ✓FCS
## Fonte: Rubinstein

Mobilidade na mesma sub-rede IP
Exemplo de mobilidade (fonte: Kurose)

## Segurança
✓Talvez o tópico mais importante para aceitação
das redes sem fio
✓IEEE 802.11 apresenta graves furos de
segurança

Segurança - WEP
✓Wired Equivalent Privacy
✓Provou-se menos seguro do que anteriormente
previsto
✓Segurança
✓Privacidade → criptografia
✓Integridade → CRC
✓Transmissor e receptor compartilham uma chave
secreta de 40 ou 104 bits
✓Vetor de inicialização (IV) de 24 bits
✓Algoritmo de integridade → CRC-32

Segurança - WEP
## Encriptação
## Fonte: Rubinstein

Segurança - WEP
## Decriptação
## Fonte: Rubinstein

Segurança - WEP
✓Problemas
✓Reutilização e o envio em texto claro dos IVs
✓Ou-exclusivo de duas ou mais mensagens que usaram
um mesmo IV → pode-se obter as mensagens originais
✓Se uma das mensagens for conhecida, pode-se
obter a(s) outra(s)
✓Uso de uma única chave secreta sem mecanismos de
distribuição de chaves
✓Se a chave fosse modificada de tempos em tempos seria
mais difícil
✓Atacante pode modificar a mensagem original,
recalcular o CRC e modificá-lo para a mensagem
passar pela verificação de integridade

Segurança - WEP
✓Solução
✓IEEE 802.11i