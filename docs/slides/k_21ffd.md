

# **Two Factors Full Factorial Design without Replications** 

©2010 Raj Jain www.rajjain.com 

21-1 



<!-- Start of picture text -->
Overview<br><!-- End of picture text -->



- Computation of Effects 

- Estimating Experimental Errors 

- Allocation of Variation 

- ANOVA Table 

- Visual Tests 

- Confidence Intervals For Effects 

- Multiplicative Models 

- Missing Observations 

©2010 Raj Jain www.rajjain.com 

21-2 



### **Two Factors Full Factorial Design** 

- Used when there are two parameters that are carefully controlled 

- Examples: 

   - To compare several processors using several workloads. 

   - To determining two configuration parameters, such as cache and  memory sizes 

- Assumes that the factors are categorical. For quantitative factors, use a regression model. 

- A full factorial design with two factors _A_ and _B_ having _a_ and _b_ levels requires _ab_ experiments. 

- First consider the case where each experiment is conducted only once. 

©2010 Raj Jain www.rajjain.com 

21-3 



### **Model** 

Yij = � + αj + βi + eij Observation with A at level j Yij and B at level i μ mean response effect of factor A at level j αj βi effect of factor B at level i eij error term 

©2010 Raj Jain www.rajjain.com 

21-4 

**Computation of Effects** 口 Averaging the jth column produces: ¯.j = � + αj + eij 1-b∑βi +i 1-b∑ 口 Since the last two terms are zero, we have: 口 Similarly, averaging along rows produces: ¯.j = � + αj 口 Averaging all observations produces ¯i. = � + βi 口 Model parameters estimates are: y.. = � μ<sup>二</sup> y.. 口 Easily computed using a tabular arrangement. αj y.j � y.. βi ¯i. � y.. 

©2010 Raj Jain www.rajjain.com 

21-5 

### **Example 21.1: Cache Comparison** 

口 Workloads Two Caches One Cache No Cache ASM 54.0 55.0 106.0 TECO 60.0 60.0 123.0 SIEVE 43.0 43.0 120.0 DHRYSTONE 49.0 52.0 111.0 SORT 49.0 50.0 108.0 

©2010 Raj Jain www.rajjain.com 

21-6 

### **Example 21.1: Computation of Effects** 

|Workloads|Two Caches|One Cache|No Cache|Row<br>Sum|Row<br> Mean|Row<br> Effect|
|---|---|---|---|---|---|---|
|ASM|54.0|55.0|106.0|215.0|71.7<br>|-0.5|
|TECO|60.0|60.0|123.0|243.0|81.0|8.8|
|SIEVE|43.0|43.0|120.0|206.0|68.7|-3.5|
|DHRYSTONE|49.0|52.0|111.0|212.0|70.7|-1.5|
|SORT|49.0|50.0|108.0|207.0|69.0|-3.2|
|Column Sum|255.0|260.0|568.0|1083.0|||
|Column Mean|51.0|52.0|113.6||72.2||
|Column effect|-21.2|-20.2|41.4||||



- 口 An average workload on an average processor requires 72.2 ms of processor time. 

- 口 The time with two caches is 21.2 ms lower than that on an average processor 

- 口 The time with one cache is 20.2 ms lower than that on an average processor. 口 The time without a cache is 41.4 ms higher than the average 

©2010 Raj Jain www.rajjain.com 

21-7 



### **Example 21.1 (Cont)** 

- Two-cache - One-cache = 1 ms. 

- One-cache - No-cache = 41.4-20.2 or 21.2 ms. 

- The workloads also affect the processor time required. 

- The ASM workload takes  0.5 ms less than the average. 

- TECO takes 8.8 ms higher than the average. 

©2010 Raj Jain www.rajjain.com 

21-8 

**Estimating Experimental Errors** Estimated response: Îij = � + αj + βi 口 Experimental error: eij = Yij � yij = yij � � � αj � βi Sum of squared errors (SSE): b a SSE =∑∑ej i=1 j=1 

0 Example: The estimated processor time is: Î11 = � + α1 + β1 = 72.2 � 21.2 � 0.5 = 50.5 口 Error = Measured-Estimated = 54-50.5 = 3.5 

©2010 Raj Jain www.rajjain.com 

21-9 



### **Example 21.2: Error Computation** 

Workloads Two Caches One Cache No Cache ASM 3.5 3.5 -7.1 TECO 0.2 -0.8 0.6 SIEVE -4.5 -5.5 9.9 DHRYSTONE -0.5 1.5 -1.1 SORT 1.2 1.2 -2.4 

The sum of squared errors is: SSE = (3.5)2 + (0.2)2 + . . . + (�2.4)2 = 2368.00 

©2010 Raj Jain www.rajjain.com 

21-10 

**Example 21.2: Allocation of Variation** f + ?d + fp + n = f?h 口 Squaring the model equation: ∑ij yhj ab�² + b∑ja2+ aΣi β2 +∑ij e2j SSY SS0 十 SSA 十 SSB 十 SSE SST SSY SS0 SSA 十 SSB 十 SSE 13402.41 91595 78192.59 12857.20 十 308.40 十 236.80 100% 95.9% 十 2.3% 十 1.8% 

口 High percent variation explained ⇒ Cache choice important in processor design. 

©2010 Raj Jain www.rajjain.com 

21-11 

### **Analysis of Variance** 

> 口 Degrees of freedoms: 

> SSY SS0 +SSA 十 SSB 十 SSE ab 1 (1 � 9)(1 � ) + (1 � 9) + (1 � p) + 

> 口 Mean squares: SSA MSA a � 1 SSB MSB b - 1 SSE MSE (a � 1)(b � 1) MSA 

> 口 Computed ratio > F MSE∼ F[a�1,(a�1)(b�1)] [1- α ;a-1,(a-1)(b-1)] ⇒ A is significant at level α . 

©2010 Raj Jain www.rajjain.com 

21-12 

### **ANOVA Table** 

|Compo-<br>nent|Sum of<br>Squares<br>|%Variation|DF<br>|Mean<br>Square<br>|F-<br>Comp.|F-<br>Table|
|---|---|---|---|---|---|---|
|y<br>y...<br>y � y...<br>A<br>B<br>e|SSY = ∑yij<br>2<br>SS0 = ab�<br>SST=SSY-SS0<br>SSA = bΣα2<br>SSE = SST-<br>(SSA + SSB)|100<br>100 <sup>SSA</sup><br>SST<br>100 SST<br>SSB<br>100 LSS<br>SSE|ab<br>1<br>ab � 1<br>a � 1 <br>b - 1<br>(a � 1)<br>(b � 1)|MSA =<sup>SSA</sup><br>MSB二<sup>SSB</sup><br>b-1<br>MSE<sup>二</sup>(a�1)(b�1)<br>SSE|MSA<br>MSE<br>MSB<br>MSE|F<br>[1�α,a�1,<br>(a�1)(b�1)]<br>F[1�α,b�1,<br>(a�1)(b�1)]|



©2010 Raj Jain www.rajjain.com 

21-13 

### **Example 21.3: Cache Comparison** 

CompoSum of %Variation DF Mean F- F- nent Squares Square Comp. Table 91595.00 y 78192.59 y.. 13402.41 100.0% 14 y-y.. Caches 12857.20 95.9% 2 6428.60 217.2 3.1 Workloads 308.40 2.3% 4 77.10 2.6 2.8 Errors 236.80 1.8% 8 29.60 se=√MSE= √29.60= 5.44 

0 Cache choice significant. 口 Workloads insignificant 

©2010 Raj Jain www.rajjain.com 

21-14 



### **Example 21.4: Visual Tests** 





<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

21-15 

### **Confidence Intervals For Effects** 



<!-- Start of picture text -->
Parameter Estimate Variance<br>/ab<br>μ y..<br>αj ¯.j-¯.. (a � 1)/ab<br>�+αj y.j /b<br>βi ¯i.-¯.. (b � 1)/ab<br>�+αj+βi ¯.j+¯i.-¯.. (a + b � 1)/(ab)<br>∑a=1 hj αj, Σj=1 hj = 0 Σq=1 hj y.j ∑a=1 h2/b<br>S2e<br>Σi=1 hi βi, Σi=1 hi = 0Σi=1 hi yi.<br>s2e {(1 �q)(1�)}/{z ν=}3=}<br>Degrees of freedom for errors = (a-1)(b-1)<br>For confidence intervals use  t  values at ( a -1)( b -1) degrees of<br>freedom<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

21-16 

### **Example 21.5: Cache Comparison** 

> 口 Standard deviation of errors: se = √MSE = √29.60 = 5.4 

0 Standard deviation of the grand mean: s� = se/√ab = 5.4/√15 = 1.4 

> 口 Standard deviation of α j's: 2 15 sαj = se√(a�1)/ab = 5.4√<sup>= 2.8</sup> 

0 Standard deviation of β i's: 4 15 sβi = se√(b� 1)/ab = 5.4√ |<sup>= 2.0</sup> 

©2010 Raj Jain www.rajjain.com 

21-17 

### **Example 21.5 (Cont)** 

Degrees of freedom for the errors are (a-1)(b-1)=8. For 90% confidence interval, t[0.95;8]= 1.86. Confidence interval for the grand mean: 

## 779.) =9±7=×±7) 

ParaMean Std. Confidence meter Effect Dev. Interval 72.2 1.4 69.6, 74.8) μ Caches Two Caches -21.2 2.8 -24.9, -17.5) One Cache -20.2 2.8 -23.9, -16.5) No Cache 41.4 2.8 ( 37.7, 45.1) All three cache alternatives are significantly different from the average. 

©2010 Raj Jain www.rajjain.com 

21-18 

**Example 21.5 (Cont)** ParaMean Std. Confidence meter Effect Dev. Interval ASM -0.5 2.0 (-5.8, 4.7)† TECO 8.8 2.0 ( 3.6, 14.0) SIEVE -3.5 2.0 -8.8, 1.7)† DHRYSTONE -1.5 2.0 -6.8, 3.7)† SORT -3.2 2.0 (-8.4, 2.0)† † ⇒ Not significant All workloads, except TECO,  are similar to the average and hence to each other. 



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

21-19 

### **Example 21.5: CI for Differences** 

Two Caches One Cache No Cache Two Caches (-7.4, 5.4)† -69.0, -56.2) One Cache (-68.0, -55.2) † ⇒ Not significant 

> 口 Two-cache and one-cache  alternatives are both significantly better than a no cache alternative. 

There is no significant difference between two-cache and onecache alternatives. 

©2010 Raj Jain www.rajjain.com 

21-20 

#### **Case Study 21.1: Cache Design Alternatives** 

> 口 **Multiprocess environment** : Five jobs in parallel. ALL = ASM, TECO, SIEVE, DHRYSTONE, and SORT in parallel. 

##### 口 **Processor Time:** 

Workload Two Caches One Cache No Cache ASM5 231 262 489 TECO5 300 314 620 SIEVE5 213 214 604 DHRYSTONE5 245 263 564 ALL 229 242 551 

©2010 Raj Jain www.rajjain.com 

21-21 



### **Case Study 21.1 on Cache Design (Cont)** 

**Confidence Intervals for Differences:** One Cache No Cache Two Caches (-51.6, 20.8)† -358.2, -285.8) One Cache -342.8, -270.4) † ⇒ Not significant Conclusion: The two caches do not produce statistically  better performance. 

©2010 Raj Jain www.rajjain.com 

21-22 

**Multiplicative Models** 口 Additive model: yi = � + αj + βi + eij 口 If factors multiply ⇒ Use multiplicative model 口 Example: processors and workloads Log of response follows an additive model 口 If the spread in the residuals increases with the mean response ⇒ Use transformation 

©2010 Raj Jain www.rajjain.com 

21-23 



### **Case Study 21.2: RISC architectures** 

- Parallelism in time vs parallelism in space 

- Pipelining vs several units in parallel 

- Spectrum = HP9000/840 at 125 and 62.5 ns cycle 

- Scheme86 = Designed at MIT 

©2010 Raj Jain www.rajjain.com 

21-24 

### **Cache Study 21.2: Simulation Results** 

###### Execution Times 

||Processors<br>||
|---|---|---|
|Workloads<br>Scheme86|Spectrum125|Spectrum62.5|
|Garbage Collection<br>39.97|99.06|56.24|
|<br>Pattern Match<br>0.958|1.672|1.252|
|Bignum Addition<br>0.01910|0.03175|0.01844|
|<br>Bignum Multiplication<br>0.256|0.423|0.236|
|<br>Fast Fourier Transform (1024)<br>10.21|20.28|10.14|
|Additive model:⇒No significant differenc|e||
|Easy to see that: Scheme86 = 2 or 3×Spec|trum125||
|Spectrum62.5 = 2×Spectrum125|||
|Execution Time = Processor Speed×Work<br>⇒Multiplicative model.|load Size||
|Observations skewed.  ymax/ymin> 1000<br>⇒Adding not appropriate<br>口|||



©2010 Raj Jain www.rajjain.com 

21-25 

### **Case Study 21.2: Multiplicative Model** 

> 口 Log Transformation: 

|Workloads|Scheme86|Processors<br> Spectrum125|Spectrum62.5|Row<br>Sum|Row<br>Mean|Row<br>Effect|
|---|---|---|---|---|---|---|
|Garbage Collect|1.6017|1.9959|1.7500|5.3477|1.7826|1.6212|
|<br>Pattern Match|-0.0186|0.2232|0.0976|0.3022|0.1007|-0.0607|
|Bignum Add|-1.7212|-1.4949|-1.7447|-4.9608|-1.6536|-1.8150|
|<br>Bignum Mult|-0.5918|-0.3737|-0.6271|-1.5925|-0.5308|-0.6922|
|<br>FFT (1024)|1.0090|1.3092|1.0060|3.3243|1.1081|0.9467|
|<br>Column Sum|0.2791|1.6598|0.4819|2.4208|||
|Column Mean|0.0558|0.3320|0.0964||0.1614||
|Column effect|-0.1056|0.1706|-0.0650||||



> 口 Effect of the processors is significant. 口 The model  explains 99.9% of variation as compared to 88% in the additive model. 

©2010 Raj Jain www.rajjain.com 

21-26 

### **Case Study 21.2: Confidence Intervals** 

Spectrum125 Spectrum62.5 Scheme86 (-0.3387, -0.2136) (-0.1031, 0.0220)† Spectrum125 ( 0.1730, 0.2982) † ⇒ Not significant 

- Scheme86 and Spectrum62.5 are of comparable speed. 

- 口 Spectrum125 is significantly slower than the other two processors. 

- 口 Scheme86's time is 0.4584 to 0.6115 times that of Spectrum125 and 0.7886 to 1.0520 times that of Spectrum62.5. 

- 口 The time on Spectrum125 is 1.4894 to 1.9868 times that on Spectrum62.5. 

©2010 Raj Jain www.rajjain.com 

21-27 



### **Cache Study 21.2: Visual Tests** 





<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

21-28 

**Case Study 21.2: ANOVA** CompoSum of %Variation DF Mean F- F- nent Squares Square Comp. Table 22.54 y 0.39 y.. 22.15 100.00% 14 y-y.. Processors 0.22 1.00% 2 0.11 39.29 3.11 Workloads 21.90 98.89% 4 5.48 1935.48 2.81 Errors 0.02 0.10% 8 0.00 se=√MSE= √0.00= 0.05 

口 Processors account for only 1% of the variation 口 Differences in the workloads account for 99%. ⇒ Workloads widely different ⇒ Use more workloads or cover a smaller range. 

©2010 Raj Jain www.rajjain.com 

21-29 



### **Case Study 21.3: Processors** 

Measured Elasped Times WorkProcessors load A B C D ASM 54 101 111 83 TECO 60 92 110 90 SIEVE 42 121 127 86 DHRYSTONE 49 97 122 81 SORT 52 100 107 82 

©2010 Raj Jain www.rajjain.com 

21-30 

**Case Study 21.3: Additive Model** CompoSum of %Variation DF Mean F- F- nent Squares Square Comp. Table 168653.00 y 156114.45 y.. 12538.55 100.0% 19 y-y.. Processors 11522.15 91.9% 3 3840.72 54.9 2.6 Workloads 176.30 1.4% 4 44.07 0.6 2.5 Errors 840.10 6.7% 12 70.01 

> 口 Workloads explain 1.4% of the variation. 

> 口 Only 6.7% of the variation is unexplained. 

©2010 Raj Jain www.rajjain.com 

21-31 

### **Case Study 21.3: Multiplicative Model** 

CompoSum of %Variation DF Mean F- F- nent Squares Square Comp. Table 74.56 y 74.17 y.. 0.39 100.00% 19 y-y.. Processors 0.36 93.15% 3 0.121 57.55 2.61 Workloads 0.00 0.37% 4 0.000 0.17 2.48 Errors 0.03 6.47% 12 0.002 se=√MSE= √0.002= 0.05 

口 Both models pass the visual tests equally well. 

> 口 It is more appropriate to say that processor B takes twice as much time as processor A, than to say that processor B takes 50.7 ms more than processor A. 

©2010 Raj Jain www.rajjain.com 

21-32 

### **Case Study 21.3: Intel iAPX 432** 

||Sys<br>|tem|||W|orkload||
|---|---|---|---|---|---|---|---|
|No.|Processor|Language|Word<br>Size|484|Sieve|Puzzle|Acker|
|1|VAX-11/780|C<br>|32|1.4|250.0<br>|9400.0|4600.0|
|2||Pascal (UNIX)|32|1.6|220.0|11900.0|7800.0|
|3||<br>Pascal (VMS)|32|1.4|259.0|11530.0|9850.0|
|4|68000 (8 MHz)|<br>C|32<br>|4.7<br>|740.0<br>|37100.0|7800.0|
|5||Pascal<br>|16|5.3<br>|810.0|32470.0|11480.0|
|6||Pascal|32|5.8|960.0|32520.0|12320.0|
|7|68000 (16 MHz)|Pascal|16|1.3|196.0|9180.0|2750.0|
|8||Pascal|32|1.5|246.0<br>|9200.0|3080.0|
|9|8086(5 MHz)|Pascal|16|7.3|764.0|44000.0|11100.0|
|10|<br> 432|Ada<br>|16|35.0|3200.0|350000.0|260000.0|
|11||Ada<br>|16|14.2|3200.0|165000.0|260000.0|
|12||Ada|32|16.1|3200.0|180000.0|260000.0|



©2010 Raj Jain www.rajjain.com 

21-33 

### **Case Study 21.3: ANOVA with Log** 

CompoSum of %Variation DF Mean F- F- nent Squares Square Comp. Table 576.64 y 449.01 y.. 127.63 100.0% 47 y-y.. Workload 113.01 88.5% 3 37.7 1158.5 2.3 System 13.55 10.6% 11 1.2 37.9 1.8 Errors 1.07 0.8% 33 0.03 se=√MSE= √0.03= 0.18 

口 Only 0.8% of variation is unexplained. Workloads explain a much larger percentage of variation than the systems 

⇒ the workload selection is poor. 

©2010 Raj Jain www.rajjain.com 

21-34 



### **Case Study 21.3: Confidence intervals** 



©2010 Raj Jain www.rajjain.com 

21-35 



### **Missing Observations** 

- Recommended Method: 

   - Divide the sums by respective number of observations 

   - Adjust the degrees of freedoms of sums of squares 

   - Adjust formulas for standard  deviations of effects 

- Other Alternatives: 

   - Replace the missing value  by     such that the residual  for the missing experiment is zero. 

   - Use y such that SSE is minimum. 

©2010 Raj Jain www.rajjain.com 

21-36 

#### **Case Study 21.4: RISC-I Execution Times** 

||||Proce|ssors<br>VAX-<br>|PDP-||
|---|---|---|---|---|---|---|
|Workloads<br>|RISC I|68000|Z80002|11/780<br>|11/70|C/70<br>|
|E-String Search|0.46|1.29|0.74<br>|0.60|0.41|1.01|
|<br>F-Bit Test<br>|0.06|0.29|0.43|0.29|0.37|0.55|
|H-Linked List|0.10|0.16<br>|0.24|0.12|0.19|0.25|
|K-Bit Matrix|0.43|1.72|2.24|1.29|1.72|4.00|
|I-Quick Sort<br>|50.40|206.64|262.08|151.20|181.44|292.32|
|Ackermann(3,6)<br>|3200.00||8960.00<br>|5120.00|5120.00||
|Recursive Qsort<br>|800.00||4720.00|1840.00|2560.00|1040.00|
|Puzzle (Subscript)<br>|4700.00<br>||19740.00|9400.00|7520.00|15980.00<br>|
|<br>Puzzle (Pointer)<br>|3200.00|13440.00|7360.00|4160.00|6400.00|6720.00|
|SED (Batch Editor)<br>|5100.00||22440.00|5610.00|5610.00|13260.00|
|Towers Hanoi (18)|6800.00||28560.00|12240.00|15640.00|10880.00|



©2010 Raj Jain www.rajjain.com 

21-37 

#### **Case Study 21.5: Using Multiplicative Model** 

|Workloads<br>|RISC I<br>|68000<br>|P<br>Z80002<br>|rocessors<br>VAX-11/780<br>|PDP-11/70<br>|C/70<br>|Row<br>Sum <br>|Row<br> Mean <br>|Row<br> Effect<br>|
|---|---|---|---|---|---|---|---|---|---|
|E-String Search<br>F-Bit Test<br>|-0.34<br>-1.22<br>|0.11<br>-0.54<br>|-0.13<br>-0.36<br>|-0.22<br>-0.54<br>|-0.38<br>-0.43<br>|0.01<br>-0.26<br>|-0.96<br>-3.36<br>|-0.16<br>-0.56<br>|-2.16<br>-2.55<br>|
|H-Linked List<br>|-1.00<br>|-0.80<br>|-0.62<br>|-0.92<br>|-0.72<br>|-0.60<br>|-4.66<br>|-0.78<br>|-2.77<br>|
|K-Bit Matrix<br>|-0.37<br>|0.24<br>|0.35<br>|0.11<br>|0.24<br>|0.60<br>|1.17<br>|0.19<br>|-1.80<br>|
|I-Quick Sort<br>|1.70<br>|2.32|2.42<br>|2.18<br>|2.26<br>|2.47|13.34<br>|2.22<br>|0.23<br>|
|<br>Ackermann(3,6)<br>|3.51<br>||3.95<br>|3.71<br>|3.71<br>||14.88<br>|3.72<br>|1.72<br>|
|Recursive Qsort<br>|2.90<br>||3.67<br>|3.26<br>|3.41<br>|3.02<br>|16.27<br>|3.25<br>|1.26<br>|
|Puzzle (Subscript)<br>|3.67<br>||4.30<br>|3.97<br>|3.88<br>|4.20<br>|20.02<br>|4.00<br>|2.01<br>|
|<br>Puzzle (Pointer)<br>|3.51<br>|4.13|3.87<br>|3.62<br>|3.81<br>|3.83<br>|22.75<br>|3.79<br>|1.80<br>|
|SED (Batch Editor)<br>Towers Hanoi (18)<br>|3.71<br>3.83<br>||4.35<br>4.46<br>|3.75<br>4.09<br>|3.75<br>4.19<br>|4.12<br>4.04<br>|19.68<br>20.61<br>|3.94<br>4.12|1.94<br>2.13|
|Column Sum<br>|19.90<br>|5.45<br>|26.25<br>|23.01<br>|23.70<br>|21.42<br>|119.73|||
|Column Mean<br>|1.81<br>|0.91<br>|2.39<br>|2.09<br>|2.15<br>|2.14<br>||2.00||
|Column effect|-0.19|-1.09|0.39|0.10|0.16|0.15||||



©2010 Raj Jain www.rajjain.com 

21-38 

### **Case Study 21.5: Experimental Errors** 

||||P<br>|rocessors<br>|||
|---|---|---|---|---|---|---|
|Workloads<br>|RISC I|68000|Z80002|VAX-11/780|PDP-11/70|C/70|
|E-String Search|0.01<br>|1.36<br>|-0.36<br>|-0.16<br>|-0.38<br>|0.02<br>|
|<br>F-Bit Test<br>|-0.48<br>|1.11<br>|-0.20<br>|-0.08|-0.03<br>|0.15<br>|
|H-Linked List|-0.04<br>|1.07<br>|-0.23<br>|-0.24<br>|-0.10<br>|0.03<br>|
|K-Bit Matrix|-0.37<br>|1.13<br>|-0.24<br>|-0.18|-0.12<br>|0.26<br>|
|I-Quick Sort<br>|-0.33<br>|1.18|-0.20<br>|-0.14<br>|-0.12<br>|0.10|
|Ackermann(3,6)|-0.03<br>||-0.16<br>|-0.11<br>|-0.17||
|Recursive Qsort<br>|-0.16<br>||0.03|-0.08<br>||-0.38<br>|
|Puzzle (Subscript)|-0.15<br>||-0.10<br>|-0.13<br>|-0.29<br>|0.05<br>|
|<br>Puzzle (Pointer)<br>|-0.10|1.42|-0.32<br>|-0.27<br>|-0.15 <br>|-0.11<br>|
|SED (Batch Editor)<br>|-0.04||0.02|-0.28|-0.35<br>|0.04<br>|
|Towers Hanoi (18)|-0.10||-0.06|-0.13|-0.09|-0.23|



©2010 Raj Jain www.rajjain.com 

21-39 

#### **Case Study 21.5: Experimental Errors (Cont)** 

SSE =∑eij<sup>= 11.01</sup> i,j 口 16 independent parameters ( μ , α j, and β i) have been computed ⇒ Errors have 60-1-5-10 or 44 degrees of freedom. 

SSE 11.01 MSE = = 0.25 Ve 44 

> 口 The standard deviation of errors is: se = √MSE = √0.25 = 0.05 

口 The standard deviation of α j: N � cj Sαj= Se1 Ncj 口 cj = number of observations in column cj. 

©2010 Raj Jain www.rajjain.com 

21-40 



### **Case Study 21.5 (Cont)** 

� The standard deviation of the row effects: 



ri=number of observations in the _i_ th row. 

©2010 Raj Jain www.rajjain.com 

21-41 



#### **Case Study 21.5: CIs for Processor Effects** 



©2010 Raj Jain www.rajjain.com 

21-42 



### **Case Study 21.5: Visual Tests** 



©2010 Raj Jain www.rajjain.com 21-43 



### **Case Study 21.5: Analysis without 68000** 





<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

21-44 



### **Case Study 21.5: RISC-I Code Size** 

|||||Processors<br>|||
|---|---|---|---|---|---|---|
|Benchmarks<br>|RISC I|68000|Z8002|VAX-11//780|PDP-11/70|C/70<br>|
|E-String Search|140|112|126|98|112|98|
|<br>F-Bit Test|120|144|180|144|168|120|
|H-Linked List|176|123|141|211|299|141|
|K-Bit Matrix|288|317|374<br>|288|374|317|
|I-Quick Sort<br>|992|694|1091|893|1091|893|
|Ackermann(3,6)<br>|144||302|72|86<br>|86|
|Recursive Qsort<br>|2736||1368|1368|1642|1642|
|Puzzle (Subscript)<br>|2796|2516|1398<br>|1398|1398<br>|1678|
|<br>Puzzle (Pointer)<br>|752||602|451|376|376|
|SED (Batch Editor)|17720||17720<br>|10632|8860|8860|
|Towers Hanoi (18)|96||240|77|96|67|



©2010 Raj Jain www.rajjain.com 

21-45 



### **Case Study 21.5: Confidence Intervals** 



©2010 Raj Jain www.rajjain.com 

21-46 

**Summary** ~~<u><mark>8</mark></u>~~ 

Two Factor Designs Without Replications 

> 口 Model: Yij = � + αj + βi + eij Effects are computed so that: a =0 

> 口 Effects: � = ¯..; αj = ¯.j � ¯..; βi = ¯i. � ¯.. 

©2010 Raj Jain www.rajjain.com 

21-47 

### **Summary (Cont)** 

Allocation of variation: SSE can be calculated after computing other terms below ∑ij yij = ab�2 + b∑ja2 + aΣiβ2 + ∑ijkeijk SSY SS0 + SSA 十 SSB 十 SSE 

Degrees of freedom: SSY = SS0 + SSA SSB 十 SSE ab 1(1 � 9)(1 � p) + (1 � 9) + (1 � p) + 

0 Mean squares: SSA. SSB. SSE MSA = a-1 MSB = b-1; MSE =(a�1)(b�1) Analysis of variance: MSA/MSE should be greater than F[1�α;a�1,(a�1)(b�1)]. MSB/MSE should be greater than F[1-α;b-1,(a�1)(b�1)]· 

©2010 Raj Jain www.rajjain.com 

21-48 

### **Summary (Cont)** 

Standard deviation of effects: μ Contrasts: For ∑q=1 hj αj, ∑j=1 hj = 0: Mean = ∑j=1 hj y.j; Variance = s2 ∑j=1 h2/b For Σi=1 hi βi, Σi=1 hi = 0: Mean = Σi=1 hi yi.; Variance = s2 Σi=1 h2 /a All confidence intervals are calculated using t[1- α /2;(a-1)(b-1)]. Model assumptions: 

> A Errors are IID normal variates with zero mean. Errors have the same variance for all factor levels. The effects of various factors and errors are additive. Visual tests: 

No trend in scatter plot of errors versus predicted responses The normal quantile-quantile plot of errors should be linear. 

©2010 Raj Jain www.rajjain.com 

21-49 



### **Exercise 21.1** 

- Analyze the data of Case study 21.2 using an  additive model. � Plot residuals as a function of predicted response. 

- Also, plot a normal quantile-quantile plot for the residuals. 

- � Determine 90% confidence intervals for the paired differences. 

- Are the processors significantly different? 

- Discuss what indicators in the data, analysis, or plot would suggest that this is  not a good model. 

©2010 Raj Jain www.rajjain.com 

21-50 



### **Exercise 21.2** 

Analyze the data of Table 21.18 using a multiplicative model and verify your analysis with the results presented in Table 21.19. 

©2010 Raj Jain www.rajjain.com 

21-51 



### **Exercise 21.3** 

Analyze the code size data of Table 21.23. Ignore the second column corresponding to 68000 for this exercise. Answer the following: 

- a. What percentage of variation is explained by the processor? 

- b. What percentage of variation can be attributed to the workload? 

- c. Is there a significant (at 90% confidence) difference between any two processors? 

©2010 Raj Jain www.rajjain.com 

21-52 



### **Exercise 21.4** 

Repeat Exercise 21.3 with the 68000 column included. 

©2010 Raj Jain www.rajjain.com 

21-53 



### **Homework** 

� Submit answer to Exercise 21.1 

©2010 Raj Jain www.rajjain.com 

21-54 

