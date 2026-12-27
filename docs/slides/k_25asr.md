

# **Analysis of Simulation Results** 

©2010 Raj Jain www.rajjain.com 

25-1 



<!-- Start of picture text -->
Overview<br><!-- End of picture text -->



- Analysis of Simulation Results 

- � Model Verification Techniques 

� Model Validation Techniques 

- Transient Removal 

- Terminating Simulations 

� Stopping Criteria: Variance Estimation 

� Variance Reduction 

©2010 Raj Jain www.rajjain.com 

25-2 



## **Model Verification vs. Validation** 

- Verification ⇒ Debugging 

- Validation ⇒ Model = Real world 

- Four Possibilities: 

   1. Unverified, Invalid 

   2. Unverified, Valid 

   3. Verified, Invalid 

   4. Verified, Valid 

©2010 Raj Jain www.rajjain.com 

25-3 



## **Model Verification Techniques** 

1. Top Down Modular Design 

2. Anti-bugging 

3. Structured Walk-Through 

4. Deterministic Models 

5. Run Simplified Cases 

6. Trace 

7. On-Line Graphic Displays 

8. Continuity Test 

9. Degeneracy Tests 

10. Consistency Tests 

11. Seed Independence 

©2010 Raj Jain www.rajjain.com 

25-4 



## **Top Down Modular Design** 

- Divide and Conquer 

- Modules = Subroutines, Subprograms, Procedures 

   - Modules have well defined interfaces 

   - Can be independently developed, debugged, and maintained 

- Top-down design 

   - ⇒ Hierarchical structure 

   - ⇒ Modules and sub-modules 

©2010 Raj Jain www.rajjain.com 

25-5 



## **Top Down Modular Design (Cont)** 



<!-- Start of picture text -->
Iöput<br>Output<br>ECL architecture<br>New process<br>Statisties<br>Plot<br>Trace facility<br>©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

25-6 



## **Top Down Modular Design (Cont)** 



<!-- Start of picture text -->
S1 (a) Model D1<br>Si R1 R1 Rm Di<br>Sn Dn<br>(b) Systen<br>R1 Rm<br>SI Si Sn 56 kb D1 Si SI<br>10 Mb 10 Mb<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

25-7 



## **Verification Techniques** 

� **Anti-bugging** : Include self-checks: 

   - ∑ Probabilities = 1 Jobs left = Generated - Serviced 

- **Structured Walk-Through** : 

   - Explain the code another person or group 

   - Works even if the person is sleeping 

- **Deterministic Models** : Use constant values 

- **Run Simplified Cases** : 

   - Only one packet 

   - Only one source 

   - Only one intermediate node 

©2010 Raj Jain www.rajjain.com 

25-8 



## **Trace** 

� Trace = Time-ordered list of events and variables 

� Several levels of detail: 

   - Events trace 

   - Procedure trace 

   - Variables trace 

- User selects the detail 

   - Include on and off 

� See  Fig 25.3 in the Text Book on page 418 for a sample trace 

©2010 Raj Jain www.rajjain.com 

25-9 



## **On-Line Graphic Displays** 

- Make simulation interesting 

- Help selling the results 

- More comprehensive than trace 

©2010 Raj Jain www.rajjain.com 

25-10 



## **Continuity Test** 

- Run for different values of input parameters 

- Slight change in input ⇒ slight change in output 

� Before: 





©2010 Raj Jain www.rajjain.com 

25-11 



## **Continuity Test (Cont)** 



<!-- Start of picture text -->
� After:<br><!-- End of picture text -->





©2010 Raj Jain www.rajjain.com 

25-12 



## **More Verification Techniques** 

- **Degeneracy Tests** : Try extreme configuration and workloads 

      - One CPU, Zero disk 

- **Consistency Tests** : 

   - Similar result for inputs that have same effect 

      - Four users at 100 Mbps vs. Two at 200 Mbps 

   - Build a test library of continuity, degeneracy and consistency tests 

- **Seed Independence** : Similar results for different seeds 

©2010 Raj Jain www.rajjain.com 

25-13 



## **Model Validation Techniques** 

- Validation techniques for one problem may not apply to another problem. 

- Aspects to Validate: 

   1. Assumptions 

   2. Input parameter values and distributions 

   3. Output values and conclusions 

- Techniques: 

   1. Expert intuition 

   2. Real system measurements 

3. Theoretical results 

- ⇒ 3 × 3 = 9 validation tests 

©2010 Raj Jain www.rajjain.com 

25-14 



## **Expert Intuition** 

- Most practical and common way 

- Experts = Involved in design, architecture, implementation, analysis,  marketing, or maintenance of the system 

- Selection = fn of Life cycle stage 

- Present assumption, input, output 

- Better to validate one at a time 

- See if the experts can distinguish simulation vs. measurement 

©2010 Raj Jain www.rajjain.com 

25-15 



## **Expert Intuition (Cont)** 





©2010 Raj Jain www.rajjain.com 

25-16 



## **Real System Measurements** 

- Compare assumptions, input, output with the real world 

- Often infeasible or expensive 

- Even one or two measurements add to the validity 

©2010 Raj Jain www.rajjain.com 

25-17 



## **Theoretical Results** 

- Analysis = Simulation 

- Used to validate analysis also 

- Both may be invalid 

- Use theory in conjunction with experts' intuition � E.g., Use theory for a large configuration 

   - Can show that the model is not invalid 

©2010 Raj Jain www.rajjain.com 

25-18 



## **Transient Removal** 

� Generally steady state performance is interesting 

� Remove the initial part 

� No exact definition ⇒ Heuristics: 

1. Long Runs 

2. Proper Initialization 

3. Truncation 

4. Initial Data Deletion 

5. Moving Average of Independent Replications 

6. Batch Means 

©2010 Raj Jain www.rajjain.com 

25-19 



## **Transient Removal Techniques** 

- **Long Runs** : 

   - Wastes resources 

   - Difficult to insure that it is long enough 

- **Proper Initialization** : 

   - Start in a state close to expected steady state 

      - ⇒ Reduces the length and effect of transient state 

©2010 Raj Jain www.rajjain.com 

25-20 



## **Truncation** 

- Assumes variability is lower during steady state 

- Plot max-min of _n-l_ observation for _l_ =1, 2,  ………. 

- When _(l+1)_ th observation is neither the minimum nor maximum ⇒ transient state ended 

- At l = 9, Range = (9, 11), next observation = 10 



<!-- Start of picture text -->
� Sometimes incorrect result.<br>12 T ransient<br>i nterval<br>8<br>Value<br>4<br>0 4 8 12 16 20<br>Observation number  i<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

25-21 



## **Initial Data Deletion** 

- Delete some initial observation 

- Compute average 

- No change ⇒ Steady state 

- Use several replications to smoothen the average 

- m replications of size n each xij= jth observation in the ith replication 

©2010 Raj Jain www.rajjain.com 

25-22 



## **Initial Data Deletion (Cont)** 

**Steps** : 

1. Get a mean trajectory by averaging across replications m 1 xj = Xij j = 1, 2, . . . , n m i=1 2. Get the overall mean: n x二 xj 1∑ nj=1 

Set l=1 and proceed to the next step. 

©2010 Raj Jain www.rajjain.com 

25-23 



## **Initial Data Deletion (Cont)** 

3. Delete the first _l_ observations and get an overall mean  from the remaining _n-l_ values: 

n 1 = 1xn�l∑xj j=l+1 

4. Compute the relative change: 

x � 1x Relative change = x 

5. Repeat steps 3 and 4 by varying _l_ from 1 to _n-1_ . 

6. Plot the overall mean and the relative change 

7. _l_ at knee = length of the transient interval. 

©2010 Raj Jain www.rajjain.com 

25-24 



## **Initial Data Deletion (Cont)** 





<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

25-25 



## **Initial Data Deletion (Cont)** 





<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

25-26 

### **Moving Average of Independent Replications** 

口 Mean over a moving time interval window 1. Get a mean trajectory by averaging across replications: 

m 1 xj = xij<sup>j = 1, 2, . . . , n</sup> m i=1 

Set k = 1 and proceed to the next step. 

2. Plot a trajectory of  the moving average of successive 2k+1 values: 

k 

1 xj =2k+ 1l=-k 

©2010 Raj Jain www.rajjain.com 

25-27 



### **Moving Avg. of Independent Repl. (Cont)** 

3. Repeat step 2, with k=2, 3, and so on until the  plot is smooth. 

4. Value of j at the knee gives the length of the transient phase 



©2010 Raj Jain www.rajjain.com 

25-28 



## **Batch Means** 

- Run a long simulation and divide into equal duration part 

- Part = Batch = Sub-sample 

- Study variance of batch means as a function of the batch size 





©2010 Raj Jain www.rajjain.com 

25-29 



## **Batch Means (cont)** 

Steps: 

1. For each batch, compute a batch mean: n 1 xi =一 Xij,<sup>i = 1, 2, . . . m</sup> nj=1 m 2. Compute overall mean: 1 = x xi m i=1 3. Compute the variance of the batch means: m 1 ∑(xi � x)2 Var(x) =m �1i=1 4. Repeat steps 1 and 3, for n=3, 4, 5, and so on. 

©2010 Raj Jain www.rajjain.com 

25-30 



## **Batch Means (Cont)** 

5. Plot the variance as a function of batch size _n_ . 

6. Value of _n_ at which the variance definitely starts decreasing gives transient interval 

7. Rationale: 

-Batch size ¿ transient 

- ⇒ overall mean = initial mean ⇒ Higher variance 

- -Batch size À transient 

- ⇒ Overall mean = steady state mean ⇒ Lower variance 

©2010 Raj Jain www.rajjain.com 

25-31 



## **Batch Means (Cont)** 

� Ignore peaks followed by an upswing 



©2010 Raj Jain www.rajjain.com 

25-32 



## **Terminating Simulations** 

- Transient performance is of interest E.g., Network traffic 

- System shuts down ⇒ Do not need transient removal. 

- Final conditions: 

   - May need to exclude the final portion from results 

   - Techniques similar to transient removal 

©2010 Raj Jain www.rajjain.com 

25-33 

**Treatment of Leftover Entities** Total service time Mean service time Number of jobs that completed service Sum of waiting time Mean waiting time Number of jobs that received service 

> 0 Mean service time 

Mean waiting time 

1 Mean Queue Length ≠ Number of events n T 1 Queue_length(t)dt T 

©2010 Raj Jain www.rajjain.com 

25-34 

### **Example 25.3: Treatment of Leftover Entities** 



<!-- Start of picture text -->
2<br>Queue<br>length<br>q(t) 1<br>0<br>0 1 2 3 4<br>Time  t<br><!-- End of picture text -->

> 口 Three events: Arrival at t=0, departures at t=1 and t=4 

> 口 Q = 2, 1, 0 at these events. Avg Q ≠ (2+1+0)/3 = 1 

> 口 Avg Q = Area/4 = 5/4 

©2010 Raj Jain www.rajjain.com 

25-35 

## **Stopping Criteria: Variance Estimation** 

> 口 Run until confidence interval is narrow enough x ± z1�α/2√Var(x) 

口 For Independent observations: Var(x) Var(x) = n 

口 Independence not applicable to most simulations. 口 Large waiting time for ith job ⇒ Large waiting time for (i+1)th job 口 For correlated observations: Var(x) Actual variance > n 

©2010 Raj Jain www.rajjain.com 

25-36 



## **Variance Estimation Methods** 

1. Independent Replications 

2. Batch Means 

3. Method of Regeneration 

©2010 Raj Jain www.rajjain.com 

25-37 

## **Independent Replications** 

> 口 Assumes that means of independent replications are independent 

口 Conduct m replications of size n+n0 each 1.  Compute a mean for each replication: n�+n xi =1 xij<sup>i = 1, 2, . . . , m</sup> 1 ∑ nj=n�+1 

2.  Compute an overall mean for all replications: 

m 1 x xi m i=1 

©2010 Raj Jain www.rajjain.com 

25-38 

## **Independent Replications (Cont)** 

3.  Calculate the variance of replicate means: m 1 ∑(xi � )2 Var(x) =m � 1i=1 4. Confidence interval for the mean response is: [x 干 z1�α/2√Var(x)/m] 

- 口 Keep replications large to avoid waste 

口 Ten replications generally sufficient 

©2010 Raj Jain www.rajjain.com 

25-39 

## **Batch Means** 

口 Also called method of sub-samples 

- 口 Run a long simulation run 

> 口 Discard initial transient interval, and Divide the remaining observations run into several batches or sub-samples. 

1.  Compute means for each batch: n xi = xij<sup>i = 1, 2, . . . , m</sup> 1∑ nj=1 

2.  Compute an overall mean: 

m 1 x xi m i=1 

©2010 Raj Jain www.rajjain.com 

25-40 

**Batch Means (Cont)** 3.  Calculate the variance of batch means: m 1 ∑(xi � x)2 Var(x) =m � 1i=1 4. Confidence interval for the mean response is: [x 干 z1�α/2√Var(x)/m] Less waste than independent replications Keep batches long to avoid correlation Check: Compute the auto-covariance of successive batch m-1 means: Cov(xi, xi+1) = 1 ∑(xi � x)(xi+1 � x) i=1 Double n until autocovariance is small. 

©2010 Raj Jain www.rajjain.com 

25-41 

### **Case Study 25.1: Interconnection Networks** 

> 口 Indirect binary n-cube networks: Used for processor-memory interconnection 

口 Two stage network with full fan out. 

> 口 At 64, autocovariance Batch Size Autocovariance Variance < 1% of sample variance 1 -0.18792 1.79989 2 0.02643 0.81173 4 0.11024 0.42003 8 0.08979 0.26437 16 0.04001 0.17650 32 0.01108 0.10833 64 0.00010 0.06066 128 -0.00378 0.02992 256 0.00027 0.01133 512 0.00069 0.00503 1024 0.00078 0.00202 

©2010 Raj Jain www.rajjain.com 

25-42 



## **Method of Regeneration** 

Regeneration Points 

#### Queue Length 



- Behavior after idle period does not depend upon the past history 

   - ⇒ System takes a new birth 

   - ⇒ **R** egeneration point 

� Note: The regeneration point are the beginning of the idle interval. (not at the ends as shown in the book). 

©2010 Raj Jain www.rajjain.com 

25-43 

## **Method of Regeneration (Cont)** 

- 口 **Regeneration cycle** : Between two successive regeneration points 

- 口 Use means of regeneration cycles 

- 口 Problems: 

   - A Not all systems are regenerative 

A Different lengths ⇒ Computation complex 

- 口 Overall mean ≠ Average of cycle means 

> 口 Cycle means are given by: Ni xi = �i Xij 1∑ Nij=1 

©2010 Raj Jain www.rajjain.com 

25-44 

## **Method of Regeneration (Cont)** 

m 1 Overall mean: ≠x ∑xi m i=1 ni 1. Compute cycle sums: yi =∑xij j=1 

> 2. Compute overall mean: x = i=1 yim 

> m Ni 

3.  Calculate the difference between expected and observed  cycle sums: wi = yi � nix i = 1, 2, . . . , m 

©2010 Raj Jain www.rajjain.com 

25-45 



## **Method of Regeneration (Cont)** 

4.  Calculate the variance of the differences: 

m 1 2 W m �1i=1 

5. Compute mean cycle length: 

m 1 n = Ni m i=1 

6. Confidence interval for the mean response is given by: x干z1-α/2n√mSw 

7. No need to remove transient observations 

©2010 Raj Jain www.rajjain.com 

25-46 



## **Method of Regeneration: Problems** 

1. The cycle lengths are unpredictable. Can't plan the simulation time beforehand. 

2. Finding the regeneration point may require a lot of checking after every event. 

3. Many of the variance reduction techniques can not be used due to variable length of the cycles. 

4. The mean and variance estimators are biased 

©2010 Raj Jain www.rajjain.com 

25-47 



## **Variance Reduction** 

- Reduce variance by controlling random number streams 

- Introduce correlation in successive observations 

- **Problem** : Careless use may backfire and lead to increased variance. 

- For statistically sophisticated analysts only 

- Not recommended for beginners 

©2010 Raj Jain www.rajjain.com 

25-48 



## **Summary** 



1. Verification = Debugging 

   - ⇒ Software development techniques 

2. Validation ⇒ Simulation = Real ⇒ Experts involvement 

3. Transient Removal: Initial data deletion, batch means 

4. Terminating Simulations = Transients are of interest 

5. Stopping Criteria: Independent replications, batch means, method of regeneration 

6. Variance reduction is not for novice 

©2010 Raj Jain www.rajjain.com 

25-49 



## **Exercise 25.1** 

Imagine that you have been called as an expert to review a simulation study. Which of the following simulation results would you consider  non-intuitive and would want it carefully validated: 

1. The throughput of a system increases as its load increases. 

2. The throughput of a system decreases as its load increases. 

3. The response time increases as the load increases. 

4. The response time of a system decreases as its load increases. 

5. The loss rate of a system decreases as the load increases. 

©2010 Raj Jain www.rajjain.com 

25-50 



## **Exercise 25.2** 

Find the duration of the transient interval for the following sample: 11, 4, 2, 6, 5, 7, 10, 9, 10, 9, 10, 9, 10, …,  Does the method of truncation give the correct result in this case? 

©2010 Raj Jain www.rajjain.com 

25-51 



## **Homework** 

- The observed queue lengths at time t=0, 1, 2, …, 32 in a simulation are: 0, 1, 2, 4, 5, 6, 7, 7, 5, 3, 3, 2, 1, 0, 0, 0, 1, 1, 3, 5, 4, 5, 4, 4, 2, 0, 0, 0, 1, 2, 3, 2, 0. A plot of this data is shown below. Apply method of regeneration to compute the confidence interval for the mean queue length. 



<!-- Start of picture text -->
8<br>6<br>4<br>2<br>0<br>0 5 10 15 20 25 30 35<br>t<br>©2010 Raj Jain www.rajjain.com<br>Q<br><!-- End of picture text -->

25-52 

