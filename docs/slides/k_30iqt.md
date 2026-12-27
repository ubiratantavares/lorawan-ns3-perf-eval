# **Introduction to Queueing Theory** 



©2010 Raj Jain www.rajjain.com 

30-1 



<!-- Start of picture text -->
Overview<br><!-- End of picture text -->



� Queueing Notation � Rules for All Queues � Little's Law � Types of Stochastic Processes 

©2010 Raj Jain www.rajjain.com 

30-2 



## **Queueing Models: What You will learn?** 

- What are various types of queues. 

- What is meant by an _M/M/m/B/K_ queue? 

- How to obtain response time, queue lengths, and server utilizations? 

- How to represent a system using a network of several queues? 

- How to analyze simple queueing networks? 

- How to obtain bounds on the system performance using queueing models? 

- How to obtain variance and other statistics on system performance? 

- How to subdivide a large queueing network model and solve it? 

©2010 Raj Jain www.rajjain.com 

30-3 



## **Basic Components of a Queue** 



<!-- Start of picture text -->
2. Service time<br>1. Arrival 6. Service<br>distribution<br>process discipline<br>Y O> I0 >1O<br>o 十 <<br>0十<0+<0十<<br>4. Waiting<br>positions 3. Number of<br>servers<br><!-- End of picture text -->



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

30-4 



## **Kendall Notation** **_A/S/m/B/K/SD_** 

� _A_ : Arrival process � _S_ : Service time distribution 

� _m_ : Number of servers � _B_ : Number of buffers (system capacity) � _K_ : Population size, and � _SD_ : Service discipline 

©2010 Raj Jain www.rajjain.com 

30-5 



## **Arrival Process** 

- Arrival times: 



- Interarrival times: 



- τ j form a sequence of Independent and Identically Distributed (IID) random variables 

- Exponential + IID ⇒ Poisson 

- Notation: 

   - M = Memoryless = Poisson 

   - E = Erlang 

   - H = Hyper-exponential 

   - G = General ⇒ Results valid for all distributions 

©2010 Raj Jain www.rajjain.com 

30-6 



## **Service Time Distribution** 

- Time each student spends at the terminal. 

- Service times are IID. 

- Distribution: M, E, H, or G 

- Device = Service center = Queue 

- Buffer = Waiting positions 

©2010 Raj Jain www.rajjain.com 

30-7 



## **Service Disciplines** 

- First-Come-First-Served (FCFS) 

- Last-Come-First-Served (LCFS) 

- Last-Come-First-Served with Preempt and Resume (LCFS-PR) 

- Round-Robin (RR) with a fixed quantum. 

- Small Quantum ⇒ Processor Sharing (PS) 

- Infinite Server: (IS) = fixed delay 

- Shortest Processing Time first (SPT) 

- Shortest Remaining Processing Time first (SRPT) 

- Shortest Expected Processing Time first (SEPT) 

- Shortest Expected Remaining Processing Time first (SERPT). 

- Biggest-In-First-Served (BIFS) 

- Loudest-Voice-First-Served (LVFS) 

©2010 Raj Jain www.rajjain.com 

30-8 



## **Common Distributions** 

� _M_ :  Exponential 

- _Ek_ : Erlang with parameter _k_ 

- _Hk_ :  Hyper-exponential with parameter _k_ 

� _D_ :  Deterministic ⇒ constant 

- _G_ :  General ⇒ All 

- Memoryless: � Expected time to the next arrival is always _1/_ λ regardless of the time since the last arrival 

   - Remembering the past history does not help. 

©2010 Raj Jain www.rajjain.com 

30-9 



## **Example** **_M/M/3/20/1500/FCFS_** 

- Time between successive arrivals is exponentially  distributed. 

- Service times are exponentially distributed. 

- Three servers 

- _20_ Buffers = _3_ service + _17_ waiting 

- After _20_ , all arriving jobs are lost 

- Total of _1500_ jobs that can be serviced. 

- Service discipline is first-come-first-served. 

- Defaults: 

   - Infinite buffer capacity 

   - Infinite population size 

   - FCFS service discipline. 

- _G/G/1_ = _G/G/1/_ ∞ _/_ ∞ _/FCFS_ 

©2010 Raj Jain www.rajjain.com 

30-10 



## **Group Arrivals/Service** 

- Bulk arrivals/service 

- _M_<sup>_[x]_</sup> _: x_ represents the group size 

- _G_<sup>_[x]_</sup> _:_ a bulk arrival or service process with general inter-group times. 

- Examples: 

   - _M_<sup>_[x]_</sup> _/M/1 :_ Single server queue with bulk Poisson arrivals and exponential service times 

   - _M/G_<sup>_[x]_</sup> _/m:_ Poisson  arrival process,  bulk service with  general service time distribution, and _m_ servers. 

©2010 Raj Jain www.rajjain.com 

30-11 





<!-- Start of picture text -->
Key Variables<br>1<br>2<br>λ<br>μ<br>m<br>n q ns<br>n<br>Previous Begin End<br>Arrival Arrival Service Service<br>Time<br>τ w s<br>r<br><!-- End of picture text -->



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->



<!-- Start of picture text -->
30-12<br><!-- End of picture text -->



## **Key Variables (cont)** 

- τ = Inter-arrival time = time between two successive arrivals. 

� λ = Mean arrival rate = _1/E[_ τ _]_ May be a function of the state of the system, e.g., number of jobs already in the system. 

- _s_ = Service time per job. 

- μ = Mean service rate per server = _1/E[s]_ 

- Total service rate for _m_ servers is _m_ μ 

- _n_ = Number of jobs in the system. This is also called **queue length** . 

- Note: Queue length includes jobs currently  receiving service as well as those waiting in the queue. 

©2010 Raj Jain www.rajjain.com 

30-13 



## **Key Variables (cont)** 

� _nq_ = Number of jobs waiting 

� _ns_ =  Number of jobs receiving service 

- _r_ =  Response time or the time in the system = time waiting + time receiving service 

- _w_ =  Waiting time 

   - = Time between arrival and beginning of service 

©2010 Raj Jain www.rajjain.com 

30-14 



## **Rules for All Queues** 

Rules: The following apply to _G/G/m_ queues 1. Stability Condition: λ < _m_ μ 

Finite-population and the finite-buffer systems are always stable. 

2. Number in System versus Number in Queue: _n = nq+ ns_ Notice that _n, nq_ , and _ns_ are random variables. _E[n]=E[nq]+E[ns]_ 

If the service rate is independent of the number in the queue, _Cov(nq,ns) = 0_ [su]ra� + [bu]rq� = [].rn� 

©2010 Raj Jain www.rajjain.com 

30-15 



## **Rules for All Queues (cont)** 

3. Number versus Time: If jobs are not lost due to insufficient buffers, Mean number of jobs in the system = Arrival rate × Mean response time 

4. Similarly, Mean number of jobs in the queue = Arrival  rate × Mean waiting time This is known as **Little's law** . 

5. Time in System versus Time in Queue _r = w + s r, w,_ and _s_ are random variables. _E[r] = E[w] + E[s]_ 

©2010 Raj Jain www.rajjain.com 

30-16 



## **Rules for All Queues(cont)** 

6. If the service rate is independent of the number of jobs in the queue, 

_Cov(w,s)=0_ Var[r] = Var[w] + Var[s] 

©2010 Raj Jain www.rajjain.com 

30-17 



## **Little's Law** 

- Mean number in the system 

   - = Arrival rate × Mean response time 

- This relationship applies to all systems or parts of systems in which the number of jobs entering the system is equal to those completing service. 

- Named after Little (1961) 

- Based on a black-box view of the system: Black 

- <u>Arrivals</u> Departureparturrturturres 

Black Departureparturrturturres Box 

- In systems in which some jobs are lost due to finite buffers, the law can be applied to the part of the system consisting of the waiting and serving positions 

©2010 Raj Jain www.rajjain.com 

30-18 





<!-- Start of picture text -->
Proof of Little's Law<br>4 4<br>Arrival<br>Job Number<br>3 3<br>number in<br>2 2<br>System<br>Departure<br>1 1<br>1 2 3 4 5 6 7 8 1 2 3 4 5 6 7 8<br>Time Time<br>� If  T  is large, arrivals = departures =  N<br>4<br>� Arrival rate = Total arrivals/Total time=  N/T Time<br>3<br>� Hatched areas = total time spent inside the  in<br>2<br>system by all jobs =  J<br>System<br>� Mean time in the system=  J/N 1<br>� Mean Number in the system<br>1 2 3<br>=  J/T =<br>Job number<br>= Arrival rate ×  Mean time in the system<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

30-19 



## **Application of Little's Law** 

### Arrivals 





<!-- Start of picture text -->
Departures<br><!-- End of picture text -->

- Applying to just the waiting facility of a  service center 

- � Mean number in the queue = Arrival rate × Mean waiting time � Similarly, for those currently receiving the service, we have: 

- Mean number in service = Arrival rate × Mean service time 

©2010 Raj Jain www.rajjain.com 

30-20 



## **Example 30.3** 

- A monitor on a disk server showed that the average time to satisfy an I/O request was 100 milliseconds. The I/O rate  was about 100 requests per second. What was the mean number  of requests at the disk server? 

- Using Little's law: 

- Mean number in the disk server 

   - = Arrival rate × Response time 

   - = 100 (requests/second) × (0.1 seconds) 

   - = 10 requests 

©2010 Raj Jain www.rajjain.com 

30-21 



## **Stochastic Processes** 

- **Process** : Function of time 

- **Stochastic Process** : Random variables, which are functions of time 

- **_Example 1:_** 

   - _n(t)_ = number of jobs at the CPU of a computer system 

   - Take several identical systems and observe n(t) 

   - The number _n(t)_ is a random variable. 

   - Can find the probability distribution functions for _n(t)_ at each possible value of t. 

- **_Example 2:_** 

   - _w(t)_ = waiting time in a queue 

©2010 Raj Jain www.rajjain.com 

30-22 



## **Types of Stochastic Processes** 

- Discrete or Continuous State Processes 

- Markov Processes 

- Birth-death Processes 

- Poisson Processes 

©2010 Raj Jain www.rajjain.com 

30-23 



## **Discrete/Continuous State Processes** 

- Discrete = Finite or Countable 

- Number of jobs in a system _n(t) = 0, 1, 2, ...._ 

- _n(t)_ is a discrete state process 

- The waiting time _w(t)_ is a continuous state process. 

- **Stochastic Chain** : discrete state stochastic process 

©2010 Raj Jain www.rajjain.com 

30-24 



## **Markov Processes** 

- Future states  are independent of the past and depend only on the present. 

- Named after A. A. Markov who defined and analyzed them in 1907. 

- **Markov Chain** : discrete state Markov process 

- Markov ⇒ It is not necessary to know how long the process has been in the current state ⇒ State time has a memoryless (exponential) distribution 

- _M/M/m_ queues can be modeled using Markov processes. 

- The time spent by a job in such a queue is a Markov process <u>.</u> 

- and the number of jobs in the queue is a Markov chain 

©2010 Raj Jain www.rajjain.com 

30-25 



## **Birth-Death Processes** 



<!-- Start of picture text -->
λ0 λ1 λ2 λ j −1 λ j λ j +1<br>0 1 2 … j-1 j j+1<br>μ1 μ2 μ3 μ j μ j +1 μ j +2<br><!-- End of picture text -->

- The discrete space Markov processes in which the transitions are restricted to neighboring states 

- Process in state _n_ can change only to state _n+1_ or _n-1_ . 

- � Example: the number of jobs in a queue with a single server and individual arrivals (not bulk arrivals) 

©2010 Raj Jain www.rajjain.com 

30-26 

## **Poisson Processes** 

> 口 Interarrival time _s_ = IID and exponential ⇒ number of arrivals _n_ over a given interval _(t, t+x)_ has a Poisson distribution 

- ⇒ arrival = Poisson process or  Poisson stream 



<!-- Start of picture text -->
口 Properties: k λ1<br>λi λ= Σλ<br>1.Merging:<br>λ=∑ λi<br>i=1 λk<br><!-- End of picture text -->



<!-- Start of picture text -->
V<br>2.Splitting: If the probability of a job going to  ith<br>substream is  pi , each substream is also Poisson with a<br>mean rate of  pi  λ →PI<br>pl<br>pi<br>pid I = γd3<br>pk p4à<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

30-27 

3.If the arrivals to a single server with exponential service time are Poisson with mean rate λ ,  the departures are also Poisson with the same rate λ provided λ _<_ μ . 





<!-- Start of picture text -->
λ<br>μ<br>λ < μ<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

30-28 

## **Poisson Process(cont)** 

Y 4. If the arrivals to a service facility with m service centers are Poisson with a mean rate λ ,  the departures also constitute a Poisson stream with the same rate λ , provided λ _<_ ∑ _i_ μ _i_ .   Here, the servers are assumed to have exponentially distributed service times. 



<!-- Start of picture text -->
μl<br>λ μi Y λ<br>μm<br>m3>γ<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

30-29 



## **Relationship Among Stochastic Processes** 





<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

30-30 



## **Summary** 

- Kendall Notation: A/S/m/B/k/SD, M/M/1 

- Number in system, queue, waiting, service Service rate, arrival rate, response time, waiting time, service time 

- Little’s Law: Mean number in system = Arrival rate X Mean time spent in the system 

- Processes: Markov ⇒ Memoryless, Birth-death ⇒ Adjacent states Poisson ⇒ IID and exponential inter-arrival 

©2010 Raj Jain www.rajjain.com 

30-31 



## **Homework** 

� Submit answer to Exercise 30.4 

30.4 During a one-hour observation interval, the name server of a distributed system received _10,800_ requests. The mean response time of these requests was observed to be one-third of a second.  What is the mean number of queries in the server? What assumptions have you made about the system? Would the mean number of queries be different if the service time was not exponentially distributed? 

©2010 Raj Jain www.rajjain.com 

30-32 

