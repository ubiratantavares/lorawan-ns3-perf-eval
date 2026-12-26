# Simple Linear Simple Linear Regression Models Regression Models

©2010 Raj Jain www.rajjain.com 14-1

-- page 1 --

## Overview Overview

1. Definition of a Good Model
2. Estimation of Model parameters
3. Allocation of Variation
4. Standard deviation of Errors
5. Confidence Intervals for Regression Parameters
6. Confidence Intervals for Predictions
7. Visual Tests for verifying Regression Assumption
14-2

-- page 2 --

## Simple Linear Regression Models Simple Linear Regression Models

� **Regression Model**: Predict a response for a given set of predictor variables. � **Response Variable**: Estimated variable � **Predictor Variables**: Variables used to predict the response. predictors or factors � **Linear Regression Models**: Response is a linear function of predictors. � **Simple Linear Regression Models**: Only one predictor

14-3

-- page 3 --

## Definition of a Good Model Definition of a Good Model

y*y y y*

x*x x x* Good Good Bad

14-4

-- page 4 --

## Good Model (Cont) Good Model (Cont)

� Regression models attempt to minimize the distance measured vertically between the observation point and the model line (or curve). � The length of the line segment is called residual, modeling error, or simply error. � The negative and positive errors should cancel out ⇒ Zero overall error Many lines will satisfy this criterion.

14-5

-- page 5 --

## Good Model (Cont) Good Model (Cont)

� Choose the line that minimizes the sum of squares of the errors.

where, is the predicted response when the predictor variable is *x*. The parameter b₀ and b₁ are fixed regression parameters to be determined from the data. � Given *n* observation pairs {(*x, y₁*), …, (*x, y*)}, the *n* <sub>n</sub> estimated response for the ith observation is:

� The error is:

14-6

-- page 6 --

## Good Model (Cont) Good Model (Cont)

� The best linear model minimizes the sum of squared errors (SSE):

subject to the constraint that the mean error is zero:

� This is equivalent to minimizing the variance of errors (see Exercise).

14-7

-- page 7 --

## Estimation of Model Parameters Estimation of Model Parameters

� Regression parameters that give minimum error variance are:

and

� where,

14-8

-- page 8 --

## Example 14.1 Example 14.1

� The number of disk I/O's and processor times of seven programs were measured as: (14, 2), (16, 5), (27, 7), (42, 9), (39, 10), (50, 13), (83, 20) � For this data: *n*=7, Σ *xy*=3375, Σ *x*=271, Σ *x²*=13,855, Σ *y*=66, Σ *y²*=828, = 38.71, = 9.43. Therefore,

� The desired linear model is:

14-9

-- page 9 --

## Example 14.1 (Cont) Example 14.1 (Cont)

14-10

-- page 10 --

Example 14. (Cont)
Error Computation
Disk I/O's CPU Time Estimate Error Error2
ez

|  | xi | Yi | yi=b0+b1 xi | ei=yi−Yi |  |  |
| --- | --- | --- | --- | --- | --- | --- |
|  | 14 | 2 |  | 3.4043 | -1.4043 | 1.9721 |
|  | 16 | 5 |  | 3.8918 | 1.1082 | 1.2281 |
|  | 27 | 7 |  | 6.5731 | 0.4269 | 0.1822 |
|  | 42 | 9 |  | 10.2295 | -1.2295 | 1.5116 |
|  | 39 | 10 |  | 9.4982 | 0.5018 | 0.2518 |
|  | 50 | 13 |  | 12.1795 | 0.8205 | 0.6732 |
|  | 83 | 20 |  | 20.2235 | -0.2235 | 0.0500 |
| Σ | 271 | 66 |  | 66.0000 | 0.00 | 5.8690 |

©2010 Rai Jain www.rajjain.com
14-11

-- page 11 --

## Derivation of Regression Parameters Derivation of Regression Parameters

� The error in the ith observation is:

� For a sample of n observations, the mean error is:

� Setting mean error to zero, we obtain:

� Substituting b0 in the error expression, we get:

14-12

-- page 12 --

Derivation of Regression Parameters (Cont)
The sum of squared errors SSE is:
n
SSE M ei 2
i=1
n
M (Yi i − y)2 + 2b1 (yi − y) (xi − x) + b2 (xi − x) 2
i=1

| 1 | n |  |  |  | 1 | n |  |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | 1 | (yi − y) | 2 - 2b1 |  |  | M | (yi − y) (xi − x) |
| n − 1 |  |  |  | n − 1 |  |  |  |
|  | i=1 |  |  |  |  | i=1 |  |
| +b2 1 |  | M n (xi − x)2 |  | 2 |  |  |  |

n -1
i=1
S 2 - 2b18 S 2 +b b2s 2
y xy S x
©2010 Rai Jain www.raijain.com
14-13

-- page 13 --

## Derivation (Cont) Derivation (Cont)

� Differentiating this equation with respect to b₁ and equating the result to zero:

� That is,

14-14

-- page 14 --

Allocation of Variation
 Error variance without Regression = Variance of the response
Error = εi = Observed Response - Predicted Response
yi − y
and
1 Σ n
Variance of Errors without regression
e
n − 1
i=1
1 n
∑(yi − y)
n − 1
i=1
Variance of y
©2010 Rai Jain www.rajjain.com
14-15

-- page 15 --

## Allocation of Variation (Cont) Allocation of Variation (Cont)

� The difference between SST and SSE is the sum of squares explained by the regression. It is called SSR:

or

� The fraction of the variation that is explained determines the goodness of the regression and is called the coefficient of determination, R :

14-17

-- page 17 --

## Allocation of Variation (Cont) Allocation of Variation (Cont)

� The higher the value of R, the better the regression. R =1 ⇒ Perfect fit R =0 ⇒ No fit

� Coefficient of Determination = {Correlation Coefficient (x,y)}² � Shortcut formula for SSE:

14-18

-- page 18 --

Example 14.2
 For the disk I/O-CPU time data of Example 14.1:
SSE = Σy2 − b₀Σy − b1Σxy
828 + 0.0083 × 66 − 0.2438 × 3375 = 5.87
SST = SSY − SS0 = Σy2 − n(y)2
二  828 − 7 × (9.43)2 = 205.71
SSR = SST − SSE = 205.71 − 5.87 = 199.84
R² = SSR 199.84 = 0.9715
SST205.71
 The regression explains 97% of CPU time's variation.
©2010 Rai Jain www.rajjain.com
14-19

-- page 19 --

## Standard Deviation of Errors

## Standard Deviation of Errors

� Since errors are obtained after calculating two regression parameters from the data, errors have *n-2* degrees of freedom

� SSE/*(n-2)* is called **mean squared errors** or (MSE). � Standard deviation of errors = square root of MSE. � SSY has *n* degrees of freedom since it is obtained from *n* independent observations without estimating any parameters. � SS0 has just one degree of freedom since it can be computed simply from � SST has *n-1* degrees of freedom, since one parameter must be calculated from the data before SST can be computed. 14-20

-- page 20 --

## Standard Deviation of Errors (Cont) Standard Deviation of Errors (Cont)

� SSR, which is the difference between SST and SSE, has the remaining one degree of freedom. � Overall,

� Notice that the degrees of freedom add just the way the sums of squares do.

14-21

-- page 21 --

## Example 14.3 Example 14.3

� For the disk I/O-CPU data of Example 14.1, the degrees of freedom of the sums are:

� The mean squared error is:

� The standard deviation of errors is:

14-22

-- page 22 --

**Confidence Intervals for Regression** **Confidence Intervals for Regression Params Params**

� Regression coefficients *b₀* and *b₁* are estimates from a single sample of size *n* ⇒ Random ⇒ Using another sample, the estimates may be different. If β₀ and β₁ are true parameters of the population. That is,

� Computed coefficients *b₀* and *b₁* are estimates of β₀ and β, respectively.

14-23

-- page 23 --

**Confidence Intervals (Cont)** **Confidence Intervals (Cont)**

� The 100(1-α)% confidence intervals for b₀ and b₁ can be be computed using t--- the 1-α/2 quantile of a t variate [1-α/2; n-2] with n-2 degrees of freedom. The confidence intervals are:

And

� If a confidence interval includes zero, then the regression parameter cannot be considered different from zero at the at 100(1-α)% confidence level.

14-24

-- page 24 --

## Example 14.4 Example 14.4

� For the disk I/O and CPU data of Example 14.1, we have n=7, =38.71, =13,855, and s<sub>e</sub>=1.0834. � Standard deviations of b₀ and b₁ are:

14-25

-- page 25 --

## Example 14.4 (Cont) Example 14.4 (Cont)

� From Appendix Table A.4, the 0.95-quantile of a *t*-variate with 5 degrees of freedom is 2.015. ⇒ 90% confidence interval for b₀ is:

� Since, the confidence interval includes zero, the hypothesis that this parameter is zero cannot be rejected at 0.10 significance level. ⇒ b₀ is essentially zero. � 90% Confidence Interval for b₁ is:

� Since the confidence interval does not include zero, the slope b₁ is significantly different from zero at this confidence level.

14-26

-- page 26 --

Case Study 14.1: Remote Procedure Call
UNIX ARGUS

| Data | Time | Data | Time |
| --- | --- | --- | --- |
| Bytes | Bytes |  |  |
| 64 | 26.4 | 92 | 32.8 |
| 64 | 26.4 | 92 | 34.2 |
| 64 | 26.4 | 92 | 32.4 |
| 64 | 26.2 | 92 | 34.4 |
| 234 | 33.8 | 348 | 41.4 |
| 590 | 41.6 | 604 | 51.2 |
| 846 | 50.0 | 860 | 76.0 |
| 1060 | 48.4 | 1074 | 80.8 |
| 1082 | 49.0 | 1074 | 79.8 |
| 1088 | 42.0 | 1088 | 58.6 |
| 1088 | 41.8 | 1088 | 57.6 |
| 1088 | 41.8 | 1088 | 59.8 |
| 1088 | 42.0 | 1088 | 57.4 |

©2010 Rai Jain www.rajjain.com
14-27

-- page 27 --

## Case Study 14.1 (Cont) Case Study 14.1 (Cont)

� UNIX:

14-28

-- page 28 --

## Case Study 14.1 (Cont) Case Study 14.1 (Cont)

� ARGUS:

14-29

-- page 29 --

## Case Study 14.1 (Cont) Case Study 14.1 (Cont)

� Best linear models are:

� The regressions explain 81% and 75% of the variation, respectively. Does ARGUS takes larger time per byte as well as a larger set up time per call than UNIX?

14-30

-- page 30 --

Case Study 14.1 (Cont)
UNIX:

| Para- |  |  | Std. | Confidence |  |
| --- | --- | --- | --- | --- | --- |
| meter |  | Mean | Dev. |  | Interval |
|  | bo | 26.898 | 2.005 | 23.2968, 30.4988) |  |
|  | b1 | 0.017 | 0.003 | (0.0128, 0.0219) |  |

ARGUS:

| Para- |  |  | Std. | Confidence |  |
| --- | --- | --- | --- | --- | --- |
| meter |  | Mean | Dev. |  | Interval |
|  | bo | 31.068 | 4.711 | 22.6076, 39.5278) |  |
|  | b1 | 0.034 | 0.006 | (0.0231, 0.0443) |  |

Intervals for intercepts overlap while those of the slopes do not.
⇒ Set up times are not significantly different in the two
systems while the per byte times (slopes) are different.
©2010 Rai Jain www.rajjain.com
14-31

-- page 31 --

## Confidence Intervals for Predictions Confidence Intervals for Predictions

� This is only the mean value of the predicted response. Standard deviation of the mean of a future sample of m observations is:

� m =1 ⇒ Standard deviation of a single future observation:

14-32

-- page 32 --

## CI for Predictions (Cont) CI for Predictions (Cont)

� m = ∞ ⇒ Standard deviation of the mean of a large number of future observations at x : p

� 100(1-α)% confidence interval for the mean can be constructed using a t quantile read at *n-2* degrees of freedom.

14-33

-- page 33 --

## CI for Predictions (Cont) CI for Predictions (Cont)

� Goodness of the prediction decreases as we move away from the center.

14-34

-- page 34 --

## Example 14.5 Example 14.5

� Using the disk I/O and CPU time data of Example

14.1, let us estimate the CPU time for a program with 100 disk I/O's.
� For a program with 100 disk I/O's, the mean CPU time is:

14-35

-- page 35 --

## Example 14.5 (Cont) Example 14.5 (Cont)

� The standard deviation of the predicted mean of a large number of observations is:

� From Table A.4, the 0.95-quantile of the t-variate with 5 degrees of freedom is 2.015. ⇒ 90% CI for the predicted mean

14-36

-- page 36 --

Example 14.5 (Cont)
 CPU time of a single future program with 100 disk
I/O's:
(100 - 38.71)2 1/2
S91p = 1.0834 1+ = 1.6286
13, 855 - 7(38.71)2
 90% CI for a single prediction:
24.3674 干 (2.015)(1.6286)
(21.0858, 27.6489)
©2010 Rai Jain www.rajjain.com
14-37

-- page 37 --

## Visual Tests for Regression Assumptions Visual Tests for Regression Assumptions

Regression assumptions:

1. The true relationship between the response variable *y* and the predictor variable *x* is linear.
2. The predictor variable *x* is non-stochastic and it is measured without any error.
3. The model errors are statistically independent.
4. The errors are normally distributed with zero mean and a constant standard deviation.
14-38

-- page 38 --

## 1. Linear Relationship: Visual Test

## 1. Linear Relationship: Visual Test

� Scatter plot of y versus x ⇒ Linear or nonlinear relationship

14-39

-- page 39 --

## 2. Independent Errors: Visual Test 2. Independent Errors: Visual Test

1. Scatter plot of ε versus the predicted response
i

� All tests for independence simply try to find dependence.

14-40

-- page 40 --

## Independent Errors (Cont) Independent Errors (Cont)

2. Plot the residuals as a function of the experiment number
14-41

-- page 41 --

## 3. Normally Distributed Errors: Test 3. Normally Distributed Errors: Test

� Prepare a normal quantile-quantile plot of errors. Linear ⇒ the assumption is satisfied.

14-42

-- page 42 --

## 4. Constant Standard Deviation of Errors

## 4. Constant Standard Deviation of Errors

� Also known as **homoscedasticity**

� Trend ⇒ Try curvilinear regression or transformation

14-43

-- page 43 --

## Example 14.6

## Example 14.6

For the disk I/O and CPU time data of Example 14.1

Residual CPU time in ms Residual Quantile Number of disk I/Os Predicted Response Normal Quantile

1. Relationship is linear
2. No trend in residuals ⇒ Seem independent
3. Linear normal quantile-quantile plot ⇒ Larger deviations at lower values but all values are small
14-44

-- page 44 --

## Example 14.7: RPC Performance Example 14.7: RPC Performance

Residual Residual Quantile

Predicted Response Normal Quantile

1. Larger errors at larger responses
2. Normality of errors is questionable
14-45

-- page 45 --

## Summary Summary

� **Terminology**: Simple Linear Regression model, Sums of Squares, Mean Squares, degrees of freedom, percent of variation explained, Coefficient of determination, correlation coefficient � Regression parameters as well as the predicted responses have confidence intervals � It is important to verify assumptions of linearity, error independence, error normality ⇒ Visual tests 14-46

-- page 46 --

## Exercise 14.7 Exercise 14.7

� The time to encrypt a *k* byte record using an encryption technique is shown in the following table. Fit a linear regression model to this data. Use visual tests to verify the regression assumptions.

14-53

-- page 47 --

## Exercise 2.1 Exercise 2.1

� From published literature, select an article or a report that presents results of a performance evaluation study. Make a list of good and bad points of the study. What would you do different, if you were asked to repeat the study?

14-54

-- page 48 --

## Homework Homework

� Read Chapter 14 � Submit answers to exercise 14.7 � Submit answer to exercise 2.1

14-55

-- page 49 --
