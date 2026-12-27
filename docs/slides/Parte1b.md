

Comunicação sem fio - modos de propagação
✓Sinal irradiado pode se propagar de três formas
✓Acima do solo (ground wave)
✓No céu (sky wave)
✓Através de visada direta

Bandas de frequências (fonte: Stallings)

Comunicação sem fio - modos de propagação
✓Acima do solo
✓Segue o contorno da terra
✓Pode-se propagar por distâncias consideráveis
✓Frequências até 3 MHz
✓Ondas sofrem difração na terra
✓Ondas são espalhadas pela atmosfera
✓Não penetram na atmosfera mais alta
✓Ex.: Rádio AM

Propagação acima do solo (fonte: Stallings)

Comunicação sem fio - modos de propagação
✓No céu
✓Sinal é refratado na ionosfera
✓Pode-se propagar por distâncias consideráveis através
de saltos entre a terra e a ionosfera
✓Frequências de 3 a 30 MHz
✓Ex.: Rádio-amador

Propagação no céu (fonte: Stallings)

Comunicação sem fio - modos de propagação
✓Visada direta
✓Antenas devem estar alinhadas
✓Comunicação via satélite – sinais acima de 30 MHz não
são refletidos na ionosfera
✓Comunicação no solo – antenas com linha de visada
efetiva devido à refração

Propagação através de visada direta (fonte: Stallings)

Comunicação sem fio - modos de propagação
✓Caso haja visada direta
✓Difração e dispersão possuem efeitos menores
✓Reflexão pode ter um impacto significativo
✓Caso não haja visada direta
✓Difração e dispersão são os meios primários de
recepção do sinal

Redes sem fio
✓Divididas em duas categorias
✓Redes com infraestrutura
✓Toda a comunicação é realizada através de um ponto de
acesso
✓Ex.: redes celulares

Redes infraestruturadas

Redes sem fio
✓Divididas em duas categorias (cont.)
✓Redes sem infraestrutura ou redes ad hoc
✓Estações se comunicam diretamente
✓Redes ad hoc de comunicação direta
✓Redes ad hoc de múltiplos saltos
✓Estações também se comportam como roteadores

Redes ad hoc

Rede ad hoc de múltiplos saltos

Redes ad hoc
✓Principais características
✓Auto-organização dinâmica
✓Topologia arbitrária e temporária
✓Vantagens
✓Grande flexibilidade
✓Podem ser formadas em lugares ermos
✓Baixo custo de instalação
✓Robustez
✓Podem resistir a catástrofes da natureza e a situações de
destruição por motivo de guerra

Redes ad hoc
✓Principais aplicações
✓Ambientes onde
✓Não há infraestrutura
✓A infraestrutura existente não é confiável

Redes sem fio
✓Não usam detecção de colisão como no
## CSMA/CD
✓Grande diferença da potência entre o sinal transmitido
e o sinal recebido
✓Difícil separação de sinal e ruído
✓Difícil separação do que é transmissão e o que é
recepção no transmissor
✓Sinal da estação transmissora tem potência bem
maior
✓Nem todas as estações escutam as outras
✓Ex.: colisão no transmissor não significa que houve
colisão no receptor
✓Atenuação grande e variável
✓Há também o problema do terminal escondido

Redes sem fio
Problema do terminal escondido

Redes sem fio
✓Problema do terminal escondido
✓Não importa a interferência no transmissor e sim no
receptor
✓Não usa CSMA puro

Redes sem fio
Problema do terminal exposto
B transmite para A e C quer transmitir para D

Métodos de acesso múltiplo
✓Baseados em disputa
## ✓MACA
## ✓MACAW
## ✓FAMA
## ✓CSMA/CA
✓Livres de disputa
✓Varredura (polling)
✓Reserva
## ✓TDMA
## ✓FDMA

## CSMA
✓Carrier Sense Multiple Access
✓Uso de detecção de portadora (sinal no meio)
✓Evita colisões
✓Duas ou mais estações transmitem ao mesmo tempo →
colisão

## MACA
✓Multiple Access with Collision Avoidance
✓Criado para redes sem fio
✓Não usa detecção de portadora
✓Detecção de portadora reduz colisões mas não as
elimina
✓Lida com o problema do terminal escondido
✓Usa quadros RTS e CTS

## MACA
✓Estação transmite um RTS para o destino
✓Request To Send
✓Quadro curto
✓Contém o comprimento (duração) do quadro de dados
que eventualmente será enviado em seguida
✓Estações vizinhas (no alcance de transmissão da
fonte) irão adiar as suas transmissões

## MACA
✓Destino responde com um CTS
✓Clear To Send
✓Também contém o comprimento (duração) do quadro
de dados
✓Quadro curto para que as estações vizinhas (no
alcance do destino) escutem a transmissão
✓Evitem transmitir enquanto o quadro de dados (grande)
estiver sendo enviado

## MACA
Uso de RTS e CTS para o problema do terminal escondido
## RTS

## MACA
Uso de RTS e CTS para o problema do terminal escondido
## CTSCTS

## MACA
Uso de RTS e CTS para o problema do terminal escondido
## Dados

## MACA
✓Ainda podem haver colisões
✓Envio de RTSs ao mesmo tempo e em outros casos
✓Colisão inferida através do não recebimento do
CTS em um tempo T
✓Retransmissão dos quadros após a
temporização aleatória
✓Recuo binário exponencial do Ethernet

## MACAW
✓MACA for Wireless
✓Uso de reconhecimento positivo
✓Diminuição do tempo de retransmissão dos quadros

## FAMA
✓Floor Acquisition Multiple Access
✓Utiliza a detecção de portadora e o mecanismo
de RTS/CTS
✓Para melhorar o acesso ao meio
✓MACA pode ainda ter problemas em relação a
terminais escondidos

## FAMA
Problema atacado pelo FAMA

## FAMA
✓Supondo que A e C tenham dados para
transmitir para B
✓A transmite um RTS para B
✓B transmite um CTS para A
✓C transmite um RTS para B
✓Pois dependendo dos atrasos de propagação, CTS de B
para A pode ter sido recebido em A, mas não em C
✓A começa a enviar dados para B → colisão com RTS
de C para B

## FAMA
✓Solução
✓Uso de intervalos de tempo entre uma recepção de um
quadro e a transmissão de outro
✓Intervalos chamados espaços entre quadros
✓Intervalos devem levar em consideração os atrasos de
propagação e de processamento
✓Intervalos devem ter um tamanho mínimo
✓Para garantir que todas as estações estão a par da
transmissão atual
✓No exemplo
✓Se B tivesse esperado um tempo antes de responder
com um CTS, o RTS de C teria chegado
✓Colisão de um quadro de controle com um quadro de
dados é mais severa

## CSMA/CA
✓Carrier Sense Multiple Access/Collision
## Avoidance
✓Combina características de
## ✓CSMA
## ✓MACA/MACAW
## ✓FAMA
✓Inclui um tempo aleatório
✓Para evitar colisões de estações que estavam
simultaneamente disputando o meio

## CSMA/CA
✓Escuta de portadora
✓Durante um tempo chamado intervalo entre quadros
✓Quanto menor o intervalo maior a prioridade
✓Não há delimitador de fim de quadro
✓Evita colisões
✓Tempo aleatório (backoff) entre transmissões
sucessivas de quadros
## ✓ACK
✓Informa que o quadro foi recebido corretamente
✓Recuperação de erros

## CSMA/CA

## CSMA/CA
✓Backoff
✓Escolhe-se um tempo aleatório entre 0 e um tempo
relativo à janela de contenção
✓Esse tempo é associado a um temporizador de backoff
✓Meio livre por mais de IFS → decrementa-se o
temporizador periodicamente
✓Temporizador para quando há alguma transmissão
✓Quando o temporizador chega a zero → transmite o
quadro
✓ACK não recebido → considera-se que houve colisão e
que o quadro deve ser retransmitido
✓Valor da janela de backoff começa com um valor
mínimo e a cada transmissão não sucedida é
aumentado

## CSMA/CA
✓Usado no IEEE 802.11

## Varredura
✓Estação controladora envia mensagens a outras
estações
✓Convidando-as a transmitir dados
✓Estações ao serem consultadas podem
transmitir dados
✓Ordem das consultas-convites é estabelecida
por uma lista armazenada na estação
centralizadora
✓Introduz um atraso de seleção
✓Usada no modo PCF do IEEE 802.11, no
Bluetooth e no IEEE 802.16

## Reserva
✓Estações reservam o direito de acessar o meio
compartilhado
✓Pedidos de reserva são enviados pelas estações
e são processados pela estação centralizadora
(caso exista) que escalona o posterior acesso ao
meio
✓Dependendo do protocolo, podem haver colisões de
pedidos
✓Usada no IEEE 802.16

## TDMA
✓Acesso múltiplo por divisão de tempo (Time
## Division Multiple Access)
✓Acesso múltiplo feito em função do tempo
✓Tempo é dividido em slots
✓Em cada slot somente uma estação pode
transmitir
✓Usado no IEEE 802.16

## FDMA
✓Acesso múltiplo por divisão de frequência
(Frequency Division Multiple Access)
✓Acesso múltiplo feito em função da frequência
✓Cada estação está associada a uma banda de
frequência diferente

## Multiplexação
✓Também tem por objetivo compartilhar o meio
físico
✓Divisão do meio ocorre na camada física
✓Pode ser classificada em função da variável
usada para separar as fontes
✓Multiplexação por divisão de tempo (Time Division
Multiplexing - TDM)
✓Usada no IEEE 802.16
✓Multiplexação por divisão de frequência (Frequency
Division Multiplexing - FDM)

## Multiplexação
Multiplexação por divisão de tempo (fonte: Stallings)

## Multiplexação
Multiplexação por divisão de frequência (fonte: Stallings)

## Duplexação
✓Comunicação entre duas estações pode ser
classificada em
✓Unidirecional (simplex) → único sentido
✓Bidirecional alternado (half-duplex) → dois sentidos,
porém não simultaneamente
✓Bidirecional simultâneo (full-duplex) → dois sentidos,
simultaneamente

## Duplexação
✓Pode ser classificada em função da variável
usada para separar as fontes
✓Duplexação por divisão de tempo (Time Division
Duplexing - TDD)
✓Usada no Bluetooth e no IEEE 802.16
✓Duplexação por divisão de frequência (Frequency
Division Duplexing - FDD)
✓Usada no IEEE 802.16
✓Tipo especial de multiplexação