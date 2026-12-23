# The Art of The Art of Workload Selection Workload Selection

©2010 Raj Jain www.rajjain.com 5-1

-- page 1 --

## Overview Overview

� Services Exercised ¾ Example: Timesharing Systems ¾ Example: Networks ¾ Example: Magnetic Tape Backup System � Level of Detail � Representativeness � Timeliness � Other Considerations in Workload Selection

5-2

-- page 2 --

## The Art of Workload Selection The Art of Workload Selection

**Considerations**: � Services exercised � Level of detail � Loading level � Impact of other components � Timeliness

5-3

-- page 3 --

## Services Exercised Services Exercised

� SUT = System Under Test � CUS = Component Under Study

5-4

-- page 4 --

## Services Exercised (Cont) Services Exercised (Cont)

� Do not confuse SUT w CUS � Metrics depend upon SUT: MIPS is ok for two CPUs but not for two timesharing systems. � Workload: depends upon the system. � Examples: ¾ CPU: instructions ¾ System: Transactions ¾ Transactions not good for CPU and vice versa ¾ Two systems identical except for CPU � Comparing Systems: Use transactions � Comparing CPUs: Use instructions ¾ Multiple services: Exercise as complete a set of services as possible. 5-5

-- page 5 --

## Example: Timesharing Systems Example: Timesharing Systems

� Applications ⇒ Application benchmark

� Operating System ⇒ Synthetic Program

� Central Processing Unit ⇒ Instruction Mixes

� Arithmetic Logical Unit ⇒ Addition instruction

5-6

-- page 6 --

## Example: Networks Example: Networks

5-7

-- page 7 --

### Example: Magnetic Tape Backup System Example: Magnetic Tape Backup System

� Backup System: ¾ Services: Backup files, backup changed files, restore files, list backed-up files. ¾ Factors: File-system size, batch or background process, incremental or full backups. ¾ Metrics: Backup time, restore time. ¾ Workload: A computer system with files to be backed up. Vary frequency of backups. � Tape Data System: ¾ Services: Read/write to the tape, read tape label, auto load tapes. ¾ Factors: Type of tape drive. ¾ Metrics: Speed, reliability, time between failures. ¾ Workload: A synthetic program generating representative tape I/O requests. 5-8

-- page 8 --

## Magnetic Tape System (Cont) Magnetic Tape System (Cont)

� Tape Drives: ¾ Services: Read record, write record, rewind, find record, move to end of tape, move to beginning of tape. ¾ Factors: Cartridge or reel tapes, drive size. ¾ Metrics: Time for each type of service, for example, time to read record and to write record, speed (requests/time), noise, power dissipation. ¾ Workload: A synthetic program exerciser generating various types of requests in a representative manner. � Read/Write Subsystem: ¾ Services: Read data, write data (as digital signals). ¾ Factors: Data-encoding technique, implementation technology (CMOS, TTL, and so forth). ¾ Metrics: Coding density, I/O bandwidth (bits per second). 5-9

-- page 9 --

## Magnetic Tape System (Cont) Magnetic Tape System (Cont)

¾ Workload: Read/write data streams with varying patterns of bits.

¾ Read/Write Heads: � Services: Read signal, write signal (electrical signals). � Factors: Composition, inter-head spacing, gap sizing, number of heads in parallel. � Metrics: Magnetic field strength, hysteresis. � Workload: Read/write currents of various amplitudes, tapes moving at various speeds.

5-10

-- page 10 --

## Level of Detail Level of Detail

� Most frequent request: ¾ Examples: Addition Instruction, Debit-Credit, Kernels ¾ Valid if one service is much more frequent than others � Frequency of request types ¾ Examples: Instruction mixes ¾ Context sensitivity ⇒ Use set of services ¾ History-sensitive mechanisms (caching) ⇒ Context sensitivity � Time-stamped sequence of requests ¾ May be too detailed ¾ Not convenient for analytical modeling ¾ May require exact reproduction of component behavior

5-11

-- page 11 --

## Level of Detail (Cont) Level of Detail (Cont)

� Average resource demand ¾ Used for analytical modeling ¾ Grouped similar services in classes � Distribution of resource demands ¾ Used if variance is large ¾ Used if the distribution impacts the performance � Workload used in simulation and analytical modeling: ¾ Non executable: Used in analytical/simulation modeling ¾ Executable workload: can be executed directly on a system

5-12

-- page 12 --

## Representativeness Representativeness

The test workload and real workload should have the same: � Elapsed Time � Resource Demands � Resource Usage Profile: Sequence and the amounts in which different resources are used.

5-13

-- page 13 --

## Timeliness Timeliness

� Users are a moving target. � New systems ⇒ new workloads � Users tend to optimize the demand. � Fast multiplication ⇒ Higher frequency of multiplication instructions. � Important to monitor user behavior on an ongoing basis.

5-14

-- page 14 --

### Other Considerations in Workload Selection Other Considerations in Workload Selection

� Loading Level: A workload may exercise a system to its: ¾ Full capacity (best case) ¾ Beyond its capacity (worst case) ¾ At the load level observed in real workload (typical case). ¾ For procurement purposes ⇒ Typical ¾ For design ⇒ best to worst, all cases � Impact of External Components: ¾ Do not use a workload that makes external component a bottleneck ⇒ All alternatives in the system give equally good performance. � Repeatability

5-15

-- page 15 --

## Summary Summary

� Services exercised determine the workload � Level of detail of the workload should match that of the model being used � Workload should be representative of the real systems usage in recent past � Loading level, impact of external components, and repeatability or other criteria in workload selection

5-16

-- page 16 --

## Exercise 5.1 Exercise 5.1

� What metric and workload would you choose to compare:

a. Two systems with similar functionality: IBM PC versus MAC
b. Two systems for very different applications: PC versus Workstations
c. Two systems with identical functionality: IBM PC versus Dell PC
d. Two versions of the same operating systems: Windows 98 vs Windows XP
e. Two hardware components: Two floppy drives
f. Two languages: C vs. Pascal One metric and one workload is sufficient
5-17

-- page 17 --

## Exercise 5.2 Exercise 5.2

� Select an area of computer systems, for example, databases, networks, processors, and so on. Prepare a table identifying increasing levels of services, components, factors, and workloads.

5-18

-- page 18 --

## Homework Homework

� Read chapters 4 and 5 � Submit answer to Exercise 5.1

5-19

-- page 19 --
