# Comparing Systems Comparing Systems Using Sample Data Using Sample Data

©2010 Raj Jain www.rajjain.com 13-1

-- page 1 --

## Overview Overview

� Sample Versus Population � Confidence Interval for The Mean � Approximate Visual Test � One Sided Confidence Intervals � Confidence Intervals for Proportions � Sample Size for Determining Mean and proportions

13-2

-- page 2 --

## Sample Sample

� Old French word `essample' ⇒ `sample' and `example' � One example ≠ theory � One sample ≠ Definite statement

13-3

-- page 3 --

## Sample Versus Population Sample Versus Population

� Generate several million random numbers with mean μ and standard deviation σ Draw a sample of n observations ≠μ � Sample mean ≠ population mean � Parameters: population characteristics = Unknown = Greek � Statistics: Sample estimates = Random = English

13-4

|� �|k|samples ⇒|k ⇒ Can't get a single estimate of μ ⇒ Use bounds c_{1} and c_{2}: Probability{c₁ Confidence interval: [(c, c)]|Sample means 1|Confidence Interval for The Mean Confidence Interval for The Mean ≤ μ ≤ c} = 1- α 2 2||
|---|---|---|---|---|---|---|
|� �|||Significance level: α Confidence level: 100(1-α)||||
|�|||Confidence coefficient: 1-α||c₁|c₂ μ ©2010 Raj Jain www.rajjain.com|
||||||13-5||

-- page 4 --

## Determining Confidence Interval Determining Confidence Interval

� Use 5-percentile and 95-percentile of the sample means to get 90% Confidence interval ⇒ Need many samples. � Central limit theorem: Sample mean of independent and identically distributed observations:

Where μ = population mean, σ = population standard deviation � Standard Error: Standard deviation of the sample mean =

� 100(1-a)% confidence interval for μ:

z<sub>1-α/2</sub> = (1-α/2)-quantile of N(0,1) -z<sub>1-α/2</sub> z<sub>1-α/2</sub> 13-6

-- page 6 --

## Example 13.1 Example 13.1

� = 3.90, s = 0.95 and *n* = 32 � A 90% confidence interval for the mean = � We can state with 90% confidence that the population mean is between 3.62 and 4.17 The chance of error in this statement is 10%.

13-7

-- page 7 --

## Confidence Interval: Meaning Confidence Interval: Meaning

� If we take 100 samples and construct confidence interval for each sample, the interval would include the population mean in 90 cases.

c₁ <u>μ</u> c₂

#### Total yes > 100(1-α)

13-8

-- page 8 --

## Confidence Interval for Small Samples Confidence Interval for Small Samples

� 100(1-α) % confidence interval for for n < 30:

� t = (1-α/2)-quantile of a t-variate with n-1 [1-α/2; n-1] degrees of freedom

13-9

-- page 9 --

� Sample: -0.04, -0.19, 0.14, -0.09, -0.14, 0.19, 0.04, and 0.09. � Mean = 0, Sample standard deviation = 0.138. � For 90% interval: t<sub>[0.95;7]</sub> = 1.895 � Confidence interval for the mean

13-10

-- page 10 --

## Testing For A Zero Mean Testing For A Zero Mean

13-11

-- page 11 --

� Difference in processor times: {1.5, 2.6, -1.8, 1.3, -0.5, 1.7,

2.4}.
� Question: Can we say with 99% confidence that one is superior to the other? Sample size = *n* = 7 Mean = 7.20/7 = 1.03 Sample variance = (22.84 - 7.20*7.20/7)/6 = 2.57 Sample standard deviation} = = 1.60

t = 3.707 [0.995; 6] � 99% confidence interval = (-1.21, 3.27)

13-12

-- page 12 --

## Example 13.3 (Cont) Example 13.3 (Cont)

� Opposite signs ⇒ we cannot say with 99% confidence that the mean difference is significantly different from zero. � Answer: They are same. � Answer: The difference is zero.

13-13

-- page 13 --

� Difference in processor times: {1.5, 2.6, -1.8, 1.3, -

0.5, 1.7, 2.4}.
� Question: Is the difference 1? � 99% Confidence interval = (-1.21, 3.27) � Yes: The difference is 1

13-14

-- page 14 --

## Paired vs. Unpaired Comparisons Paired vs. Unpaired Comparisons

� **Paired**: one-to-one correspondence between the ith test of system A and the ith test on system B � Example: Performance on ith workload � Use confidence interval of the difference � **Unpaired**: No correspondence � Example: *n* people on System A, *n* on System B ⇒Need more sophisticated method

13-15

-- page 15 --

� Performance: {(5.4, 19.1), (16.6, 3.5), (0.6, 3.4), (1.4, 2.5), (0.6, 3.6), (7.3, 1.7)}. Is one system better? � Differences: {-13.7, 13.1, -2.8, -1.1, -3.0, 5.6}.

� Answer: No. They are not different.

13-16

-- page 16 --

## Unpaired Observations Unpaired Observations

� Compute the sample means:

� Compute the sample standard deviations:

13-17

-- page 17 --

## Unpaired Observations (Cont) Unpaired Observations (Cont)

� Compute the mean difference: � Compute the standard deviation of the mean difference:

� Compute the effective number of degrees of freedom:

� Compute the confidence interval for the mean difference:

13-18

-- page 18 --

� Times on System A: {5.36, 16.57, 0.62, 1.41, 0.64, 7.26} Times on system B: {19.12, 3.52, 3.38, 2.50, 3.60, 1.74} � Question: Are the two systems significantly different? � For system A:

� For System B:

13-19

-- page 19 --

## Example 13.6 (Cont) Example 13.6 (Cont)

� The confidence interval includes zero ⇒ the two systems are not different.

13-20

-- page 20 --

## Approximate Visual Test Approximate Visual Test

13-21

-- page 21 --

� Times on System A: {5.36, 16.57, 0.62, 1.41, 0.64, 7.26} Times on system B: {19.12, 3.52, 3.38, 2.50, 3.60, 1.74} t = 2.015 [0.95, 5] � The 90% confidence interval for the mean of A = 5.31 ¨ (2.015) = (0.24, 10.38) � The 90% confidence interval for the mean of B = 5.64 ¨ (2.015) = (0.18, 11.10) � Confidence intervals overlap and the mean of one falls in the confidence interval for the other. ⇒ Two systems are not different at this level of confidence.

13-22

-- page 22 --

## What Confidence Level To Use? What Confidence Level To Use?

� Need not always be 90% or 95% or 99% � Base on the loss that you would sustain if the parameter is outside the range and the gain you would have if the parameter is inside the range. � Low loss ⇒ Low confidence level is fine

E.g., lottery of 5 Million with probability 10<sup>-7</sup>
� 90% confidence ⇒ buy nine million tickets � 0.01% confidence level is fine. � 50% confidence level may or may not be too low � 99% confidence level may or may not be too high

13-23

-- page 23 --

### Hypothesis Testing vs. Confidence Intervals Hypothesis Testing vs. Confidence Intervals

� Confidence interval provides more information � Hypothesis test = yes-no decision � Confidence interval also provides possible range � Narrow confidence interval ⇒ high degree of precision � Wide confidence interval ⇒ Low precision � Example: (-100,100) ⇒ No difference (-1,1) ⇒ No difference � Confidence intervals tell us not only what to say but also how loudly to say it � CI is easier to explain to decision makers � CI is more useful.

E.g., parameter range (100, 200) vs. Probability of (parameter = 110) = 3%
13-24

-- page 24 --

## One Sided Confidence Intervals One Sided Confidence Intervals

� Two side intervals: 90% Confidence ⇒ P(Difference > upper limit) = 5% ⇒ P(Difference < Lower limit) = 5% � One sided Question: Is the mean greater than 0? ⇒ One side confidence interval � One sided lower confidence interval for μ:

Note t at 1-α (not 1-α/2) � One sided upper confidence interval for μ:

� For large samples: Use z instead of t 13-25

-- page 25 --

� Time between crashes

� Assume unpaired observations � Mean difference:

� Standard deviation of the difference:

� Effective number of degrees of freedom: 13-26

-- page 26 --

## Example 13.8 (Cont) Example 13.8 (Cont)

� ν > 30 ⇒ Use z rather than t � One sided test ⇒ Use z<sub>0.90</sub>=1.28 for 90% confidence � 90% Confidence interval: (-17.37, -17.37+1.28 * 19.35)=(-17.37, 7.402) � CI includes zero ⇒ System A is not more susceptible to crashes than system B. 13-27

-- page 27 --

## Confidence Intervals for Proportions Confidence Intervals for Proportions

� Proportion = probabilities of various categories

E.g., P(error)=0.01, P(No error)=0.99
� n₁ of n observations are of type 1 ⇒

� Assumes Normal approximation of Binomial distribution ⇒ Valid only if *np*≥ 10. � Need to use binomial tables if *np* < 10 Can't use t-values

13-28

-- page 28 --

## CI for Proportions (Cont) CI for Proportions (Cont)

� 100(1-α)% one sided confidence interval for the proportion: <sup>‡</sup>

‡ Provided *np*≥ 10.

13-29

-- page 29 --

� 10 out of 1000 pages printed on a laser printer are illegible.

� np≥ 10

� 90% confidence interval = 0.01 ¨ (1.645)(0.003) = (0.005, 0.015) � 95% confidence interval = 0.01 ¨ (1.960)(0.003) = (0.004, 0.016)

13-30

-- page 30 --

## Example 13.9 (Cont) Example 13.9 (Cont)

� At 90% confidence:

0.5% to 1.5% of the pages are illegible Chances of error = 10%
� At 95% Confidence:

0.4% to 1.6% of the pages are illegible Chances of error = 5%
13-31

-- page 31 --

� 40 Repetitions on two systems: System A superior in 26 repetitions � Question: With 99% confidence, is system A superior? p = 26/40 = 0.65 � Standard deviation = � 99% confidence interval = 0.65 ¨ (2.576)(0.075) = (0.46, 0.84) � CI includes 0.5 ⇒ we cannot say with 99% confidence that system A is superior. � 90% confidence interval = 0.65 ¨ (1.645)(0.075) = (0.53, 0.77) � CI does not include 0.5 ⇒ Can say with 90% confidence that system A is superior. 13-32

-- page 32 --

## Sample Size for Determining Mean Sample Size for Determining Mean

� Larger sample ⇒ Narrower confidence interval \R Higher confidence � Question: How many observations n to get an accuracy of § r% and a confidence level of 100(1-α)%?

� r% Accuracy ⇒

⇒

13-33

-- page 33 --

� Sample mean of the response time = 20 seconds Sample standard deviation = 5 Question: How many repetitions are needed to get the response time accurate within 1 second at 95% confidence? � Required accuracy = 1 in 20 = 5% Here, = 20, s= 5, z= 1.960, and r=5,

n =

A total of 97 observations are needed.

13-34

-- page 34 --

## Sample Size for Determining Proportions Sample Size for Determining Proportions

To get a half-width (accuracy of) r:

13-35

-- page 35 --

� Preliminary measurement : illegible print rate of 1 in 10,000. � Question: How many pages must be observed to get an accuracy of 1 per million at 95% confidence? � Answer:

A total of 384.16 million pages must be observed.

13-36

-- page 36 --

� Algorithm A loses 0.5% of packets and algorithm B loses

0.6%.
� Question: How many packets do we need to observe to state with 95% confidence that algorithm A is better than the algorithm B? � Answer:

13-37

-- page 37 --

## Example 13.13 (Cont) Example 13.13 (Cont)

� For non-overlapping intervals:

� n = 84340 ⇒ We need to observe 85,000 packets.

13-38

-- page 38 --

## Summary Summary

� All statistics based on a sample are random and should be specified with a confidence interval � If the confidence interval includes zero, the hypothesis that the population mean is zero cannot be rejected � Paired observations ⇒ Test the difference for zero mean � Unpaired observations ⇒ More sophisticated test � Confidence intervals apply to proportions too.

13-39

-- page 39 --

## Exercise 13.1 Exercise 13.1

� Given two samples {x, x, …, x } and {y, y, …, y } from n n normal population N(μ,1), what is the distribution of: ¾ Sample means: ¾ Difference of the means: ¾ Sum of the means: ¾ Mean of the means: ¾ <sub>x</sub> <sub>y</sub>

|Normalized sample variances: s|, s|
|---|---|
|Sum of sample variances: s|+ s|
|Ratio of sample variances: s|/s|

¾ <sub>x</sub> <sub>y</sub> ¾ <sub>x</sub> <sub>y</sub> ¾ Ratio

13-40

-- page 40 --

## Exercise 13.2 Exercise 13.2

� Answer the following for the data of Exercise 12.1: ¾ What is the 10-percentile and 90-percentile from the sample? ¾ What is the mean number of disk I/Os per program? ¾ What is the 90% confidence interval for the mean? ¾ What fraction of programs make less than or equal to 25 I/Os and what is the 95% confidence interval for the fraction? ¾ What is the one sided 90% confidence interval for the mean?

13-41

-- page 41 --

## Exercise 13.3 Exercise 13.3

� For the code size data of Table 11.2, find the confidence intervals for the average code sizes on various processors. Choose any two processors and answer the following: ¾ At what level of significance, can you say that one is better than the other? ¾ How many workloads would you need to decide the superiority at 90% confidence?

13-42

-- page 42 --

## Homework Homework

� Read chapter 13 � Submit solution to Exercise 13.2

13-43

-- page 43 --
