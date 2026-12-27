**Operational Laws** 



©2010 Raj Jain www.rajjain.com 

33-1 



<!-- Start of picture text -->
Overview<br><!-- End of picture text -->



- What is an Operational Law? 1. Utilization Law 2. Forced Flow Law 

3. Little’s Law 4. General Response Time Law 5. Interactive Response Time Law 

6. Bottleneck Analysis 

©2010 Raj Jain www.rajjain.com 

33-2 



## **Operational Laws** 

- Relationships that do not require any assumptions about the distribution of service times or inter-arrival times. 

- Identified originally by Buzen (1976) and later extended by Denning and Buzen (1978). 

- **Operational** ⇒ Directly measured. 

- **Operationally testable assumptions** 

   - ⇒ assumptions that can be verified by measurements. 

   - For example,  whether  number of arrivals is equal to the number of completions? 

   - This assumption, called job flow balance, is operationally testable. 

   - A set of observed service times is or is not a sequence of independent random variables is not is not operationally testable. 

©2010 Raj Jain www.rajjain.com 

33-3 

## **Operational Quantities** 

Black Quantities that can be directly measured Box during a finite observation period. _T_ = Observation interval _Ai_ =  number of arrivals _C_ i = number of completions _B_ i = busy time _Bi_ Number of arrivals Ai Arrival Rate λi = Time T Number of completions Ci Throughput Xi = Time T Busy Time Bi Utilization Ui = Total Time T Total time Served Bi Mean service time Si = Number served Ci 



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

33-4 

## **Utilization Law** 

> Busy Time Bi Utilization Ui Total Time T Ci Bi Completions Busy Time X X T Ci Time Completions Throughput × Mean Service Time = XiSi This is one of the operational laws 

口 Operational laws are similar  to the elementary laws of motion For example, 

d = at2 1-2 

- 口 Notice that distance _d_ , acceleration _a_ , and time _t_ are **operational quantities** . No need to consider them as expected values of random variables or to assume a distribution. 

©2010 Raj Jain www.rajjain.com 

33-5 



## **Example 33.1** 

- Consider a network gateway  at which the packets arrive at a rate of _125_ packets per second and the gateway takes an average of two milliseconds to forward them. 

- Throughput _Xi_ = Exit rate = Arrival rate = 125 packets/second 

- Service time _Si_ = 0.002 second 

- Utilization _Ui= Xi Si = 125_ × _0.002 = 0.25 = 25%_ 

- This result is valid  for any arrival or service process. Even if  inter-arrival times and service times to are not IID random variables with exponential distribution. 

©2010 Raj Jain www.rajjain.com 

33-6 



## **Forced Flow Law** 

- Relates the system throughput to individual device throughputs. 

- In an open model, 

   - System throughput = # of jobs leaving the system per unit time 

- In a closed model, System throughput = # of jobs traversing OUT to IN link per unit time. 

- If  observation period _T_ is such that _Ai = Ci_ ⇒ Device satisfies the assumption of _job flow balance_ . 

- Each job makes _Vi_ requests for ith device in the system 

- _Ci = C0 Vi_ or _Vi =Ci/C0 Vi_ is called visit ratio 

©2010 Raj Jain www.rajjain.com 

33-7 



## **Forced Flow Law (Cont)** 



� System throughput: 



©2010 Raj Jain www.rajjain.com 

33-8 

**Forced Flow Law (Cont)** 口 Throughput of _i_<sup>th</sup> device: Ci Ci Device Throughput Xi = 00<sup>X</sup> T 口 In other words: Xi = XVi 

> 口 This is the **forced flow law** . 

©2010 Raj Jain www.rajjain.com 

33-9 

# **Bottleneck Device** 

> 口 Combining the forced flow law and the utilization law, we get: XiSi Utilization of ¿th device Ui XViSi 

### Ui = X Di 

- 口 Here _Di=Vi Si_ is the total service demand on the device for all visits of a job. 

- 口 The device with the highest _Di_ has the highest utilization and is the **bottleneck device** . 

©2010 Raj Jain www.rajjain.com 

33-10 



## **Example 33.2** 

- In a timesharing system, accounting log data produced the following profile for user programs. 

   - Each program requires five seconds of CPU time, makes 80 I/O requests to the disk A and 100 I/O requests to disk B. 

   - Average think-time of the users was 18 seconds. 

   - From the device specifications, it was determined that disk A takes 50 milliseconds to satisfy an I/O request and the disk B takes 30 milliseconds per request. 

   - With 17 active terminals, disk A throughput was observed to be 15.70 I/O requests per second. 

- We want to find the system throughput and device utilizations. 

©2010 Raj Jain www.rajjain.com 

33-11 

**Example 33.2 (Cont)** DcPU = 5 seconds, VA = 80, VB = 100, 1 Z = 18 seconds, SA = 0.050 seconds, Jcrt SB = 0.030 seconds, N = 17, and XA = 15.70 jobs/second 口 Since the jobs must visit the CPU before going to the disks or terminals, the CPU visit ratio is: VcPU = VA + VB + 1 = 181 DcPU = 5 seconds DA = SAVA = 0.050 × 80 = 4 seconds DB = SBVB = 0.030 × 100 = 3 seconds 

©2010 Raj Jain www.rajjain.com 

33-12 

# **Example 33.2 (Cont)** 

Using the forced flow law, the throughputs are: XA 15.70 X = 0.1963 jobs/second VA 80 XCPU XVcPU = 0.1963 × 181 35.48 requests/second XB XVB = 0.1963 × 100 19.6 requests/second 

Using the utilization law, the device utilizations are: UCPU = X DcPU = 0.1963 × 5 = 98% UA XDA = 0.1963 × 4 = 78.4% XDB = 0.1963 × 3 = 58.8% 

©2010 Raj Jain www.rajjain.com 

33-13 

## **Transition Probabilities** 

pij = Probability of a job moving to j<sup>th</sup> queue after service completion at i<sup>th</sup> queue 

- 口 Visit ratios and transition probabilities are equivalent in the sense that given one  we can always find the other. 

M 口 In a system with job flow balance: Cj =ΣCipij i=0 

_i_ = 0 ⇒ visits to the outside link 

_pi0_ = Probability of a job exiting from the system after completion of service at _i_<sup>th</sup> device M Dividing by _C0_ we get: Vj =ΣVipij 

M Vj =ΣVipij i=0 

©2010 Raj Jain www.rajjain.com 

33-14 



## **Transition Probabilities (Cont)** 

- Since each visit to the outside link is defined as the completion of the job, we have: 

- These are called **visit ratio equations** 

- In central server models, after completion of service at every queue, the jobs always move back to the CPU queue: 





©2010 Raj Jain www.rajjain.com 

33-15 

**Transition Probabilities (Cont)** 口 The above probabilities apply to exit and entrances from the system ( _i=0_ ), also. Therefore, the visit ratio equations become: 1 V1p10 V1 1 + V2 + V3 + · · + VM p1j Vj V1p1j = j = 2, 3, . . . , M p10 

- 口 Thus, we can find the visit ratios by dividing the probability _p1j_ of moving to _j_<sup>th</sup> queue from CPU by the exit probability _p10_ . 

©2010 Raj Jain www.rajjain.com 

33-16 



## **Example 33.3** 

- Consider the queueing network: 



- The visit ratios are VA=80, VB=100, and VCPU=181. 

- After completion of service at the CPU the probabilities of the job moving to disk A, disk B, or terminals are 80/181, 100/181, and 1/181, respectively. Thus, the transition probabilities are 0.4420, 0.5525, and 0.005525. 

©2010 Raj Jain www.rajjain.com 

33-17 

## **Example 33.3 (Cont)** 

> 口 Given the transition probabilities, we can find the visit ratios by dividing these probabilities by the exit probability (0.005525): 0.4420 VA = 80 0.005525 0.5525 VB = 100 0.005525 VcPU 1 + VA + VB = 1 + 80 + 100 = 181 

©2010 Raj Jain www.rajjain.com 

33-18 

## **Little's Law** 

Mean number in the device = Arrival rate × Mean time in the device Qi = λiRi 

0 If the job flow is balanced, the arrival rate is equal to the throughput and we can write: 

Qi = XiRi 

©2010 Raj Jain www.rajjain.com 

33-19 

## **Example 33.4** 

The average queue length in the computer system of Example 33.2 was observed to be: 8.88, 3.19, and 1.40 jobs at the CPU, disk A, and disk B, respectively. What were the response times of these devices? 

In Example 33.2, the device throughputs were determined to be: XCPU = 35.48, XA = 15.70, and XB = 19.6 

- 0 The new information given in this example is: QcPU = 8.88, QA = 3.19, and QB = 1.40 

©2010 Raj Jain www.rajjain.com 

33-20 

## **Example 33.4 (Cont)** 

Using Little's law, the device response times are: RcPU = QcPU/XcPU = 8.88/35.48 = 0.250 seconds RA = QA/XA = 3.19/15.70 = 0.203 seconds RB = QB/XB = 1.40/19.6 = 0.071 seconds 

©2010 Raj Jain www.rajjain.com 

33-21 



## **General Response Time Law** 

- There is one terminal per user and the rest of the system is shared by all users. 

- Applying Little's law to the central subsystem: 

- _Q = X R_ 

- Here, 



- _Q_ = Total number of jobs in the system 

- _R_ = system response time 

- _X_ = system throughput 



©2010 Raj Jain www.rajjain.com 

33-22 



## **General Response Time Law (Cont)** 

� Dividing both sides by _X_ and using forced flow law: 



- or, 



- This is called the **general response time law** . 

- This law holds even if the job flow is not balanced. 

©2010 Raj Jain www.rajjain.com 

33-23 

## **Example 33.5** 

Let us compute the response time for the timesharing system of Examples 33.2 and 33.4 For this system: 

VcPU = 181, VA = 80, and VB = 100 

RcPU = 0.250, RA = 0.203, and RB = 0.071 

The system response time is: R = RCPUVCPU + RAVA + RBVB = 0.250 × 181 + 0.203 × 80 + 0.071 × 100 = 68.6 

The system response time is 68.6 seconds. 

©2010 Raj Jain www.rajjain.com 

33-24 

## **Interactive Response Time Law** 

If _Z_ = think-time, _R_ = Response time The total cycle time of requests is _R+Z_ Each user generates about _T/(R+Z)_ requests in _T_ If there are _N_ users: System throughput X Total # of requests/Total time N(T/(R + Z))/T N/(R + Z) 

or 

_R = (N/X) - Z_ This is the interactive response time law 

©2010 Raj Jain www.rajjain.com 

33-25 

## **Example 33.6** 

> 口 For the timesharing system of Example 33.2, we can compute the response time using the interactive response time law as follows: 

> 口 Therefore: 

X = 0.1963, N = 17, and Z = 18 17 R = - Z = � 18 = 86.6 � 18 = 68.6 seconds NX 0.1963 This is the same as that obtained earlier in Example 33.5. 

©2010 Raj Jain www.rajjain.com 

33-26 



## **Bottleneck Analysis** 

- From forced flow law: 



- The device with the highest total service demand _Di_ has the highest utilization and is called the bottleneck device. 

- Note: Delay centers can have utilizations more than one without any stability problems. Therefore, delay centers cannot be a bottleneck device. 

- Only queueing centers used in computing _Dmax_ . 

- � The bottleneck device is the key limiting factor in achieving higher throughput. 

©2010 Raj Jain www.rajjain.com 

33-27 



- **Bottleneck Analysis (Cont)** 

- � Improving the bottleneck device will provide the highest payoff in terms of system throughput. 

- � Improving other devices will have little effect on the system performance. 

- Identifying the bottleneck device should be the first step in any performance improvement project. 

©2010 Raj Jain www.rajjain.com 

33-28 

**Bottleneck Analysis (Cont)** Throughput and response times of the system are bound as follows: 

> 1 N X(N) ≤ min{ DmaxD + z} and 

R(N) ≥ max{D, NDmax � Z} 

- 口 Here,                   is the sum of total service demands D=∑Di on all devices except terminals. These are known as asymptotic bounds 

©2010 Raj Jain www.rajjain.com 

33-29 



## **Bottleneck Analysis: Proof** 

- The asymptotic bounds are based on the following observations: 

- The utilization of any device cannot exceed one. This puts a limit on the maximum obtainable throughput. 

- � The response time of the system with _N_ users cannot be less than a system with just one user. This puts a limit on the minimum response time. 

©2010 Raj Jain www.rajjain.com 

33-30 



# **Proof (Cont)** 

- The interactive response time formula can be used to convert the bound on throughput to that on response time and vice versa. 

- For the bottleneck device _b_ we have: 



- Since _Ub_ cannot be more than one, we have: 



©2010 Raj Jain www.rajjain.com 

33-31 

# **Proof (Cont)** 

- 口 With just one job in the system, there is no queueing and the system response time is simply the sum of the service demands: 

R(1) = D1 + D2 + · · + DM = D 

- 口 Here, _D_ is defined as the sum of all service demands. With more than one user there may be some queueing and so the response time will be higher. That is: 

©2010 Raj Jain www.rajjain.com 

33-32 

# **Proof (Cont)** 

Applying the interactive response time law to the bounds: 

R(N) ≥ D 

Combining these bounds we get the asymptotic bounds. N R(N) = � Z ≥ NDmax � Z X(N) N N X(N) =R(N) + Z ≤ D + Z 

©2010 Raj Jain www.rajjain.com 

33-33 



## **Typical Asymptotic Bounds** 







<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

33-34 

## **Typical Asymptotic Bounds (Cont)** 

- 口 The number of jobs _N_<sup>_*_</sup> at the knee is given by: 

D = N* Dmax � Z D + Z N* =Dmax 

- 口 If the number of jobs is more than _N_<sup>_*_</sup> , then we can say with certainty that there is queueing somewhere in the system. 

- 口 The asymptotic bounds can be easily explained to people who do not have any background in queueing theory or performance analysis. 

©2010 Raj Jain www.rajjain.com 

33-35 

## **Example 33.7** 

For the timesharing system considered in Example 33.2: DcPU = 5, DA = 4, DB = 3, Z = 18 D = DcPU + DA + DB = 5 + 4 + 3 = 12 Dmax = DcPU = 5 

The asymptotic bounds are: 

N 1 

R(N) ≥ max{ D, N Dmax � Z} = max{12, 5N � 18} 

©2010 Raj Jain www.rajjain.com 

33-36 



# **Example 33.7: Asymptotic Bounds** 





<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

33-37 



# **Example 33.7 (Cont)** 

- The knee occurs at: 



or 



- Thus, if there are more than 6 users on the system, there will certainly be queueing in the system. 

©2010 Raj Jain www.rajjain.com 

33-38 



## **Example 33.8** 

- How many terminals can be supported on the timesharing system of Example 33.2 if the response time has to be kept below 100 seconds? 

- Using the asymptotic bounds on the response time we get: 



- The response time will be more than 100, if: 



- That is, if: 



- the response time is bound to be more than 100. Thus, the system cannot support more than 23 users if a response time of less than 100 is required. 

©2010 Raj Jain www.rajjain.com 

33-39 



## **Summary** 

Utilization Law: Forced Flow Law: Little's Law: 

Ui XiSi = X Di Xi XVi Qi XiRi R Σi 1 RiVi 

> General Response Time Law: R Σi 1 RiVi Interactive Response Time Law: R xN-Z Asymptotic Bounds: R max{D, N Dmax � Z} X min{1/Dmax, N/(D + Z)} 

口 Symbols: 

- Sum of service demands on all devices = Σi Di Total service demand per job for ith device = SiVi Service demand on the bottleneck device = maxi{Di} 

D Di Dmax N Qi R Ri Si 

- Number of jobs in the system 

- Number in the ith device 

- System response time 

- Response time per visit to the ith device 

- Service time per visit to the ith device Utilization of ith device 

Ui Vi X 

- Number of visits per job to the ith device System throughput 

Xi Z 

- Throughput of the ith device 

- Think time 

©2010 Raj Jain www.rajjain.com 

33-40 



## **Homework** 

For a timesharing system with two disks (user and system), the probabilities for jobs completing the service at the CPU were found to be 0. **75** to disk A, **0.15** to disk B, and **0.1** to the terminals. The user think time was measured to be 5 seconds, the disk service times are 30 milliseconds and 25 milliseconds, while the average service time per visit to the CPU was 40 milliseconds. 

Using the queueing network model shown in Figure 32.8 answer the following for this system: 

- a. For each job, what are the visit ratios for CPU, disk A, and disk B? b. For each device, what is the total service demand? 

- c. If disk A utilization is **50** %, what is the utilization of the CPU and disk B? 

- d. If the utilization of disk B is 8%, what is the average response time when there are 20 users on the system? 

©2010 Raj Jain www.rajjain.com 

33-41 



## **Homework (Cont)** 

- e. What is the bottleneck device? 

- f. What is the minimum average response time? 

- g. What is the maximum possible disk A utilization for this configuration? 

- h. What is the maximum possible throughput of this system? 

- i. What changes in CPU speed would you recommend to achieve a response time of ten seconds with **30** users? Would you also need a faster disk A or disk B? 

- j. Write the expressions for asymptotic bounds on throughput and response time. 

©2010 Raj Jain www.rajjain.com 

33-42 



## **Homework (Cont)** 

For this system which device would be the bottleneck if: k. The CPU is replaced by another unit that is twice as fast? l. disk A is replaced by another unit that is twice as slow? m. disk B is replaced by another unit that is twice as slow? n. The memory size is reduced so that the jobs make **25** times more visits to disk B due to increased page faults? 

©2010 Raj Jain www.rajjain.com 

33-43 

