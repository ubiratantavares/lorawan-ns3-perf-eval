# Two Factor Two Factor Full Factorial Design Full Factorial Design

# with Replications with Replications

©2010 Raj Jain www.rajjain.com 22-1

-- page 1 --

## Overview Overview

� Model � Computation of Effects � Estimating Experimental Errors � Allocation of Variation � ANOVA Table and F-Test � Confidence Intervals For Effects

22-2

-- page 2 --

## Model Model

� Replications allow separating out the interactions from experimental errors. � Model: With *r* replications

� Here,

�

22-3

-- page 3 --

## Model (Cont) Model (Cont)

� The effects are computed so that their sum is zero:

� The interactions are computed so that their row as well as column sums are zero:

� The errors in each experiment add up to zero:

22-4

-- page 4 --

## Computation of Effects Computation of Effects

� Averaging the observations in each cell:

� Similarly,

⇒ Use cell means to compute row and column effects.

22-5

-- page 5 --

## Example 22.1: Code Size Example 22.1: Code Size

22-6

-- page 6 --

## Example 22.1: Log Transformation Example 22.1: Log Transformation

22-7

-- page 7 --

## Example 22.1: Computation of Effects Example 22.1: Computation of Effects

� An average workload on an average processor requires a code <sup>3.94</sup>

|size of 10|(8710 instructions).||
|---|---|---|
|Processor W requires 10||(=1.69) less code than avg processor.|
|Processor X requires 10 processor and so on. The ratio of code sizes of an average workload on processor W||(=1.05) less than an average|
|and X is 10|(= 1.62).||

0.23
� � <sup>0.02</sup> � <u><sup>0.21</sup></u> 22-8

-- page 8 --

## Example 22.1: Interactions Example 22.1: Interactions

� Check: The row as well column sums of interactions are zero.

� Interpretation: Workload I on processor W requires 0.02 less log code size than an average workload on processor W or equivalently 0.02 less log code size than I on an average processor. 22-9

-- page 9 --

## Computation of Errors Computation of Errors

� Estimated Response:

� Error in the *k*th replication:

� **Example 22.2**: Cell mean for (1,1) = 3.8427 Errors in the observations in this cell are:

3.8455-3.8427 = 0.0028
3.8191-3.8427 = -0.0236, and
3.8634-3.8427 = 0.0208 Check: Sum of the three errors is zero.
22-10

-- page 10 --

## Allocation of Variation Allocation of Variation

� Interactions explain less than 5% of variation ⇒ may be ignored.

22-11

-- page 11 --

## Analysis of Variance Analysis of Variance

� Degrees of freedoms:

�

22-12

-- page 12 --

## ANOVA for Two Factors w Replications ANOVA for Two Factors w Replications

�

22-13

-- page 13 --

## Example 22.4: Code Size Study Example 22.4: Code Size Study

� All three effects are statistically significant at a significance level of 0.10.

22-14

-- page 14 --

## Confidence Intervals For Effects Confidence Intervals For Effects

� Use *t* values at *ab(r-1)* degrees of freedom for confidence intervals

22-15

-- page 15 --

## Example 22.5: Code Size Study Example 22.5: Code Size Study

� From ANOVA table: s =0.03. The standard deviation of e processor effects:

� The error degrees of freedom: *ab(r-1)* = 40 ⇒ use Normal tables For 90% confidence, z<sub>0.95</sub> = 1.645 90% confidence interval for the effect of processor W is: α₁ ¨ t s<sub>α</sub> = -0.2304 ¨ 1.645 × 0.0060 = -0.2304 ¨ 0.00987 = (-0.2406, -0.2203) The effect is significant.

22-16

-- page 16 --

## Example 22.5: Conf. Intervals (Cont) Example 22.5: Conf. Intervals (Cont)

� The intervals are very narrow. 22-17

-- page 17 --

## Example 22.5: CI for Interactions Example 22.5: CI for Interactions

22-18

-- page 18 --

## Example 22.5: Visual Tests Example 22.5: Visual Tests

� No visible trend. � Approximately linear ⇒ normality is valid.

22-19

-- page 19 --

## Summary Summary

� Replications allow interactions to be estimated

� SSE has ab(r-1) degrees of freedom � Need to conduct F-tests for MSA/MSE, MSB/MSE, MSAB/MSE

22-20

-- page 20 --

## Exercise 22.1 Exercise 22.1

Measured CPU times for three processors A1, A2, and A3, on five workloads B1, B2, through B5 are shown in the table. Three replications of each experiment are shown. Analyze the data and answer the following: ¾ Are the processors different from each other at 90% level of confidence? ¾ What percent of variation is explained by the processor-workload interaction? ¾ Which effects in the model are not significant at 90% confidence.

22-21

-- page 21 --

## Homework Homework

� Submit answer to Exercise 22.1. Show all numerical values.

22-22

-- page 22 --
