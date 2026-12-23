# Selection of Selection of Techniques and Metrics Techniques and Metrics

©2010 Raj Jain www.rajjain.com 3-1

-- page 1 --

## Overview Overview

� Criteria for Selecting an Evaluation Technique � Three Rules of Validation � Selecting Performance Metrics � Commonly Used Performance Metrics � Utility Classification of Metrics � Setting Performance Requirements

3-2

-- page 2 --

### Criteria for Selecting an Evaluation Technique Criteria for Selecting an Evaluation Technique

3-3

-- page 3 --

## Three Rules of Validation Three Rules of Validation

� Do not trust the results of a **simulation model** until they have been validated by analytical modeling or measurements.

� Do not trust the results of an **analytical model** until they have been validated by a simulation model or measurements.

� Do not trust the results of a **measurement** until they have been validated by simulation or analytical modeling.

3-4

-- page 4 --

## Selecting Performance Metrics Selecting Performance Metrics

3-5

-- page 5 --

## Selecting Metrics Selecting Metrics

� Include: ¾ Performance Time, Rate, Resource ¾ Error rate, probability ¾ Time to failure and duration � Consider including: ¾ Mean and variance ¾ Individual and Global � Selection Criteria: ¾ Low-variability ¾ Non-redundancy ¾ Completeness

3-6

-- page 6 --

### Case Study: Two Congestion Control Algorithms Case Study: Two Congestion Control Algorithms

� Service: Send packets from specified source to specified destination in order. � Possible outcomes: ¾ Some packets are delivered in order to the correct destination. ¾ Some packets are delivered out-of-order to the destination. ¾ Some packets are delivered more than once (duplicates). ¾ Some packets are dropped on the way (lost packets).

3-7

-- page 7 --

## Case Study (Cont) Case Study (Cont)

� Performance: For packets delivered in order, ¾ Time-rate-resource ⇒ � Response time to deliver the packets � Throughput: the number of packets per unit of time. � Processor time per packet on the source end system. � Processor time per packet on the destination end systems. � Processor time per packet on the intermediate systems. ¾ Variability of the response time ⇒ Retransmissions � Response time: the delay inside the network

3-8

-- page 8 --

## Case Study (Cont) Case Study (Cont)

¾ Out-of-order packets consume buffers ⇒ Probability of out-of-order arrivals. ¾ Duplicate packets consume the network resources ⇒ Probability of duplicate packets ¾ Lost packets require retransmission ⇒ Probability of lost packets ¾ Too much loss cause disconnection ⇒ Probability of disconnect

3-9

-- page 9 --

## Case Study (Cont) Case Study (Cont)

� Shared Resource ⇒ Fairness

� Fairness Index Properties: ¾ Always lies between 0 and 1. ¾ Equal throughput ⇒ Fairness =1. ¾ If *k* of *n* receive *x* and *n-k* users receive zero throughput: the fairness index is *k*/*n*.

3-10

-- page 10 --

## Case Study (Cont) Case Study (Cont)

¾ Throughput and delay were found redundant ⇒ Use Power.

¾ Variance in response time redundant with the probability of duplication and the probability of disconnection ¾ Total nine metrics.

3-11

-- page 11 --

## Commonly Used Performance Metrics Commonly Used Performance Metrics

� **Response time and Reaction time**

3-12

-- page 12 --

## Response Time (Cont) Response Time (Cont)

3-13

-- page 13 --

## Capacity Capacity

3-14

-- page 14 --

## Common Performance Metrics (Cont) Common Performance Metrics (Cont)

� **Nominal Capacity**: Maximum achievable throughput under ideal workload conditions. E.g., bandwidth in bits per second. The response time at maximum throughput is too high. � **Usable capacity**: Maximum throughput achievable without exceeding a pre-specified response-time limit � **Knee Capacity**: Knee = Low response time and High throughput

3-15

-- page 15 --

## Common Performance Metrics (cont) Common Performance Metrics (cont)

� **Turnaround time** = the time between the submission of a batch job and the completion of its output. � **Stretch Factor**: The ratio of the response time with multiprogramming to that without multiprogramming. � **Throughput**: Rate (requests per unit of time) Examples: ¾ Jobs per second ¾ Requests per second ¾ Millions of Instructions Per Second (MIPS) ¾ Millions of Floating Point Operations Per Second (MFLOPS) ¾ Packets Per Second (PPS) ¾ Bits per second (bps) ¾ Transactions Per Second (TPS)

3-16

-- page 16 --

## Common Performance Metrics (Cont) Common Performance Metrics (Cont)

� **Efficiency**: Ratio usable capacity to nominal capacity. Or, the ratio of the performance of an *n*-processor system to that of a one-processor system is its efficiency. � **Utilization**: The fraction of time the resource is busy servicing requests. Average fraction used for memory.

3-17

-- page 17 --

## Common Performance Metrics (Cont) Common Performance Metrics (Cont)

� **Reliability**: ¾ Probability of errors ¾ Mean time between errors (error-free seconds). � **Availability**: ¾ Mean Time to Failure (MTTF) ¾ Mean Time to Repair (MTTR) ¾ MTTF/(MTTF+MTTR)

3-18

-- page 18 --

## Utility Classification of Metrics Utility Classification of Metrics

3-19

-- page 19 --

## Setting Performance Requirements Setting Performance Requirements

� **Examples**: “ The system should be both processing and memory efficient. It should not create excessive overhead” “ There should be an extremely low probability that the network will duplicate a packet, deliver a packet to the wrong destination, or change the data in a packet.” � **Problems**: Non-Specific Non-Measurable Non-Acceptable Non-Realizable Non-Thorough ⇒ SMART

3-20

-- page 20 --

## Case Study 3.2: Local Area Networks Case Study 3.2: Local Area Networks

� **Service**: Send frame to D � **Outcomes**: ¾ Frame is correctly delivered to D ¾ Incorrectly delivered ¾ Not delivered at all � **Requirements**: � **Speed** ¾ The access delay at any station should be less than one second. ¾ Sustained throughput must be at least 80 Mbits/sec. � **Reliability**: Five different error modes. ¾ Different amount of damage ¾ Different level of acceptability. 3-21

-- page 21 --

## Case Study (Cont) Case Study (Cont)

¾ The probability of any bit being in error must be less than 1E-7. ¾ The probability of any frame being in error (with error indication set) must be less than 1%. ¾ The probability of a frame in error being delivered without error indication must be less than 1E-15. ¾ The probability of a frame being misdelivered due to an undetected error in the destination address must be less than 1E-18. ¾ The probability of a frame being delivered more than once (duplicate) must be less than 1E-5. ¾ The probability of losing a frame on the LAN (due to all sorts of errors) must be less than 1%.

3-22

-- page 22 --

## Case Study (Cont) Case Study (Cont)

� **Availability**: Two fault modes – Network reinitializations and permanent failures ¾ The mean time to initialize the LAN must be less than 15 milliseconds. ¾ The mean time between LAN initializations must be at least one minute. ¾ The mean time to repair a LAN must be less than one hour. (LAN partitions may be operational during this period.) ¾ The mean time between LAN partitioning must be at least one-half a week.

3-23

-- page 23 --

## Summary of Part I Summary of Part I

� **Systematic Approach**: Define the system, list its services, metrics, parameters, decide factors, evaluation technique, workload, experimental design, analyze the data, and present results � **Selecting Evaluation Technique**: The life-cycle stage is the key. Other considerations are: time available, tools available, accuracy required, trade-offs to be evaluated, cost, and saleability of results.

3-24

-- page 24 --

## Summary (Cont) Summary (Cont)

� **Selecting Metrics**: ¾ For each service list time, rate, and resource consumption ¾ For each undesirable outcome, measure the frequency and duration of the outcome ¾ Check for low-variability, non-redundancy, and completeness. � **Performance requirements**: Should be SMART. Specific, measurable, acceptable, realizable, and thorough.

3-25

-- page 25 --

## Exercise 3.1 Exercise 3.1

What methodology would you choose:

a. To select a personal computer for yourself?
b. To select 1000 workstations for your company?
c. To compare two spread sheet packages?
d. To compare two data-flow architectures, if the answer was required:
i. Yesterday? ii. Next quarter? iii. Next year?
3-26

-- page 26 --

## Homework #2 Homework #2

� Read chapters 3 � Submit answers to ¾ Exercise 3.1

3-28

-- page 27 --
