

# **Convolution Algorithm** 

©2010 Raj Jain www.rajjain.com 

35-1 



<!-- Start of picture text -->
Overview<br><!-- End of picture text -->



1. Distribution of Jobs in a system 2. Computing the normalizing constant G(N) 3. Computing performance using G(N) 4. Modeling timesharing systems 

©2010 Raj Jain www.rajjain.com 

35-2 



## **Convolution Algorithm** 

- Mean value analysis (MVA) provides only average queue lengths and response times. 

- Convolution Algorithm provides more detailed information, e.g., Distribution or variance of queue lengths and response times. 

   - What is the probability of two disks being busy at the same time? 

   - What is the probability is of having more than five jobs at a disk? 

©2010 Raj Jain www.rajjain.com 

35-3 

## **Distribution of Jobs in A System** 

> 口 Assume load-independent servers. (Terminals are considered later.) 

> 口 At any instant, the state of such a network 

n = {n1, n2, . . . ,nM } 

> 口 Gordon and Newell (1967) showed that the probability of the system being in state **n** is: 

)n2 . . . D<sup>nM</sup> Di 1 D22 M P(n1, 2, . , nM) = G(N) Here, _Di_ is the total service demand per job for the _i_ -th device, is the total number of jobs in the system, and _G(N)_ is a normalizing constant such that the probabilities for all states add up to one. N =∑ni 

©2010 Raj Jain www.rajjain.com 

35-4 

**Distribution of Jobs in A System (Cont)** n1D2n2 DM<sup>nM</sup> G(N) = ∑(D11 

n 

_G(N)_ can become too large or too small causing overflow/underflow. Avoided by scaling all service demands _Di_ 's by α before computing _G(N)_ . Let _yi=_ α _Di_ . Then, 

n1 n2 nM yM P(n1, 2, . , nm) =<sup>y11y2</sup> G(N) n1 n2 nM One possible choice for α would be: YM G(N) = ∑(y11 y2 口 In any case, the choice of α should not affect the probabilities. n 1 

α M i=1 1 ∑M Di 

©2010 Raj Jain www.rajjain.com 

35-5 



<!-- Start of picture text -->
Example 35.1<br>Sys.<br>Disk<br>13 × 0.018<br>CPU<br>20 × 0.039<br>User<br>Disk<br>6×0.026<br><!-- End of picture text -->

- 口 Consider a batch computer system consisting of a processor, and two disks. 

- 口 The service times are 39 milliseconds per visit to CPU, 180 milliseconds per visit to disk A, and 260 milliseconds to disk B. 

- 口 Each batch job makes 13 I/O requests to disk A, and 6 I/O requests to the disk B. 

- 口 Compute the state probabilities when the multiprogramming level is 3. 

©2010 Raj Jain www.rajjain.com 

35-6 

## **Example 35.1 (Cont)** 

口 The service times are: _SCPU=0.039, SA=0.18, SB=0.26_ 口 The visit ratios are: _VCPU=13+6+1=20, VA=13, VB=6_ 口 Total service demands are: 

DcPU = 20 × 0.039 = 0.78 DA = 13 × 0.18 = 2.34 DB = 6 × 0.26 = 1.56 

> 口 For the scaling factor, we arbitrarily choose α _=1/0.78_ . 口 This results in _yCPU=1, yA=3, and yB=2_ . 

©2010 Raj Jain www.rajjain.com 

35-7 

## **Example 35.1 (Cont)** 

> 口 The system can be in any one of the Number of Jobs at Numerator Probability ten states. CPU B A ∏i yii Disk Disk 

> 口 For each state, we 0 0 3 8 0.089 first determine the 0 1 2 12 0.133 product ∏ i yini, add 0 2 1 18 0.200 all the products to 0 3 0 27 0.300 find _G(N)_ , and 1 0 2 4 0.044 1 1 1 6 0.067 then divide each 1 2 0 9 0.100 individual product 2 0 1 2 0.022 by _G(N)_ to get the 2 1 0 3 0.033 desired probability. 3 0 0 1 0.011 ∑ G(N)= 90 1.000 

©2010 Raj Jain www.rajjain.com 

35-8 

**Convolution Algorithm for Computing G(N)** 口 Gordon and Newell's method requires us to enumerate all possible states. 

> 口 For a system with _N_ jobs and _M_ devices, the number of states is given by: 

N + M � 1 M-1 

- 口 This number is of the order of _N_<sup>_M-1_</sup> and is usually very large. 

©2010 Raj Jain www.rajjain.com 

35-9 

### **Convolution Algorithm (Cont)** 

口 Buzen (1973)'s _convolution_ method is based on the following mathematical identity, which is true for all _k_ and _yi_ 's: 



<!-- Start of picture text -->
k k k<br>∑∏(yi)ni ∑ ∏(yi)ni + ∑ ∏(yi)n )ni<br>n i=1 n|nk=0i=1 n|nk>0i=1<br>k k<br>∑ ∏(yi)ni + yk ∑∏(yi)n )ni<br>n|nk=0i=1 n�i=1<br><!-- End of picture text -->

Here, **_n_** is the set of all possible state vectors _{n1, n2, …, nk }_ such that                        ; and _n_<sup>_-_</sup> is the set of all possible state vectors such that                       . ∑i ni = n � 1 

©2010 Raj Jain www.rajjain.com 

35-10 



### **Convolution Algorithm (Cont)** 

- First break the sum into two sums -- a sum belonging to states in which _nk_ is zero and a sum belonging to the remaining states. 

- Then the second sum is rewritten so that _yk_ , which is common to all terms in the second sum, is factored out. 

©2010 Raj Jain www.rajjain.com 

35-11 

## **Example 35.2** 

Consider the central server model of Example 35.1. To compute _G(N)_ we need to compute the following sum: G(N) = yiy2y30 3 + y1y2y3 + y1y2y3 + y1y2y3 + y1y2y3 - yiy2ys + yiy2y3 + yiy2y3 + yiy2y3 + yiy2y3 The powers of _yi_ 's in the above sum correspond to the ten states (specified by number of jobs at various devices) G(N) =(y1iy2 + y1y2 + y2y2 + y1y2) + y3(y1y2y3 + yiy2y3 + yiy2y3 + y1y2y3 + y1y2y3 + yiy2y3) By separating out the terms containing _y30_ , the above sum can be rewritten as follows: G(N) = (yiyzy3 + y1y2y3 + y1y2y3 + yiy2y3) + (y1y2y3 - yiy2y3 + yiy2y3 + yiy2y3 + yiy2y3 + yiy2y3) 

©2010 Raj Jain www.rajjain.com 

35-12 

## **Example 35.2 (Cont)** 

- 口 Since _y3_ is common to all terms in the second part, the sum can also be written as: 

- G(N) = ((y1y2 + y1y2 + y2y2 + y1y2) + y3(y1y2y3 + (ERRTR + RRTR + RRTR + RRTR + ERRTR 

- 0 Notice that the first part contains terms corresponding to the states of a system with one less device (there is no _y3_ ). 

- 口 The terms inside the paranthesis in the second part correspond to the states of a system with one less user (two users instead of three). 

- 口 This allows the problem of determining _G(N)_ to be divided into two smaller problems. 

©2010 Raj Jain www.rajjain.com 

35-13 

**Convolution Algorithm (Cont)** k 口 If we define _g(n, k)_ as follows: yi IZ = (yu)b<sup>ni</sup> n i=1 

口 Then, g(n, k) = g(n, k � 1) + ykg(n � 1, k) 

口 The initial values for the auxiliary function are: g(n,0) = 0 n = 1,2, . . . , N g(0, k) = 1 k = 1, 2, . . , M 

- 口 This results in a simple algorithm for computing _g(N, M)._ 

©2010 Raj Jain www.rajjain.com 

35-14 

## **Convolution Algorithm: Tabular Format** 



<!-- Start of picture text -->
y1 y2 Yk yM<br>0 1 1 1 1<br>1<br>2<br>3<br>g(n � 1, k)<br>↓×yk<br>n<br>y1 g(n, k � 1) → g(n, k)<br>N N<br>y1 g(N, M)<br>The (n, k)th entry in the table is g(n, k).<br><!-- End of picture text -->

> 口 It is is obtained by adding together the value immediately to its left and the value immediately above multiplied by the corresponding column variable _yk_ . 

©2010 Raj Jain www.rajjain.com 

35-15 

**Convolution Algorithm (Cont)** 口 It is sufficient to store just one column _{G[0], G[1], …, G[N]}_ and use the following algorithm: 

FOR k ← 1 TO M DO FOR n ← 1 TO N DO :[-], × [] + [], → [], 

©2010 Raj Jain www.rajjain.com 

35-16 

## **Example 35.3** 

> 口 Consider the central server model of Example 35.1 again. 



<!-- Start of picture text -->
Sys.<br>Disk<br>13 × 0.018<br>CPU<br>20 ×0.039<br>User<br>Disk<br>6 × 0.026<br>YCPU YA YB<br>n =1 =3 =2<br>0 1 1 1<br>1 1 4 6<br>2 1 13 25<br>3 1 40 90<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

35-17 

## **Computing Performance Using G(N)** 



<!-- Start of picture text -->
Queue Length Distributions:<br>n2 nM<br>YM<br>G(N � j)<br>P(ni ≥ j) = ∑ y1 y2<br>G(N) G(N)<br>n|ni≥j<br><!-- End of picture text -->

(I + ? ?u)d � (l ?u)d = (l = ?u)d yi (G(N � j) � yiG(N � j � 1)) (N) 

Mean number of jobs at the _i_ th device _E[ni]_ is: N N G(N � j) Qi = E[ni] = ∑ P(ni ≥ j) = ∑<sup>yi</sup> G(N) j=1 j=1 

©2010 Raj Jain www.rajjain.com 

35-18 

### **Computing Performance Using G(N) (Cont)** 

口 The joint probability of having _j_ or more jobs at _i_ th device and l or more jobs at _k_ th device is: 

G(N � j � l) P(ni ≥ j, nk ≥ l) = y i yk G(N) Utilizations: The device utilization is the same as the probability of having one or more jobs at the device: Ui = P(ni ≥ 1) = yi�G(N)G(N � 1) Throughputs: From utilization law: Ui Xi = S i 

©2010 Raj Jain www.rajjain.com 

35-19 

**Computing Performance Using G(N) (Cont)** 

> 口 The system throughput is given by the forced flow law: Xi Ui G(N � 1) X =Vi Di =α G(N) 

> 口 Response Times: The mean response time of a device is given by Little's law: 

Qi Qi Ri =Xi XVi 

口 The mean system response time is given by the general response time law: W R=∑RiVi i=1 

©2010 Raj Jain www.rajjain.com 

35-20 

## **Example 35.4** 

Consider the central server model of Example 35.1 For this system: _G(1)=6, G(2)=25, and G(3)=90._ Queue Length Distributions: The probability of having two or more jobs at disk A is: 6 G(N �2) 32 = 0.6 P(nA ≥ 2) = yA 90 G(N) The probability of exactly one job at disk A is: YA P(nA = 1) (G(N � 1) � yAG(N � 2)) (N)D 3 21 (25 � 3 × 6) = = 0.233 90 90 

©2010 Raj Jain www.rajjain.com 

35-21 

**Example 35.4 (Cont)** The probability of exactly zero, two, and three jobs: yA = (0 = ∀u)d (G(N � 0) � yAG(N � 1)) (N)D 90-3×25= 0.166 90 yA = (z = ∀u)d (G(N � 2) � yAG(N � 3)) G(N) 26-3×1 32 = 0.3 90 yA P(nA = 3) (G(N � 3) � yAG(N � 4)) G(N) 331-3×0= 0.3 90 



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

35-22 

## **Example 35.4 (Cont)** 

We can compute its mean, variance, and any higher-order statistics of queue length at disk A: N E[nA] = ∑jP(nA = j) j=1 

1 × 0.233 + 2 × 0.3 + 3 × 0.3 = 1.733 N 

E[n2] = ∑j2P(nA = j) j=1 12 × 0.233 + 22 × 0.3 + 32 × 0.3 = 4.133 Var[nA] = E[n2] � (E[nA])2 4.133 - 1.7332 = 1.13 

©2010 Raj Jain www.rajjain.com 

35-23 

## **Example 35.4 (Cont)** 

> 口 The probability that both disks are busy: G(N � 2)<sup>3×2×6</sup> 36 P(nA ≥ 1, nB ≥ 1) = yAyB G(N) 90 90= 0.4 

> 口 The mean queue lengths at the three service centers are: N G(N � j) _ 1×25+12×6+13×1 25+6+1 32 = 0.356 QCPU =∑yCPU 90 90 90 G(N) j=1 N G(N � j) _  3 × 25+ 32× 6+ 33× 1 **7** 5 + 54 + 27 156 QA =∑ G(N) 90 90 90 = 1.733 j=1 N G(N � j) _2×25+22×6+23×1550 + 24 + 8 82 = 0.911 QB =∑yB G(N) 90 90 90 j=1 

©2010 Raj Jain www.rajjain.com 

35-24 

## **Example 35.4 (Cont)** 

0 As a check, note that the three queue lengths sum up to 3 which is the total number of jobs in the system. Utilizations: The CPU utilization is: G(N -1) 25 UcPU = P(nCPU ≥ 1) = yCPU = 0.278 90 G(N) 

口 Throughputs: The system throughput is: G(N-1) 1 25 X = α X = 0.356 jobs/second G(N) 0.78 90 The CPU throughput is: 

XcPU = XVcPU = 0.356 × 20 = 7.12 jobs/second 

©2010 Raj Jain www.rajjain.com 

35-25 

## **Example 35.4 (Cont)** 

0 Response Times: QCPU 0.356 RcPU = = 0.05 seconds XVCPU 0.356 × 20 QA 1.733 RA = = 0.37 seconds XVA 0.356 × 13 QB 0.911 RB = = 0.43 seconds 0.356 × 6 XVB 

©2010 Raj Jain www.rajjain.com 

35-26 

**Example 35.4 (Cont)** 0 The mean system response time as given by the general response time law is: 

20 48 = 9 ×40 + ×20 + 02 × 00 = = i 

As a check, we can use Little's law to find the mean number of jobs in the system: 

N = X R = 0.356 × 8.42 = 3 

©2010 Raj Jain www.rajjain.com 

35-27 

## **Timesharing Systems** 

- 口 One set of terminals that are modeled as delay centers with think-time Z. 

> 口 Assume that the terminals are zero<sup>th</sup> device and: y0 g(n, 0) = n = 1, 2, . . . , N n! Here, _y0=_ α _Z_ is the scaled value of the think time. 

- 口 The system state is now represented by a M+1 component vector **_n_** _= {n_ **_0_** _, n1, …, nM },_ where _ni_ is the number of jobs at the _i_ th device, _n0_ is the number of jobs at the terminals. 



©2010 Raj Jain www.rajjain.com 

35-28 

## **Timesharing Systems (Cont)** 

- 口 The state probabilities are given by: n0 n1 n2 nM M 

- P(n0, n1, . . , nm) =<sup>yo y1 y2</sup> n0!G(N) 

- 口 If there is more than one delay center in the network, they can all be combined into one service center by adding their total demands _Di_ to Z. 

- 口 The computed value of _G(N)_ is still correct and _n0_ now represents the sum of queue lengths at all delay centers. 

- 口 The mean queue lengths at individual delay centers are proportional to their service demands _Di_ . 

- 口 The equations for system performance metrics given earlier are still valid. 

©2010 Raj Jain www.rajjain.com 

35-29 

## **Timesharing Systems (Cont)** 

- 口 The queue length distribution formulas apply to devices other than terminals. 

- 口 See Buzen 1973 for queue length distributions for terminals 口 The mean queue lengths and device utilizations for the terminals: 

- 口 Mean Queue Length: Using Little's law _Q0 = X Z_ 

- 口 Utilizations: Using the utilization law 

   - _U0 = X Z_ 

> 口 Utilization of individual terminals is: Uo XZ Z = z∩N N R + Z 

©2010 Raj Jain www.rajjain.com 

35-30 



## **Example 35.5** 

- Consider a timesharing system with 3 terminals.  An average 

- user makes 13 I/O requests to disk A, and six I/O requests to disk B. The service times per visit to the CPU, disk A, and disk B are 39 milliseconds, 180 milliseconds, and 260 milliseconds, respectively. The users have an average think time of 4.68 seconds. 



- For this system: 

- The service times are: _SCPU=0.039, SA=0.18, SB=0.26_ 

- � The visit ratios are: _VCPU=13+6+1=20, VA=13, VB=6_ 

©2010 Raj Jain www.rajjain.com 

35-31 

## **Example 35.5 (Cont)** 

> 口 Total service demands are: DcPU = 20 × 0.039 = 0.78 DA = 13 × 0.18 = 2.34 DB = 6 × 0.26 = 1.56 

- 0 and _Z=4.68_ 

- 口 For the scaling factor, we once again choose α _=1/0.78_ . This results in _y0=6, yCPU=1, yA=3, and yB=2._ 

- 口 The nth row of the terminal column is _y0n/n!._ 

©2010 Raj Jain www.rajjain.com 

35-32 

## **Example 35.5 (Cont)** 



<!-- Start of picture text -->
YCPU YA YB<br>yo<br>n =6 =1 =3 =2<br>0 1 1 1 1<br>1 6 7 10 12<br>2 18 25 55 79<br>3 36 61 226 384<br><!-- End of picture text -->

口 _G(0)=1, G(1)=12, G(2)=79, G(3)=384._ 3+4-1 口 The total number of system states is                            or _20_ . 4-1 

©2010 Raj Jain www.rajjain.com 

35-33 

## **Example 35.5 (Cont)** 

> 口 Can compute any desired statistics on the queue length of any device including terminals. 

> 口 For example, the probability of two jobs at the terminals is _0.094 + 0.141 + 0.047 = 0.282._ 

> 口 Similarly, the probability of one job at disk A is _0.031+0.016+0.008+0.094+0.0 47+0.141=0.336._ 



<!-- Start of picture text -->
Number of Jobs at Probability<br>Term- Disk Disk<br>inals CPU A B<br>0 0 0 3 0.021<br>0 0 1 2 0.031<br>0 0 2 1 0.047<br>0 0 3 0 0.070<br>0 1 0 2 0.010<br>0 1 1 1 0.016<br>0 1 2 0 0.023<br>0 2 0 1 0.005<br>0 2 1 0 0.008<br>0 3 0 0 0.003<br>1 0 0 2 0.063<br>1 0 1 1 0.094<br>1 0 2 0 0.141<br>1 1 0 1 0.031<br>1 1 1 0 0.047<br>1 2 0 0 0.016<br>2 0 0 1 0.094<br>2 0 1 0 0.141<br>2 1 0 0 0.047<br>3 0 0 0 0.094<br>Total = 1.000<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

35-34 

## **State Probabilities for Example** 

Without the table, the probability of one job at disk A: G(N � 1) 79 =0.617 = 31 P(nA ≥ 1) = yA G(N) 384 G(N � 2) 12 = 0.281 = 32 384 P(nA ≥ 2) = y2 G(N) 

P(nA = 1) = P(nA ≥ 1) � P(nA ≥ 2) = 0.617 � 0.281 = 0.336 Similarly, probabilities of _0, 2,_ and _3_ jobs at disk A can be shown to be _0.383, 0.211_ , and _0.070_ . 

Using these values, the average queue length at disk A can be shown to be _0.97_ 

Variance of the queue length is _0.87._ 

©2010 Raj Jain www.rajjain.com 

35-35 

## **Example 35.5 (Cont)** 

0 The system throughput is: G(N -1) 1 79 X = α X = 0.264 G(N) 0.78 384 

The device utilizations are: 

UcPU = X DcPU = 0.264 × 0.78 = 0.206 UA = X DA = 0.264 × 2.34 = 0.618 UB = X DB = 0.264 × 1.56 = 0.412 

©2010 Raj Jain www.rajjain.com 

35-36 

## **Example 35.5 (Cont)** 

口 The average number of jobs at the devices are: N 384 384 QCPU =∑yCPU<sup>G(N � j) _ 11 × 79 + 12 × 12 + 13 × 192= 0.240</sup> G(N) j N 372 G(N � j) _ 31 × 79 + 32 × 12 + 33 × 1 : = 0.969 QA =∑ G(N) 384 384 j N G(N � j) _ 21 × 79 + 22 × 12 + 23 × 1<sup>214</sup> = 0.557 QB =∑ 384 384 G(N) j Qterm = N � (QcPU + QA + QB) = 3 � (0.240 + 0.969 + 0.557) = 1.234 

©2010 Raj Jain www.rajjain.com 

35-37 

## **Example 35.5 (Cont)** 

The device response times are: 0.240 RCPU = QCPU/(XVcPU) = = 0.045 seconds 0.264 × 20 0.969 RA = QA/(XVA) = = 0.283 seconds 0.264 × 13 0.557 RB = QB/(XVB) = = 0.352 seconds 0.264×6 

The system response time is: R = ∑ RiVi = 0.045 × 20 + 0.283 × 13 + 0.352 × 6 = 6.694 seconds We can check the computation by computing the average number of jobs in the system: N = X(R + Z) = 0.264(6.694 + 4.68) = 3 

©2010 Raj Jain www.rajjain.com 

35-38 

## **Summary** 



nM Gordon and Newell: DM P(n1, 2, . , n ) =<sup>Dn11D22</sup> G(N) A system with _N_ jobs and _M_ devices has approx _N_<sup>_M-1_</sup> states Convolution algorithm allows G(N) to be computed using _NM_ computations g(n, k) = g(n, k � 1) + ykg(n � 1, k) 口 Allows getting variance and other higher order statistics 

©2010 Raj Jain www.rajjain.com 

35-39 



## **Homework** 

For a timesharing system with two disks (user and system), the probabilities for jobs completing the service at the CPU were found to be 0. **75** to disk A, **0.15** to disk B, and **0.1** to the terminals. The user think time was measured to be 5 seconds, the disk service times are 30 milliseconds and 25 milliseconds, while the average service time per visit to the CPU was 40 milliseconds. 

Analyze this system using convolution method and determine the distribution of queue lengths when there are 3 users on the system. 

©2010 Raj Jain www.rajjain.com 

35-40 

