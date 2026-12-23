# Computer Systems Computer Systems Performance Analysis Performance Analysis

#### Raj Jain Washington University in Saint Louis

#### Jain@acm.org Indo-US Collaboration on Engineering Education

#### Leadership Institute 2010

©2010 Raj Jain www.rajjain.com 1-1

-- page 1 --

## Overview Overview

� Goal of this Course � Contents of the course � Tentative Schedule � Projects

1-2

-- page 2 --

## Goal of This Course Goal of This Course

� Comprehensive course on performance analysis � Includes measurement, statistical modeling, experimental design, simulation, and queuing theory � How to avoid common mistakes in performance analysis � Can be taught as: ¾ Senior Undergraduate Courses on � Performance measurement � Statistical Performance Analysis � Design of Experiments � Simulation � Queueing Theory ¾ Graduate course: ⇒ Add a Project/Survey paper (Research techniques) 1-3

-- page 3 --

## Text Book Text Book

� R. Jain, “Art of Computer Systems Performance

#### Analysis,” Wiley, 1991, ISBN:0471503363 (Winner of the “1992 Best Computer Systems Book”

#### Award from Computer Press Association”)

1-4

-- page 4 --

## Objectives: What Students Will Learn Objectives: What Students Will Learn

� Specifying performance requirements � Evaluating design alternatives � Comparing two or more systems � Determining the optimal value of a parameter (system tuning) � Finding the performance bottleneck (bottleneck identification) � Characterizing the load on the system (workload characterization) � Determining the number and sizes of components (capacity planning) � Predicting the performance at future loads (forecasting).

1-5

-- page 5 --

## Basic Terms Basic Terms

� **System:** Any collection of hardware, software, and firmware � **Metrics:** Criteria used to evaluate the performance of

#### the system. components.

� **Workloads:** The requests made by the users of the system.

1-6

-- page 6 --

## Main Parts of the Course Main Parts of the Course

� Part I: An Overview of Performance Evaluation � Part II: Measurement Techniques and Tools � Part III: Probability Theory and Statistics � Part IV: Experimental Design and Analysis � Part V: Simulation � Part VI: Queueing Theory

1-7

-- page 7 --

## Part I: An Overview of Performance Part I: An Overview of Performance Evaluation Evaluation

� Introduction � Common Mistakes and How To Avoid Them � Selection of Techniques and Metrics

1-8

-- page 8 --

## Example I Example I

� What performance metrics should be used to compare

#### the performance of the following systems:

¾ Two disk drives? ¾ Two transaction-processing systems? ¾ Two packet-retransmission algorithms?

1-9

-- page 9 --

### Part II: Measurement Techniques and Tools Part II: Measurement Techniques and Tools

� Types of Workloads � Popular Benchmarks � The Art of Workload Selection � Workload Characterization Techniques � Monitors � Accounting Logs � Monitoring Distributed Systems � Load Drivers � Capacity Planning � The Art of Data Presentation � Ratio Games

1-10

-- page 10 --

## Example II Example II

� Which type of monitor (software or hardware) would

#### be more suitable for measuring each of the following quantities:

¾ Number of Instructions executed by a processor? ¾ Degree of multiprogramming on a timesharing system? ¾ Response time of packets on a network?

1-11

-- page 11 --

### Part III: Probability Theory and Statistics Part III: Probability Theory and Statistics

� Probability and Statistics Concepts � Four Important Distributions � Summarizing Measured Data By a Single Number � Summarizing The Variability Of Measured Data � Graphical Methods to Determine Distributions of Measured Data � Sample Statistics � Confidence Interval � Comparing Two Alternatives � Measures of Relationship � Simple Linear Regression Models � Multiple Linear Regression Models � Other Regression Models

1-12

-- page 12 --

## Example III Example III

� The number of packets lost on two links was

#### measured for four file sizes as shown below:

#### Which link is better?

1-13

-- page 13 --

### Part IV: Experimental Design and Analysis Part IV: Experimental Design and Analysis

� Introduction to Experimental Design � 2<sup>k</sup> Factorial Designs k � 2 r Factorial Designs with Replications � 2<sup>k-p</sup> Fractional Factorial Designs � One Factor Experiments � Two Factors Full Factorial Design without

#### Replications

� Two Factors Full Factorial Design with Replications � General Full Factorial Designs With *k* Factors

1-14

-- page 14 --

## Example IV Example IV

� The performance of a system depends on the

#### following three factors:

¾ Garbage collection technique used: G1, G2, or none. ¾ Type of workload: editing, computing, or AI. ¾ Type of CPU: C1, C2, or C3.

#### How many experiments are needed? How does one estimate the performance impact of each factor?

1-15

-- page 15 --

## Part V: Simulation Part V: Simulation

� Introduction to Simulation � Types of Simulations � Model Verification and Validation � Analysis of Simulation Results � Random-Number Generation � Testing Random-Number Generators � Random-Variate Generation � Commonly Used Distributions

1-16

-- page 16 --

## Example V Example V

� In order to compare the performance of two cache replacement algorithms: ¾ What type of simulation model should be used? ¾ How long should the simulation be run? ¾ What can be done to get the same accuracy with a shorter run? ¾ How can one decide if the random-number

#### generator in the simulation is a good generator?

1-17

-- page 17 --

## Part VI: Queueing Theory Part VI: Queueing Theory

� Introduction to Queueing Theory � Analysis of A Single Queue � Queueing Networks � Operational Laws � Mean Value Analysis and Related Techniques � Convolution Algorithm � Advanced Techniques

1-18

-- page 18 --

## Example VI Example VI

� The average response time of a database system is three seconds. During a one-minute observation interval, the idle time on the system was ten seconds. Using a queueing model for the system, determine the following: ¾ System utilization ¾ Average service time per query ¾ Number of queries completed during the observation interval ¾ Average number of jobs in the system ¾ Probability of number of jobs in the system being greater than 10 ¾ 90-percentile response time ¾ 90-percentile waiting time

1-19

-- page 19 --

## The Art of Performance Evaluation The Art of Performance Evaluation

� Given the same data, two analysts may interpret them differently.

### Example:

� The throughputs of two systems A and B in

#### transactions per second is as follows:

1-20

-- page 20 --

## Possible Solutions Possible Solutions

##### � Compare the average:

#### Conclusion: The two systems are equally good.

� Compare the ratio with system B as the base

#### Conclusion: System A is better than B.

1-21

-- page 21 --

## Solutions (Cont) Solutions (Cont)

� Compare the ratio with system A as the base

#### Conclusion: System B is better than A.

� Similar games in: Selection of workload, Measuring

#### the systems, Presenting the results.

� Common mistakes will also be discussed.

1-22

-- page 22 --

## Prerequisite Prerequisite

� Statistics: ¾ Mean, variance ¾ Normal distribution ¾ Density function, Distribution function ¾ Coefficient of variation

#### Correlation coefficient

¾ Median, mode, Quantile � C Programming, UNIX

1-23

-- page 23 --

## Schedule for a 14 Schedule for a 14--Week Semester Week Semester

##### Class Topic Chapters

|1|Introduction|||
|---|---|---|---|
|2|Common Mistakes||2|
|3|Introduction to Simulation||24|
|4|Single Queues||30|
|5|Selection of Techniques and Metrics||2,3|
|6|Workload Selection and Characterization||5, 6|
|7|Data Presentation, Ratio Games||10, 11|
|8 9 Exam 1|Summarizing Measured Data||12|
|10|Comparing Systems Using Random Data||13|
|11|Simple Linear Regression Models||14|
|12|Other Regression Models||15|

1-24

-- page 24 --

## Tentative Schedule (Cont) Tentative Schedule (Cont)

|Date|Topic||Chapters|
|---|---|---|---|
|13|Analysis of Simulation Results||25|
|14|Random Number Generation||26|
|15 Test Random Numbers||27||
|16 Experimental Designs||16, 17||
|17|Factorial Designs with Replication||18|
|18 19 Exam 2|Fractional Factorial Designs||19|
|20 One Factor Experiments||20||
|21|Two Factor Full Factorial Designs||21, 22|
|22|General Full Factorial Designs||23|
|23|Analysis of Single Queue||31|

1-25

-- page 25 --

## Tentative Schedule (Cont) Tentative Schedule (Cont)

##### Topic

|Date|Chapters|
|---|---|
|24 Queueing Networks|32|
|25 Operational Laws|33|
|26 Mean-Value Analysis|34|
|27 Convolution Algorithm|35|

##### 28 Final Exam

1-26

-- page 26 --

## Graduate Student Projects Graduate Student Projects

� A survey paper on a performance topic ¾ Workloads/Metrics/Analysis: Databases, Networks, Computer Systems, Web Servers, Graphics, Sensors, Distributed Systems ¾ Comparison of Measurement, Modeling, Simulation, Analysis Tools: NS2 ¾ Comprehensive Survey: Technical Papers, Industry Standards, Products � A real case study on performance of a system student is already working on � Recent Developments: Last 5 to 10 years ⇒ Not in books � Better ones may be submitted to magazines or journals

1-27

-- page 27 --

## Example of Previous Case Studies Example of Previous Case Studies

� Measure the performance of a remote procedure call mechanism used in a distributed system. � Measure and compare the performance of window systems of two artificial intelligence systems. � Simulate and compare the performance of two processor interconnection networks. � Measure and analyze the performance of two microprocessors. � Characterize the workload of a campus timesharing system. � Compute the effects of various factors and their interactions on the performance of two text-formatting programs. � Measure and analyze the performance of a distributed information system.

1-28

-- page 28 --

## Case Studies (Cont) Case Studies (Cont)

� Simulate the communications controllers for an intelligent terminal system. � Measure and analyze the performance of a computer-aided design tool. � Measure and identify the factors that affect the performance of an experimental garbage collection algorithm. � Measure and compare the performance of remote procedure calls and remote pipe calls. � Analyze the effect of factors that impact the performance of two RISC processor architectures. � Analyze the performance of a parallel compiler running on a multiprocessor system.

1-29

-- page 29 --

## Projects (Cont) Projects (Cont)

� Develop a software monitor to observe the performance of a large multiprocessor system. � Analyze the performance of a distributed game program running on a network of artificial intelligence systems. � Compare the performance of several robot control algorithms.

� **Goal:** Provide an insight (or information) not obvious before the project. � **Real Problems:** Thesis work, or job � **Homeworks:** Apply techniques learnt to your system.

1-30

-- page 30 --

## Project Schedule Project Schedule

#### Class 11 Topic Selection Class 15 References Due

#### Class 17 Outline Due Class 21 First Draft Due

#### Class 23 Reviews Returned Class 25 Final Report Due

1-31

-- page 31 --

## Summary Summary

� Goal: To prepare students for correct analysis and

#### modeling of any system

� Use measurement, modeling, simulation techniques � Design experiments for the maximum information

#### with the least effort

1-32

-- page 32 --

## Quiz 0: Prerequisites Quiz 0: Prerequisites

True or False? T F � � The sum of two normal variates is normal. � � The sum of two normal variates with means 4 and 3 has a mean of 12. � � The probability of a fair coin coming up head once and tail once in two throws is 1. � � The density function f(x) approaches 1 as x approaches ∞. � � The probability of a fair coin coming up heads twice in a row is 1/4. � � The difference of two normal variates with means 4 and 3 has a mean of 4/3. � � The cumulative distribution function F(x) approaches 1 as x approaches ∞. � � High coefficient of variation implies a low variance and vice versa. Marks = Correct Answers _____ - Incorrect Answers _____ = ______

1-33

-- page 33 --
