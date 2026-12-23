# Types of Types of Workloads Workloads

©2010 Raj Jain www.rajjain.com 4-1

-- page 1 --

## Overview Overview

� Terminology � Test Workloads for Computer Systems ¾ Addition Instruction ¾ Instruction Mixes ¾ Kernels ¾ Synthetic Programs ¾ Application Benchmarks: Sieve, Ackermann's Function, Debit-Credit, SPEC

4-2

-- page 2 --

### Part II: Measurement Techniques and Tools Part II: Measurement Techniques and Tools

*Measurements are not to provide numbers but insight*

- Ingrid Bucher
1. What are the different types of workloads?
2. Which workloads are commonly used by other analysts?
3. How are the appropriate workload types selected?
4. How is the measured workload data summarized?
5. How is the system performance monitored?
6. How can the desired workload be placed on the system in a controlled manner?
7. How are the results of the evaluation presented?
4-3

-- page 3 --

## Terminology Terminology

� **Test workload**: Any workload used in performance studies. Test workload can be real or synthetic. � **Real workload**: Observed on a system being used for normal operations. � **Synthetic workload**: ¾ Similar to real workload ¾ Can be applied repeatedly in a controlled manner ¾ No large real-world data files ¾ No sensitive data ¾ Easily modified without affecting operation ¾ Easily ported to different systems due to its small size ¾ May have built-in measurement capabilities.

4-4

-- page 4 --

## Test Workloads for Computer Systems Test Workloads for Computer Systems

1. Addition Instruction
2. Instruction Mixes
3. Kernels
4. Synthetic Programs
5. Application Benchmarks
4-5

-- page 5 --

## Addition Instruction Addition Instruction

� Processors were the most expensive and most used components of the system � Addition was the most frequent instruction

4-6

-- page 6 --

## Instruction Mixes Instruction Mixes

� Instruction mix = instructions + usage frequency � Gibson mix: Developed by Jack C. Gibson in 1959 for IBM 704 systems.

4-7

-- page 7 --

## Instruction Mixes (Cont) Instruction Mixes (Cont)

� Disadvantages: ¾ Complex classes of instructions not reflected in the mixes. ¾ Instruction time varies with: � Addressing modes � Cache hit rates � Pipeline efficiency � Interference from other devices during processor-memory access cycles � Parameter values � Frequency of zeros as a parameter � The distribution of zero digits in a multiplier � The average number of positions of preshift in floating-point add � Number of times a conditional branch is taken � 4-8

-- page 8 --

## Instruction Mixes (Cont) Instruction Mixes (Cont)

� Performance Metrics: ¾ MIPS = Millions of Instructions Per Second ¾ MFLOPS = Millions of Floating Point Operations Per Second

4-9

-- page 9 --

## Kernels Kernels

� Kernel = nucleus � Kernel= the most frequent function � Commonly used kernels: Sieve, Puzzle, Tree Searching, Ackerman's Function, Matrix Inversion, and Sorting. � Disadvantages: Do not make use of I/O devices

4-10

-- page 10 --

## Synthetic Programs Synthetic Programs

� To measure I/O performance lead analysts ⇒ Exerciser loops � The first exerciser loop was by Buchholz (1969) who called it a synthetic program. � A Sample Exerciser: See program listing Figure 4.1 in the book

4-11

-- page 11 --

## Synthetic Programs Synthetic Programs

� Advantage: ¾ Quickly developed and given to different vendors. ¾ No real data files ¾ Easily modified and ported to different systems. ¾ Have built-in measurement capabilities ¾ Measurement process is automated ¾ Repeated easily on successive versions of the operating systems � Disadvantages: ¾ Too small ¾ Do not make representative memory or disk references ¾ Mechanisms for page faults and disk cache may not be adequately exercised. ¾ CPU-I/O overlap may not be representative. ¾ Loops may create synchronizations ⇒ better or worse performance. 4-12

-- page 12 --

## Application Benchmarks Application Benchmarks

� For a particular industry: Debit-Credit for Banks � Benchmark = workload (Except instruction mixes) � Some Authors: Benchmark = set of programs taken from real workloads � Popular Benchmarks

4-13

-- page 13 --

## Sieve Sieve

� Based on Eratosthenes' sieve algorithm: find all prime numbers below a given number *n*. � Algorithm: ¾ Write down all integers from 1 to n ¾ Strike out all multiples of k, for k=2, 3, …, √n. � Example: ¾ Write down all numbers from 1 to 20. Mark all as prime: <u>1</u>, 2, 3, 4, 5, 6, 7, 8, 9<u>, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20</u> � Remove all multiples of 2 from the list of primes: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20

4-14

-- page 14 --

## Sieve (Cont) Sieve (Cont)

� The next integer in the sequence is 3. Remove all multiples of 3: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, <u>19</u>, 20 � 5 > √20 ⇒ Stop � Pascal Program to Implement the Sieve Kernel: See Program listing Figure 4.2 in the book

4-15

-- page 15 --

## Ackermann's Function Ackermann's Function

� To assess the efficiency of the procedure-calling mechanisms. The function has two parameters and is defined recursively. � Ackermann(3, *n*) evaluated for values of *n* from one to six. � Metrics: ¾ Average execution time per call ¾ Number of instructions executed per call, and ¾ Stack space per call � Verification: Ackermann(3, *n*) = 2<sup>n+3</sup>-3 � Number of recursive calls in evaluating Ackermann(3,*n*): <sup>n-1</sup> n+3 (512× 4-15 × 2 + 9n + 37)/3 Execution time per call. � Depth of the procedure calls = 2<sup>n+3</sup>-4 ⇒ stack space required doubles when n ← n+1. 4-16

-- page 16 --

## Ackermann Program in Ackermann Program in Simula Simula

� See program listing Figure 4.3 in the book

4-17

-- page 17 --

## Other Benchmarks Other Benchmarks

� Whetstone � U.S. Steel � LINPACK � Dhrystone � Doduc � TOP � Lawrence Livermore Loops � Digital Review Labs � Abingdon Cross Image-Processing Benchmark

4-18

-- page 18 --

## Debit Debit--Credit Benchmark Credit Benchmark

� A de facto standard for transaction processing systems. � First recorded in Anonymous et al (1975). � In 1973, a retail bank wanted to put its 1000 branches, 10,000 tellers, and 10,000,000 accounts online with a peak load of 100 Transactions Per Second (TPS). � Each TPS requires 10 branches, 100 tellers, and 100,000 accounts.

4-19

-- page 19 --

## Debit Debit--Credit (Cont) Credit (Cont)

4-20

-- page 20 --

## Debit Debit--Credit Benchmark (Continued) Credit Benchmark (Continued)

� Metric: price/performance ratio. � Performance: Throughput in terms of TPS such that 95% of all transactions provide one second or less response time. � Response time: Measured as the time interval between the arrival of the last bit from the communications line and the sending of the first bit to the communications line. � Cost = Total expenses for a five-year period on purchase, installation, and maintenance of the hardware and software in the machine room. � Cost does not include expenditures for terminals, communications, application development, or operations.

4-21

-- page 21 --

## Pseudo Pseudo--code Definition of Debit code Definition of Debit--Credit Credit

� See Figure 4.5 in the book � Four record types: account, teller, branch, and history. � Fifteen percent of the transactions require remote access � Transactions Processing Performance Council (TPC) was formed in August 1988. � TPC Benchmark<sup>TM</sup> A is a variant of the debit-credit � Metrics: TPS such that 90% of all transactions provide two seconds or less response time.

4-22

-- page 22 --

## SPEC Benchmark Suite SPEC Benchmark Suite

� Systems Performance Evaluation Cooperative (SPEC): Non- profit corporation formed by leading computer vendors to develop a standardized set of benchmarks. � Release 1.0 consists of the following 10 benchmarks: GCC, Espresso, Spice 2g6, Doduc, LI, Eqntott, Matrix300, Fpppp, Tomcatv � Primarily stress the CPU, Floating Point Unit (FPU), and to some extent the memory subsystem ⇒ Το compare CPU speeds. � Benchmarks to compare I/O and other subsystems may be included in future releases.

4-23

-- page 23 --

## SPEC (Cont) SPEC (Cont)

� The elapsed time to run two copies of a benchmark on each of the N processors of a system (a total of 2N copies) is measured and compared with the time to run two copies of the benchmark on a reference system (which is VAX-11/780 for Release 1.0). � For each benchmark, the ratio of the time on the system under test and the reference system is reported as **SPECthruput** using a notation of #CPU@Ratio. For example, a system with three CPUs taking 1/15 times as long as the the reference system on GCC benchmark has a SPECthruput of <u>3@15</u>. � Measure of the per processor throughput relative to the reference system

4-24

-- page 24 --

## SPEC (Cont) SPEC (Cont)

� The aggregate throughput for all processors of a multiprocessor system can be obtained by multiplying the ratio by the number of processors. For example, the aggregate throughput for the above system is 45. � The geometric mean of the SPECthruputs for the 10 benchmarks is used to indicate the overall performance for the suite and is called **SPECmark**.

4-25

-- page 25 --

## Summary Summary

� Synthetic workload are representative, repeatable, and avoid sensitive information � Add instruction – most frequent instruction initially � Instruction mixes, Kernels, synthetic programs � Application benchmarks: Sieve, Ackerman, … � Benchmark standards: Debit-Credit, SPEC

4-26

-- page 26 --

## Exercise 4.1 Exercise 4.1

Select an area of computer systems (for example, processor design, networks, operating systems, or databases), review articles on performance evaluation in that area and make a list of benchmarks used in those articles.

4-27

-- page 27 --

## Exercise 4.2 Exercise 4.2

Implement the Sieve workload in a language of your choice, run it on systems available to you, and report the results.

4-28

-- page 28 --
