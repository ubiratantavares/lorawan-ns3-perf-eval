

# **Mean Value Analysis and Related Techniques** 

©2010 Raj Jain www.rajjain.com 

34-1 



**Overview** 

1. Analysis of Open Queueing Networks 

2. Mean-Value Analysis 

3. Approximate MVA 

4. Balanced Job Bounds 

©2010 Raj Jain www.rajjain.com 

34-2 



## **Analysis of Open Queueing Networks** 

- Used to represent transaction processing systems, such as airline reservation systems, or banking systems. 

- Transaction arrival rate is not dependent on the load on the computer system. 

- Arrivals are modeled as a Poisson process with a mean arrival rate λ . 

- Exact analysis of such systems 

- **Assumption** : All devices in the system can be modeled as either **fixed-capacity service centers** (single server with exponentially distributed service time) or **delay centers** (infinite servers with exponentially distributed service time). 

©2010 Raj Jain www.rajjain.com 

34-3 



## **Analysis of Open Queueing Networks** 

- For all fixed capacity service centers in an open queueing network, the response time is: 

_Ri = Si (1+Qi)_ 

- On arrival at the _i_<sup>th</sup> device, the job sees _Qi_ jobs ahead (including the one in service) and expects to wait _Qi S_ i seconds. Including the service to itself, the job should expect a total response time of _Si(1+Qi)_ . 

- **Assumption** : Service is memory-less (not operationally testable) ⇒ Not an operational law 

- Without the memory-less assumption, we would also need to know the time that the job currently in service has already consumed. 

©2010 Raj Jain www.rajjain.com 

34-4 



## **Mean Performance** 

- Assuming _job flow balance_ , the throughput of the system is equal to the arrival rate: 

   - _X =_ λ 

- The throughput of _i_<sup>th</sup> device, using the _forced flow law_ is: _Xi = X Vi_ 

- The utilization of the _i_<sup>th</sup> device, using the _utilization law_ is: _Ui = Xi Si = X Vi Si =_ λ _Di_ 

- The queue length of _i_<sup>th</sup> device, using Little's law is: _Qi = Xi Ri = Xi Si(1+Qi) =Ui(1+Qi)_ 

- Or _Qi = Ui/(1-Ui)_ 

- Notice that the above equation for _Qi_ is identical to the equation for M/M/1 queues. 

©2010 Raj Jain www.rajjain.com 

34-5 

**Mean Performance** 口 The device response times are: Si Ri =1-Ui 

> 口 In delay centers, there are infinite servers and, therefore: Ri =Si Qi RiXi = SiXVi = X Di = Ui 

- 口 Notice that the utilization of the delay center represents the mean number of jobs receiving service and does not need to be less than one. 

©2010 Raj Jain www.rajjain.com 

34-6 

## **Example 34.1** 

File server consisting of a CPU and two disks, A and B. With 6 clients systems: 



<!-- Start of picture text -->
-10<br>-10<br>1n<br>—10<br><!-- End of picture text -->

Observation interval = 3600 sec Number of client requests = 10800 CPU busy time = 1728 sec Disk A busy time = 1512 sec Disk B busy time = 2592 sec Number of visits (I/O requests) to Disk A = 75600 u0 = o tr o (bs o ss o 00 

©2010 Raj Jain www.rajjain.com 

34-7 



## **Example 34.1 (Cont)** 

X Throughput = 10800/3600 3 client requests per sec VA 75600/10800 = 7 visits per client request to disk A VB 86400/10800 = 8 visits per client request to disk B VcPU 1+7+8 

#### DcPU DA 

##### DB 

### ScPU SA SB 

16 visits per client requests to CPU 17e e  e n  ne  =  st 1512/10800 

- 0.14 sec of disk A time per client request 2592/10800 

- 0.24 sec of disk B time per client request 0.16/16 = 0.01 sec per visit to CPU 0.14/7 = 0.02 sec per visit to disk A 0.. v s e ss  = 4 

©2010 Raj Jain www.rajjain.com 

34-8 

**Example 34.1 (Cont)** Device utilizations using the utilization law are: UcPU X DcPU = 3 × 0.16 = 0.48 UA X DA = 3 × 0.14 = 0.42 UB XDB = 3 × 0.24 = 0.72 

©2010 Raj Jain www.rajjain.com 

34-9 

## **Example 34.1 (Cont)** 

The device response times using Equation 34.2 are: RcPU SCPU/(1 �UcPU) 0.01/(1 � 0.48) = 0.0192 sec 

RA SA/(1 � UA) = 0.02/(1 � 0.42) = 0.0345 sec RB SB/(1 � UB) = 0.03/(1 � 0.72) = 0.107 sec 

Server response time: R = ∑ViRi 16 × 0.0192 + 7 × 0.0345 + 8 × 0.107 1.406 sec 

We can quantify the impact of the following changes: 

©2010 Raj Jain www.rajjain.com 

34-10 

## **Example 34.1 (Cont)** 

Q: What if we increase the number of clients to 8? ⇒ Request arrival rate will go up by a factor of 8/6. X = 4 requests/sec UcPU X DcPU = 4 × 0.16 = 0.64 UA X DA = 4 × 0.14 = 0.56 UB XDB = 4 × 0.24 = 0.96 RcPU SCPU/(1�UcPU) 0.01/(1 � 0.64) = 0.0278 sec RA SA/(1 � UA) = 0.02/(1 � 0.56) = 0.0455 sec RB SB/(1 � UB) = 0.03/(1 � 0.96) = 0.75 sec R = 1 16 × 0.0278 + 7 × 0.0455 + 8 × 0.75 = 6.76 sec Conclusion: Server response time will degrade by a factor of 6.76/1.406= 4.8 

©2010 Raj Jain www.rajjain.com 

34-11 

## **Example 34.1 (Cont)** 

Q: What if we use a cache for disk B with a hit rate of 50%, although it increases the CPU overhead by 30% and the disk B service time (per I/O) by 10%. A: 

0.5 × 8 = 4 VB SCPU 1.3 × 0.01 = 0.013 ⇒ DcpU = 0.208 sec SB 1.1 × 0.03 = 0.033 ⇒ DB = 4 × 0.033 = 0.132 sec 

©2010 Raj Jain www.rajjain.com 

34-12 

## **Example 34.1 (Cont)** 

The analysis of the changed systems is as follows: UCPU = X DcPU = 3 × 0.208 = 0.624 UA = XDA = 3 × 0.14 = 0.42 UB X DB = 3 × 0.132 = 0.396 RCPU (00 - )/ = (-)/24) 0.0346 sec 

RA = SA/(1 � UA) = 0.02/(1 � 0.42) = 0.0345 sec RB = SB/(1 � UB) = 0.033/(1 � 0.396) = 0.0546 sec R = 16 × 0.0346 + 7 × 0.0345 + 4 × 0.0546 = 1.013 sec Thus, if we use a cache for Disk B, the server response time will improve by _(1.406-1.013)/1.406 = 28%._ 

©2010 Raj Jain www.rajjain.com 

34-13 

## **Example 34.1 (Cont)** 

Q: What if we have a lower cost server with only one disk (disk A) and direct all I/O requests to it? VB = 0 

VA = 7+ 8= 15 DcPU = 0.16 sec (as before) DA 15 × 0.02 = 0.3 sec UcPU XDcPU = 3 × 0.16 = 0.48 UA XDA = 3 × 0.3 = 0.90 RcPU ScPU/(1 � UcPU) = 0.01/(1 � 0.48) = 0.0192 sec RA 5 0 = (060 - 1)/00 = (Ω - 1)/ R 16 × 0.0192 + 15 × 0.2 = 3.31 sec A: the server response time will degrade by a factor of 3.31/1.406 = 2.35 

©2010 Raj Jain www.rajjain.com 

34-14 



## **Mean-Value Analysis (MVA)** 

- Mean-value analysis ( **MVA** ) allows solving closed queueing networks in a manner similar to that used for open queueing networks 

- It gives the mean performance. The variance computation is not possible using this technique. 

- Initially limit to fixed-capacity service centers. Delay centers are considered later. Load-dependent service centers are also considered later. 

- Given a closed queueing network with _N_ jobs: _Ri(N) = Si (1+Qi(N-1))_ 

- � Here, _Qi(N-1)_ is the mean queue length at _i_<sup>th</sup> device with _N-1_ jobs in the network. 

- It assumes that the service is memoryless 

©2010 Raj Jain www.rajjain.com 

34-15 

## **Mean-Value Analysis (MVA)** 

Since the performance with no users ( N=0 ) can be easily computed, performance for any number of users can be computed iteratively. 

- 口 Given the response times at individual devices, the system response time using the general response time law is: M 

M 

R(N) = ∑ViRi(N) i=1 The system throughput using the interactive response time law is: N X(N) =R(N) + Z 

©2010 Raj Jain www.rajjain.com 

34-16 



## **Mean-Value Analysis (MVA)** 

- The device throughputs measured in terms of jobs per second are: 

_Xi(N)= X(N) Vi_ 

- The device queue lengths with _N_ jobs in the network using Little's law are: _Qi(N)= Xi(N) Ri(N)= X(N) Vi Ri(N)_ 

- Response time equation for delay centers is simply: _Ri(N) = Si_ 

- Earlier equations for device throughputs and queue lengths apply to delay centers as well. _Qi(0)=0_ 

©2010 Raj Jain www.rajjain.com 

34-17 

## **Example 34.2** 

Consider a timesharing system Each user request makes ten I/O requests to disk A, and five I/O requests to disk B. 

- 1 The service times per visit to disk A and disk B are 300 and 200 milliseconds, respectively. 



<!-- Start of picture text -->
10<br>1<br><!-- End of picture text -->

Each request takes two seconds of CPU time and the user think time is four seconds. SA = 0.3, VA = 10 ⇒ DA = 3 SB = 0.2, VB = 5 ⇒ DB = 1 DcPU = 2, VcPU = VA + VB + 1 = 16 ⇒ SCPU = 0.125 Z = 4, and N = 20 

©2010 Raj Jain www.rajjain.com 

34-18 

## **Example 34.2 (Cont)** 

1 Initialization: Y Number of users: _N=0_ Device queue lengths: _QCPU=0 ,  QA=0 ,  QB = 0_ Iteration 1: Number of users:  N=1 Device response times: RcPU = ScPU(1 + QcPU) = 0.125(1 + 0) = 0.125 RA = SA(1 + QA) = 0.3(1 + 0) = 0.3 RB = SB(1 + QB) = 0.2(1 + 0) = 0.2 System Response time: R = RCPUVCPU + RAVA + RBVB 0.125 × 16 + 0.3 × 10 + 0.2 × 5 = 6 

©2010 Raj Jain www.rajjain.com 

34-19 

## **Example 34.2 (Cont)** 

System Throughput: _X=N/(R+Z)=1/(6+4)=0.1_ Device queue lengths: QCPU = X RCPUVcPU = 0.1 × 0.125 × 16 = 0.2 QA = X RAVA = 0.1 × 0.3 × 10 = 0.3 QB = X RBVB = 0.1 × 0.2 × 5 = 0.1 

Iteration 2: 

Number of users: _N=2_ Device response times: RcPU = ScPU(1 + QcPU) = 0.125(1 + 0.2) = 0.15 RA = SA(1 + QA) = 0.3(1 + 0.3) = 0.39 RB = SB(1 + QB) = 0.2(1 + 0.1) = 0.22 

©2010 Raj Jain www.rajjain.com 

34-20 

## **Example 34.2 (Cont)** 

7 System Response time: R = RCPUVCPU + RAVA + RBVB 0.15 × 16 + 0.39 × 10 + 0.22 × 5 = 7.4 

System Throughput:  X=N/(R+Z)=2/(7.4+4)=0.175 Device queue lengths: QcPU = X RcPUVcPU = 0.175 × 0.15 × 16 = 0.421 QA = X RAVA = 0.175 × 0.39 × 10 = 0.684 QB = X RBVB = 0.175 × 0.22 × 5 = 0.193 

©2010 Raj Jain www.rajjain.com 

34-21 

## **MVA Results for Example 34.2** 

|Iteration<br>||Respon<br>|se Time<br>||System<br>|Q<br>|ueue Len<br>|gths<br>|
|---|---|---|---|---|---|---|---|---|
|#|<sup>CPU </sup>|<br> <sup>Disk A </sup>|<br> <sup>Disk B </sup>|System|Throughput|<br>CPU|<br> Disk A|<br> Disk B|
|1|0.125|0.300|0.200|6.000|0.100|0.200|0.300|0.100|
|2|0.150|0.390|0.220|7.400|0.175|0.421|0.684|0.193|
|3|0.178|0.505|0.239|9.088|0.229|0.651|1.158|0.273|
|4|0.206|0.647|0.255|11.051|0.266|0.878|1.721|0.338|
|5|0.235|0.816|0.268|13.256|0.290|1.088|2.365|0.388|
|17|0.370|3.962<br>|0.300|47.045|0.333|1.974|13.195|0.499|
|18|0.372|4.259|0.300|50.032|0.333|1.981|14.187|0.499|
|19|0.373|4.556|0.300|53.022|0.333|1.987|15.181|0.500|
|20|0.373|4.854|0.300|56.016|0.333|1.991|16.177|0.500|



- 口 MVA is applicable only if the network is a product form network. 

- 口 This means that the network should satisfy the conditions of job flow balance, one step behavior, and device homogeneity. 

- 口 Also assumes that all service centers are either fixed-capacity service centers or delay centers. 

- 口 In both cases, we assumed exponentially distributed service times. 

©2010 Raj Jain www.rajjain.com 

34-22 

## **Approximate MVA** 

> 口 Useful for large values of _N_ 

> 口 **Schweitzer's approximation** : 

Estimate the queue lengths with _N_ jobs and computing the response times and throughputs. The values so computed can be used to re-compute the queue lengths. Assumes that as the number of jobs in a network increases, the queue length at each device increases proportionately. 口 Analytically: Qi(N)= ai (Constant) ∀N N 

©2010 Raj Jain www.rajjain.com 

34-23 

## **Approximate MVA (Cont)** 

In particular, this implies: 

Qi(N � 1) Qi(N) N-1 N Or N-1 Qi(N � 1) = Qi(N) N MVA equations can, therefore, be written as follows: Ri(N) ((N)ON + )S<sup>Fixed-capacity centers</sup> Si Delay centers N X(N) Z +∑ViRi(N) Qi(N) X(N)ViRi(N) 

©2010 Raj Jain www.rajjain.com 

34-24 



## **Approximate MVA (Cont)** 

- If the new values of _Qi_ are not close to the old values ⇒ continue iterating. 

- If they are sufficiently close, we stop. 

©2010 Raj Jain www.rajjain.com 

34-25 

## **Example 34.3** 

Consider again the timesharing system of Example 34.1. Let us analyze this model using Schweitzer's approximation when there are 20 users on the system. The stopping criterion is to stop when the maximum absolute change in every queue length is less than 0.01. 

The system parameters are: 

SA = 0.3, VA = 10 ⇒ DA = 3 SB = 0.2, VB = 5 ⇒ DB = 1 

DcPU = 2, VcPU = VA + VB + 1 = 16 ⇒ SCPU = 0.125 Z=4 , and  N=20 

©2010 Raj Jain www.rajjain.com 

34-26 

## **Example 34.3 (Cont)** 

To initialize the queue lengths, we assume that the 20 jobs are equally distributed among the three queues of CPU, disk A, and disk B. QCPU = QA = QB = 20/3 = 6.67 

Iteration 1: 

Device response times: RcPU = ScPU(1 + QcPU) = 0.125(1 + 6.77) = 0.92 RA = SA(1 + QA) = 0.3(1 + 6.77) = 2.20 RB = SB(1 + QB) = 0.2(1 + 6.77) = 1.47 

System Response time: R = RCPUVCPU + RAVA + RBVB 0.92 × 16 + 2.20 × 10 + 1.47 × 5 = 44 

©2010 Raj Jain www.rajjain.com 

34-27 

## **Example 34.3 (Cont)** 

System throughput: _X=N/(R+Z)=20/(44+4)=0.42_ Y Device queue lengths: QcPU = X RcPUVcPU = 0.42 × 0.92 × 16 = 6.11 QA = X RAVA = 0.42 × 2.20 × 10 = 9.17 QB = X RBVB = 0.42 × 1.47 × 5 = 3.06 Maximum absolute change in device queue lengths: �Q =max{|6.67 � 6.11|, |6.67 � 9.17|, |6.67 � 3.06|} max{0.56, 2.5, 3.61} = 3.61 

©2010 Raj Jain www.rajjain.com 

34-28 



## **Example 34.3 (Cont)** 

|Iteration<br>||Respo<br>|nse Time<br>||System<br>|Q<br>|ueue Len<br>|gths<br>|
|---|---|---|---|---|---|---|---|---|
|#|CPU <br>|<br> Disk A <br>|<br> <sup>Disk B </sup>|System|Throughput|<br> CPU <br>|<br> Disk A <br>|<br> Disk B<br>|
|1<br>|0.92<br>|2.20<br>|1.47<br>|44.00<br>|0.42<br>|6.11<br>|9.17<br>|3.06<br>|
|2|0.85<br>|2.91<br>|0.78<br>|46.64<br>|0.39<br>|5.38<br>|11.50|1.54<br>|
|3<br>|0.76<br>|3.58<br>|0.49<br>|50.46|0.37<br>|4.49<br>|13.14|0.90<br>|
|4 <br>|0.66<br>|4.05<br>|0.37<br>|52.83<br>|0.35<br>|3.70<br>|14.24|0.65|
|5 <br>|0.56<br>|4.36<br>|0.32<br>|54.23<br>|0.34 <br>|3.10<br>|14.97<br>|0.56<br>|
|6|0.49<br>|4.57<br>|0.31<br>|55.08<br>|0.34<br>|2.67<br>|15.45<br>|0.52<br>|
|7|0.44<br>|4.70<br>|0.30<br>|55.62<br>|0.34<br>|2.37<br>|15.78<br>|0.50<br>|
|8|0.41<br>|4.80<br>|0.30<br>|55.97<br>|0.33<br>|2.17|16.00|0.49<br>|
|9|0.38<br>|4.86<br>|0.29<br>|56.20<br>|0.33<br>|2.04<br>|16.15<br>|0.49<br>|
|10|0.37<br>|4.90<br>|0.29<br>|56.35|0.33<br>|1.94<br>|16.25|0.48|
|11<br>|0.36<br>|4.93<br>|0.29<br>|56.45<br>|0.33<br>|1.88<br>|16.31<br>|0.48<br>|
|12 <br>|0.35<br>|4.95<br>|0.29<br>|56.52|0.33<br>|1.84<br>|16.35<br>|0.48<br>|
|13 <br>|0.34<br>|4.96<br>|0.29<br>|56.57<br>|0.33<br>|1.82<br>|16.38|0.48|
|14|0.34|4.97|0.29|56.59|0.33|1.80|16.40|0.48|
|15 <br>|0.34<br>|4.97<br>|0.29<br>|56.61|0.33<br>|1.79<br>|16.41<br>|0.48<br>|
|16|0.34|4.98|0.29|56.63|0.33|1.78|16.42|0.48|



©2010 Raj Jain www.rajjain.com 

34-29 



## **Example 34.3 (Cont)** 

- Common mistake: a small error in throughput does not imply that the approximation is satisfactory. The same applies to device utilizations, and the system response time. 

- In spite of a small error in any of these, the error in the device queue lengths may be quite large. 

©2010 Raj Jain www.rajjain.com 

34-30 

## **Example 34.3 (Cont)** 



<!-- Start of picture text -->
0.4 BO 3.2<br>MVA<br>Appruxiunate MVA<br>0.3 60 2.4<br>0.2 40 1.6<br>Throughpwt Respense time Q lengrh<br>0.1 20 0.8<br>MVA MYA<br>Approximate VVA Approximate VVA<br>0.00 5 10 I 15 I 0 5 10 15 20 0.0 0 5 10 I 15I 20<br>Number of users Yumber of users Number of users<br><!-- End of picture text -->

- 口 Note that the throughput reaches close to its final value within five iterations, while the response time reaches close to its final value within six iterations. 

> 口 Queue lengths take the longest to stabilize. 

> 口 Notice, that for all values of _N_ , the error in throughput is small; the error in response time is slightly larger; and error in queue lengths is the largest. 

©2010 Raj Jain www.rajjain.com 

34-31 



## **Balanced Job Bounds** 

- A system without a bottleneck device is called a balanced system. 

- Balanced system has a better performance than a similar unbalanced system 

   - ⇒ Allows getting two sided bounds on performance 

- An unbalanced system's performance can always be improved by replacing the bottleneck device with a faster device. 

- Balanced System: Total service time demands on all devices are equal. 

©2010 Raj Jain www.rajjain.com 

34-32 

## **Balanced Job Bounds (Cont)** 

口 Thus, the response time and throughput of a time-sharing system can be bounded as follows: 

D (N � 1)D max ≤ R(N) ≤ D+(N�1)Dmax (N � 1)D + Z 

N 1 N ≤ X(N) ≤ min D Z + D + (N � 1)Dmax 7c(N�1)D+Z<sup>(N-1)D</sup> DmaxZ + D + (N � 1)Davg D+z 

   - Here, _Davg=D/M_ is the average service demand per device. These equations are known as **balanced job bounds** . 

- 1 These bounds are very tight in that the upper and lower bound are very close to each other and to the actual performance. 

- 口 For batch systems, the bounds can be obtained by substituting _Z=0_ 

©2010 Raj Jain www.rajjain.com 

34-33 



## **Balanced Job Bounds (Cont)** 

- Assumption: All service centers except terminals are fixed-capacity service centers. 

- Terminals are represented by delay centers. No other delay centers are allowed because the presence of delay centers invalidates several arguments related to _Dmax_ and _Davg_ . 

©2010 Raj Jain www.rajjain.com 

34-34 



## **Derivation of Balanced Job Bounds** 

Steps: 

1. Derive an expression for the throughput and response time of a balanced system. 

2. Given an unbalanced system, construct a corresponding `best case' balanced system such that the number of devices is the same and the sum of demands is identical in the balanced and unbalanced systems. This produces the upper bounds on the performance. 

3. Construct a corresponding `worst case' balanced system such that each device has a demand equal to the bottleneck and the number of devices is adjusted to make the sum of demands identical in the balanced and unbalanced systems. This produces the lower bounds on performance. 

©2010 Raj Jain www.rajjain.com 

34-35 

## **Derivation (Cont)** 

- 口 Any timesharing system can be divided into two subsystems: the terminal subsystem consisting of terminals only, and the _central subsystem_ consisting of the remaining devices. 

- 口 Consider a system whose central subsystem is balanced in the sense that all _M_ devices have the same total service demand: D 

- Di =M 

- 口 Here,  D  is the sum of total service demands on the  M devices. 

- 口 Device response times using the mean-value analysis: Ri(N) = Si{1 + Qi(N � 1)} i = 1, 2, . . . , M 

©2010 Raj Jain www.rajjain.com 

34-36 

## **Derivation (Cont)** 

口 Since, the system is balanced, all _Qi_ 's are equal, and we have: Q(N � 1) Qi(N � 1) = W 

- 口 Here, _Q(j)_ (without any subscript) denotes the total number of jobs in the central subsystem when there are _j_ jobs in the system. 



<!-- Start of picture text -->
The number of jobs in the terminal subsystem is   j-Q(j) .<br>The system response time is given by:<br>M W<br>Q(N � 1)<br>R(N) = ∑ViRi(N) = ∑M D 1+ W<br>i=1 i=1<br>or D<br>R(N) = D + Q(N � 1)<br>M<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

34-37 

## **Derivation (Cont)** 

- A non-iterative procedure to bound _Q(N)_ is based on the following arguments. 

- 口 If we replace the system with  N  workstations so that each user has his own workstation and the workstations are identical to the original system, then the new environment would have a better response time and better throughput. 

- 口 The new environment consists of  N  single user systems and is, therefore, easy to model. Each user spends its time in cycles consisting of  Z  units of time thinking and  D  units of time computing. Each job has a probability  D/(D+Z)  of being in the central subsystem (not at the terminal). D 

- Q(N) N ≥D + Z 

©2010 Raj Jain www.rajjain.com 

34-38 

## **Derivation (Cont)** 

> 口 Now consider another environment like the previous one except that each user is given a workstation that is N  times slower than the system being modeled. This new environment has a total computing power equivalent to the original system, but there is no sharing. 

口 The users would be spending more time in the central subsystem. That is: ND Q(N) ≤ N ND + Z 

©2010 Raj Jain www.rajjain.com 

34-39 

## **Derivation (Cont)** 

口 The two equations above combined together result in the following bounds on the number of jobs at the devices D Q(N) ND D + Z N ND + Z 

D (N � 1)D (N � 1) ≤ Q(N � 1) ≤ (N � 1) D + Z (N � 1)D + Z 

- 口 In terms of response time, this results in the following bounds: 

D D D (N � 1)D D+ (N � 1) ≤ R(N) ≤ D + (N � 1) M D + Z M (N � 1)D + Z 

- 口 This completes the first step of the derivation. 

©2010 Raj Jain www.rajjain.com 

34-40 

## **Derivation (Cont)** 



<!-- Start of picture text -->
口<br>Step 2 :Suppose we have an unbalanced system such that the<br>service demands on i th device is   Di<br>M<br>1 ∑Di<br>i=1<br>Davg = M<br>Bound on the performance of the unbalanced system:<br>R(N) ≥ D + (N � 1)Davg D + ZD<br>and N<br>D<br>X(N) ≤Z + D + (N � 1)Davg D+z<br><!-- End of picture text -->

> 口 The expressions on the right-hand side are for the balanced system. This completes the second step of the derivation. 

©2010 Raj Jain www.rajjain.com 

34-41 

## **Derivation (Cont)** 

- 口 Step 3: Consider a balanced system in which _M'=D/Dmax_ devices have nonzero demands, each equal to _Dmax_ ; the remaining devices have zero demands and can, therefore, be deleted from the system. 

(N � 1)D D + (N � 1)Dmax ≥ R(N) (N � 1)D + Z N ≤ X(N) Z + D + (N � 1)Dmax (N�1)D+z(N-1)D 口 The expressions on the left-hand side are for the balanced system. 

- 口 Combining equations with asymptotic bounds we get the balanced job bounds. 

©2010 Raj Jain www.rajjain.com 

34-42 

## **Example 34.4** 

口 For the timesharing system of Example 34.1 Y _DCPU = 2 ,  DA = 3 ,  DB = 1 ,  Z = 4 D = DCPU + DA + DB = 2+3+1 = 6 Davg = D/3 = 2 Dmax = DA = 3_ The balanced job bounds are: N 1 N ≤ X(N) ≤ min -3 4 + 6 + (N � 1)2<sup>6(N-1)</sup> 4 + 6 + (N � 1)36+4<sup>6</sup> 6(N-1)+4 6(N �1) max 6(N � 1) + 4 

©2010 Raj Jain www.rajjain.com 

34-43 



## **Example 34.4 (Cont)** 



©2010 Raj Jain www.rajjain.com 

34-44 



## **Example 34.4 (Cont)** 

|N|Res<br>|ponseTi|me<br>|Th<br>|roughp|ut<br>|
|---|---|---|---|---|---|---|
||Lower||Upper<br>|Lower<br>||Upper<br>|
|#|BJB|MVA|BJB|BJB|MVA|BJB|
|1|6.000|6.000|6.000|0.100|0.100|0.100|
|2|7.200|7.400|7.800|0.169|0.175|0.179|
|3|8.400|9.088|10.500|0.207|0.229|0.242|
|4|9.600|11.051|13.364|0.230|0.266|0.294|
|5|11.000|13.256|16.286|0.246|0.290|0.333|
|15|41.000|41.089|46.091|0.299|0.333|0.333|
|16|44.000|44.064|49.085|0.301|0.333|0.333|
|17|47.000|47.045|52.080|0.303|0.333|0.333|
|18|50.000|50.032|55.075|0.305|0.333|0.333|
|19|53.000|53.022|58.071|0.306|0.333|0.333|
|20|56.000|56.016|61.068|0.307|0.333|0.333|



©2010 Raj Jain www.rajjain.com 

34-45 



## **Summary** 



1. Open queueing networks of M/M/1 or M/M/ ∞ can be analyzed exactly 

2. MVA allows exact analysis of closed queueing networks. Given performance of N-1 users, get performance for N users. 

3. Approximate MVA is used when there is a large number of users. Assume queue lengths for a system with N users and compute, response time, throughput, and queue lengths. 

4. Balanced Job bounds: A balanced system with _Di = Davg_ will have better performance and an unbalanced system with some devices at _Dmax_ and others at 0 will have worse performance. 

©2010 Raj Jain www.rajjain.com 

34-46 



## **Homework** 

For a timesharing system with two disks (user and system), the probabilities for jobs completing the service at the CPU were found to be 0. **75** to disk A, **0.15** to disk B, and **0.1** to the terminals. The user think time was measured to be 5 seconds, the disk service times are 30 milliseconds and 25 milliseconds, while the average service time per visit to the CPU was 40 milliseconds. 

Using the queueing network model shown in Figure 33.8: 

- a. Use MVA to compute system throughput and response time for N=1,…,5 interactive users 

- b. Use Schweitzer’s approximation to MVA with N=5 users. Use a starting value of 5/3 for each of the three device queue lengths and stop after 5 iterations 

- c. Write the expressions for balanced job bounds on the system throughput and response time of the system and compute the bounds for up to N=5 users. 

©2010 Raj Jain www.rajjain.com 

34-47 

