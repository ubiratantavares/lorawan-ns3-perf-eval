# Termos Técnicos: Redes LoRaWAN, Avaliação de Desempenho e Engenharia de Simulação

Este documento especifica, de forma clara e concisa, os termos técnicos que fundamentam o estudo de avaliação de desempenho de redes LoRaWAN no simulador ns-3. A terminologia está organizada em cinco eixos complementares — arquitetura de rede, camada física, controle de acesso ao meio, metodologia estatística e engenharia de software — permitindo consulta direta entre a teoria de comunicações sem fio e a implementação da plataforma experimental.

## 1. Ecossistema IoT, LPWAN e Arquitetura em Estrela do LoRaWAN

As redes de sensores sem fio voltadas a aplicações urbanas e industriais demandam conectividade de longo alcance com baixíssimo consumo energético. Os termos abaixo definem o ecossistema, os padrões e os elementos arquiteturais que compõem essa infraestrutura.

* **Internet of Things (IoT) / Internet das Coisas:** Paradigma de conectividade que interliga sensores, dispositivos e atuadores embarcados em objetos do cotidiano à rede, viabilizando aplicações como cidades inteligentes, agricultura, medição inteligente e monitoramento industrial com dispositivos de baixa complexidade e custo reduzido.

* **Low Power Wide Area Networks (LPWAN) / Redes de Longa Distância e Baixa Potência:** Categoria de tecnologias de comunicação sem fio projetada para interconectar dispositivos alimentados por bateria ao longo de grandes áreas de cobertura (vários quilômetros), operando com baixas taxas de transmissão e autonomia energética de anos.

* **massive Machine-Type Communications (mMTC):** Cenário de comunicação massiva entre máquinas caracterizado pela implantação simultânea de milhares de dispositivos finais por estação rádio-base, impondo elevada demanda sobre faixas de frequência não licenciadas (como 868 MHz, 915 MHz e 2,4 GHz) e alta contenção de acesso.

* **LoRa Alliance:** Organização e consórcio aberto de empresas responsável pela padronização, desenvolvimento e manutenção da especificação aberta do protocolo LoRaWAN e de seu gerenciamento de rede.

* **Long Range (LoRa):** Tecnologia de camada física (PHY) patenteada pela Semtech Corporation, projetada para comunicações LPWAN de longo alcance e baixo consumo energético por meio de modulação por espalhamento espectral.

* **LoRaWAN:** Protocolo aberto de camada de enlace e Controle de Acesso ao Meio (MAC) desenvolvido pela LoRa Alliance sobre a camada física LoRa, definindo a arquitetura de rede, as classes de operação dos dispositivos (A, B e C), a adaptação de taxa e a segurança ponta a ponta.

* **Industrial, Scientific and Medical (ISM):** Faixas de frequência do espectro radioelétrico não licenciadas e de uso livre para fins industriais, científicos e médicos (como 433 MHz e 868 MHz na Europa, e 915 MHz nas Américas), sujeitas a limites regulatórios de potência e ocupação temporal.

* **Star-of-stars / Estrela de Estrelas** *(referida como "start-of-starts")*:** Topologia centralizada adotada pelo LoRaWAN na qual os dispositivos finais comunicam-se em salto único diretamente com um ou mais gateways, que por sua vez encaminham os quadros recebidos a um servidor de rede central.

* **End Devices (EDs) / Nós Finais:** Dispositivos terminais (sensores ou atuadores IoT), tipicamente alimentados por bateria, que geram e transmitem quadros de dados sem fio para os gateways e recebem eventuais comandos de controle em janelas de recepção definidas pela sua classe de operação.

* **Gateways (GWs):** Pontos de acesso intermediários (concentradores) equipados com múltiplos demoduladores paralelos que atuam como pontes bidirecionais transparentes, convertendo pacotes recebidos na interface de rádio LoRa em pacotes encapsulados para encaminhamento ao servidor de rede.

* **IP/Ethernet:** Pilha de protocolos e tecnologia de rede de alta capacidade utilizada no enlace de retorno (*backhaul*) para interconectar os gateways ao servidor de rede central de forma confiável e transparente.

* **Network Server (NS) / Servidor de Rede:** Elemento central de inteligência da arquitetura LoRaWAN responsável por autenticar dispositivos, verificar integridade, deduplicar pacotes recebidos por múltiplos gateways, encaminhar cargas úteis ao servidor de aplicação e gerenciar parâmetros de rádio (como o ADR).

* **Uplink:** Fluxo de comunicação ascendente enviado pelo dispositivo final (*End Device*) em direção ao gateway e ao servidor de rede.

* **Downlink:** Fluxo de comunicação descendente enviado pelo servidor de rede, através do gateway, para o dispositivo final — na Classe A, restrito a duas janelas curtas de recepção (RX1 e RX2) abertas logo após cada transmissão de *uplink*.

* **QoS (Quality of Service / Qualidade de Serviço):** Conjunto de requisitos e garantias de desempenho da comunicação — como taxa de entrega de pacotes, latência, *jitter* e eficiência energética — críticos para atender às exigências das aplicações sobre a rede.

## 2. Camada Física (PHY), Modulação CSS e Parâmetros de Enlace

O desempenho da comunicação no meio sem fio é governado pelas propriedades da modulação por *chirp*, pelas restrições regulatórias do espectro compartilhado e pelas métricas de qualidade do sinal recebido.

* **Chirp Spread Spectrum (CSS) / Chaveamento de Frequência Contínuo:** Técnica de modulação por espalhamento espectral utilizada na camada física LoRa que codifica informações em pulsos (*chirps*) cuja frequência varia linearmente ao longo do tempo por toda a largura de banda do canal, conferindo alta robustez contra ruído, atenuação e desvanecimento multitrajeto.

* **Spreading Factors (SF7 a SF12) / Fatores de Espalhamento:** Parâmetro da modulação CSS que define o número de *chips* por símbolo ($2^{\text{SF}}$) e estabelece o compromisso entre taxa de bits, alcance e imunidade ao ruído: quanto maior o SF (de SF7 até SF12), maior a sensibilidade e o alcance, porém menor a taxa de dados e maior o tempo de transmissão no ar.

* **Time-on-Air (ToA) / Duração dos Pacotes no Ar:** Tempo total que um quadro LoRa (preâmbulo e carga útil) permanece ocupando o canal de rádio durante a transmissão; cresce exponencialmente com o aumento do Fator de Espalhamento, elevando a probabilidade de colisões em redes densas.

* **Duty Cycle / Tempo de Ocupação no Ar:** Restrição regulatória aplicada às sub-bandas ISM (como o limite de 1% na sub-banda g1 de 868 MHz na Europa) que limita a fração máxima de tempo em que um dispositivo ou gateway pode transmitir, bloqueando temporariamente novos envios na camada MAC após o esgotamento da janela permitida.

* **Signal-to-Noise Ratio (SNR) / Relação Sinal-Ruído:** Razão entre a potência do sinal desejado recebido e a potência do ruído de fundo do canal, utilizada pelo servidor de rede para avaliar a qualidade do enlace e ajustar parâmetros no algoritmo ADR.

* **Signal-to-Interference-plus-Noise Ratio (SINR) / Relação Sinal-Interferência-mais-Ruído:** Razão entre a potência do sinal desejado e a soma da potência de ruído térmico com a potência de sinais interferentes simultâneos (de mesmo SF ou de SFs distintos devido à quase-ortogonalidade), determinando a probabilidade de erro de bit e a decodificação correta do quadro.

* **Capture Effect / Efeito de Captura:** Fenômeno físico no qual o receptor consegue demodular corretamente um quadro mesmo durante a ocorrência de transmissões simultâneas colidentes no mesmo canal e SF, desde que a diferença de potência entre o sinal mais forte e os interferentes supere o limiar de captura do rádio.

## 3. Camada MAC, Acesso ao Meio e Mecanismos da Literatura

Além da operação padrão baseada em acesso aleatório assíncrono, a literatura propõe mecanismos de adaptação de taxa, detecção de portadora, escalonamento temporal, teoria dos jogos e encaminhamento por múltiplos saltos para mitigar colisões e ampliar a confiabilidade.

* **Medium Access Control (MAC) / Controle de Acesso ao Meio:** Subcamada de enlace responsável por coordenar como múltiplos dispositivos compartilham o meio físico sem fio, gerenciando temporizações de transmissão, janelas de recepção, *duty cycle* e comandos de controle de rede.

* **ALOHA:** Protocolo clássico de acesso aleatório assíncrono empregado pela Classe A do LoRaWAN, no qual o dispositivo transmite seus dados imediatamente ao gerá-los, sem verificar previamente se o canal está livre, o que simplifica o hardware mas limita a vazão máxima devido a colisões.

* **Carrier Sense:** Mecanismo de escuta do meio físico (como o *Clear Channel Assessment* — CCA — ou a detecção de atividade de portadora *Channel Activity Detection* — CAD — no LoRa) pelo qual um nó verifica se há transmissão em andamento antes de ocupar o canal.

* **CSMA/CA (Carrier Sense Multiple Access with Collision Avoidance):** Protocolo de acesso ao meio com detecção de portadora e prevenção de colisões que combina escuta prévia do canal com contadores aleatórios de recuo (*backoff*) para reduzir sobreposições de pacotes, embora sujeito ao problema de terminais escondidos e a maior consumo energético em redes LoRa de longo alcance.

* **Adaptive Data Rate (ADR) / Adaptação de Taxa:** Mecanismo especificado pelo LoRaWAN — composto por rotinas no dispositivo final e no servidor de rede — que ajusta dinamicamente o Fator de Espalhamento (taxa de dados) e a potência de transmissão de nós estacionários com base no histórico de SNR das últimas recepções, otimizando consumo energético e ocupação espectral.

* **Timemaps:** Esquema centralizado de escalonamento temporal proposto para o LoRaWAN no qual o gateway constrói mapas de intervalos (*slots*) por canal e por SF a partir da periodicidade de tráfego dos dispositivos, ordenando as transmissões para reduzir colisões mesmo sob deriva de relógio (*clock drift*).

* **SFMAC (Spreading Factor-MAC):** Protocolo MAC para redes LoRaWAN ultradensas que utiliza um Fator de Espalhamento mais alto (de maior alcance) como canal de controle para emitir pulsos curtos de reserva (*bleeps*), eliminando terminais escondidos antes da transmissão de dados em um SF menor.

* **Nash (Equilíbrio de Nash):** Conceito de solução da teoria dos jogos aplicado à alocação distribuída de Fatores de Espalhamento, representando o estado em que nenhum dispositivo final consegue melhorar sua utilidade (reduzir interferência e ToA) alterando unilateralmente sua escolha de SF dada a estratégia dos demais nós.

* **Multi-hop:** Arquitetura de encaminhamento por múltiplos saltos na qual pacotes de dispositivos distantes ou obstruídos são retransmitidos por nós intermediários até alcançar o gateway, desviando-se da topologia padrão em estrela de salto único.

* **Relays:** Nós intermediários (repetidores) que recebem quadros de dispositivos finais com perda severa de sinal ou fora de alcance direto e os reencaminham ao gateway para restaurar a conectividade e elevar a taxa de entrega.

* **LLNRM (LoRaWAN Loss Node Relay Mechanism):** Mecanismo centralizado de recuperação para cidades inteligentes no qual o servidor de rede classifica nós em tempo real e designa dispositivos próximos sem perda como *relays* para auxiliar nós em situação de perda total de pacotes, sem alterar o algoritmo ADR padrão.

## 4. Avaliação de Desempenho e Protocolo Estatístico de Raj Jain

A avaliação experimental da rede apoia-se na taxonomia quantitativa e nos procedimentos de validação estatística de simulação consolidados por Raj Jain, assegurando comparabilidade e rigor na análise dos resultados.

* **Higher is Better (HB):** Categoria de métricas de desempenho cuja utilidade cresce à medida que o valor numérico aumenta — caso da Taxa de Entrega de Pacotes (PDR) e da vazão efetiva (*goodput*).

* **Lower is Better (LB):** Categoria de métricas de desempenho cuja utilidade melhora à medida que o valor numérico diminui — caso do atraso médio fim a fim, da taxa de colisão co-canal, da taxa de bloqueio por *duty cycle* e do consumo energético por pacote útil entregue.

* **Packet Delivery Ratio (PDR) / Taxa de Entrega de Pacotes:** Métrica do tipo HB definida pela razão percentual entre o total de pacotes recebidos com sucesso pelo gateway ($P_{\text{succ}}$) e o total de pacotes emitidos pelos dispositivos finais ($P_{\text{tx}}$).

* **Jain's Fairness Index (JFI) / Índice de Equidade de Acesso à Rede:** Métrica quantitativa limitada ao intervalo $[1/N, 1]$, dada por $\mathrm{JFI} = \left(\sum_{i=1}^{N} x_i\right)^2 / \left(N \sum_{i=1}^{N} x_i^2\right)$, que avalia a igualdade na alocação de recursos ou na taxa de entrega entre $N$ dispositivos competidores, permitindo verificar se nós distantes do gateway são prejudicados em favor de nós próximos.

* **Cold-start:** Estado inicial vazio no começo de uma execução de simulação, no qual filas, históricos de SNR e comandos iniciais de ADR ainda não convergiram, tornando as primeiras observações não representativas do comportamento estacionário da rede.

* **Warm-up:** Período transitório inicial da simulação (fixado em $600\text{ s}$ no projeto) cujas amostras são descartadas antes da coleta de métricas, eliminando o viés do *cold-start* para garantir medições em regime permanente.

## 5. Engenharia de Software e Governança Experimental

A reprodutibilidade e a extensibilidade da plataforma de simulação exigem separação rigorosa entre o modelo científico, a interface de execução no ns-3 e os contratos de dados que conectam ambos os ambientes.

* **Specification-Driven Development (SDD) / Desenvolvimento Orientado por Especificação:** Abordagem de engenharia em que requisitos funcionais e não funcionais, modelo de domínio, contratos de dados e critérios de aceitação são formalizados em um documento central (*Single Source of Truth*) antes da implementação do código.

* **Arquitetura Hexagonal (*Ports & Adapters*):** Padrão arquitetural adotado na plataforma Python que isola o núcleo de domínio e estatística (*Core*) de detalhes externos de sistema operacional, invocando o simulador ns-3 e a persistência de arquivos por meio de portas abstratas (*Ports*) e adaptadores concretos (*Adapters*).

* **SOLID:** Conjunto de princípios de projeto orientado a objetos aplicado aos módulos C++ e Python — com destaque para Responsabilidade Única (SRP), Aberto/Fechado (OCP, permitindo novas estratégias de SF via interface polimórfica sem alterar o núcleo) e Inversão de Dependência (DIP, desacoplando domínio e adaptadores).

* **Clean Code:** Conjunto de boas práticas de escrita de código que preconiza funções curtas (abaixo de 20 linhas em C++), nomes autoexplicativos, uso de ponteiros inteligentes (`std::shared_ptr` e `ns3::Ptr`), ausência de efeitos colaterais ocultos e conformidade com análise estática e formatação automatizada (`ruff`, `mypy` e `.clang-format`).

* **JSON Schema:** Especificação declarativa formal (adotada na versão *draft 2020-12*) utilizada para validar automaticamente a estrutura, os tipos e as restrições dos contratos de entrada (**CT-001**), metadados de execução (**CT-002**) e métricas brutas de saída (**CT-003**) trocados entre o orquestrador Python e o simulador ns-3.
