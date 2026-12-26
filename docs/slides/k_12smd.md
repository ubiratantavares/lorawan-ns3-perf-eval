# Summarizing Summarizing Measured Data Measured Data

©2010 Raj Jain www.rajjain.com 12-1

-- page 1 --

## Overview Overview

� Basic Probability and Statistics Concepts: CDF, PDF, PMF, Mean, Variance, CoV, Normal Distribution � Summarizing Data by a Single Number: Mean, Median, and Mode, Arithmetic, Geometric, Harmonic Means � Mean of A Ratio � Summarizing Variability: Range, Variance, percentiles, Quartiles � Determining Distribution of Data: Quantile-Quantile plots

12-2

-- page 2 --

### Part III: Probability Theory and Statistics Part III: Probability Theory and Statistics

1. How to report the performance as a single number? Is specifying the mean the correct way?
2. How to report the variability of measured quantities? What are the alternatives to variance and when are they appropriate?
3. How to interpret the variability? How much confidence can you put on data with a large variability?
4. How many measurements are required to get a desired level of statistical confidence?
5. How to summarize the results of several different workloads on a single computer system?
6. How to compare two or more computer systems using several different workloads? Is comparing the mean sufficient?
7. What model best describes the relationship between two variables? Also, how good is the model?
12-3

-- page 3 --

## Basic Probability and Statistics Concepts Basic Probability and Statistics Concepts

� **Independent Events**: Two events are called independent if the occurrence of one event does not in any way affect the probability of the other event. � **Random Variable**: A variable is called a random variable if it takes one of a specified set of values with a specified probability.

12-4

|�||CDF, PDF, and PMF CDF, PDF, and PMF Cumulative Distribution Function|:|
|---|---|---|---|
|� 1|Probability Density Function||:|
|F(x)||f(x)||
|0|x||x ©2010 Raj Jain www.rajjain.com|
|||12-5||

-- page 4 --

## CDF, PDF, and PMF (Cont) CDF, PDF, and PMF (Cont)

� Given a pdf f(x):

� **Probability Mass Function**: For discrete random variables: *f(x<sub>i)</sub>*

*x<sub>i</sub>*

12-6

-- page 6 --

## Mean, Variance, Mean, Variance, CoV CoV

� **Mean** or **Expected Value**:

� **Variance**: The expected value of the square of distance between x and its mean

� **Coefficient of Variation**:

12-7

-- page 7 --

## Covariance and Correlation Covariance and Correlation

� **Covariance**:

� For independent variables, the covariance is zero:

� Although independence always implies zero covariance, the reverse is not true. � **Correlation Coefficient**: normalized value of covariance

The correlation always lies between -1 and +1.

12-8

-- page 8 --

## Mean and Variance of Sums Mean and Variance of Sums

� If are *k* random variables and if are *k* arbitrary constants (called weights), then:

� For independent variables:

12-9

-- page 9 --

## Quantiles Quantiles, Median, and Mode, Median, and Mode

� **Quantile**: The *x* value at which the CDF takes a value α is called the α-quantile or 100α-percentile. It is denoted by x : α

� **Median**: The 50-percentile or (0.5-quantile) of a random variable is called its median. � **Mode**: The most likely value, that is, *x<sub>i</sub>* that has the highest probability *p<sub>i</sub>*, or the *x* at which pdf is maximum, is called mode of *x*.

1.00
0.75
f(x) F(x) 0.50

0.25
0.00
*x* *x* 12-10

-- page 10 --

## Normal Distribution Normal Distribution

� **Normal Distribution**: The sum of a large number of independent observations from any distribution has a normal distribution.

� A normal variate is denoted at N(μ,σ). � **Unit Normal**: A normal distribution with zero mean and unit variance. Also called **standard normal** **distribution** and is denoted as N(0,1).

12-11

-- page 11 --

## Normal Normal Quantiles Quantiles

� An α-quantile of a unit normal variate z∼ N(0,1) is denoted by z. If a random variable *x* has a N(μ, σ) α distribution, then (*x*-μ)/σ has a N(0,1) distribution.

or

12-12

-- page 12 --

## Why Normal? Why Normal?

� There are two main reasons for the popularity of the normal distribution:

***1. The sum of n independent normal variates is a normal*** ***variate***. If, then *x*=∑ <sup>n</sup> *a x* has a normal distribution with
i=1 i <sub>i</sub> mean μ=∑ <sup>n</sup> a μ and variance σ =∑ <sup>n</sup> a²σ. i=1 i i i=1 <sub>i</sub> <sub>i</sub>

***2. The sum of a large number of independent observations from any distribution tends to have a normal distribution.*** This result, which is called **central limit theorem**, is true for observations from all distributions => Experimental errors caused by many factors are normal.
12-13

-- page 13 --

## Summarizing Data by a Single Number Summarizing Data by a Single Number

� **Indices of central tendencies**: Mean, Median, Mode � **Sample Mean** is obtained by taking the sum of all observations and dividing this sum by the number of observations in the sample. � **Sample Median** is obtained by sorting the observations in an increasing order and taking the observation that is in the middle of the series. If the number of observations is even, the mean of the middle two values is used as a median. � **Sample Mode** is obtained by plotting a histogram and specifying the midpoint of the bucket where the histogram peaks. For categorical variables, mode is given by the category that occurs most frequently. � Mean and median always exist and are unique. Mode, on the other hand, may not exist.

12-14

-- page 14 --

## Mean, Median, and Mode: Relationships Mean, Median, and Mode: Relationships

12-15

-- page 15 --

## Selecting Mean, Median, and Mode Selecting Mean, Median, and Mode

12-16

-- page 16 --

## Indices of Central Tendencies: Examples Indices of Central Tendencies: Examples

� Most used resource in a system: Resources are categorical and hence mode must be used. � Interarrival time: Total time is of interest and so mean is the proper choice. � Load on a Computer: Median is preferable due to a highly skewed distribution. � Average Configuration: Medians of number devices, memory sizes, number of processors are generally used to specify the configuration due to the skewness of the distribution.

12-17

-- page 17 --

## Common Misuses of Means Common Misuses of Means

� ***Using mean of significantly different values***: (10+1000)/2 = 505 � ***Using mean without regard to the skewness of distribution***.

12-18

-- page 18 --

## Misuses of Means (cont) Misuses of Means (cont)

� ***Multiplying means to get the mean of a product***

� Example: On a timesharing system, Average number of users is 23 Average number of sub-processes per user is 2 What is the average number of sub-processes? Is it 46? No! The number of sub-processes a user spawns depends upon how much load there is on the system. � ***Taking a mean of a ratio with different bases***. Already discussed in Chapter 11 on ratio games and is discussed further later

12-19

-- page 19 --

## Geometric Mean Geometric Mean

� Geometric mean is used if the product of the observations is a quantity of interest.

12-20

-- page 20 --

## Geometric Mean: Example Geometric Mean: Example

� The performance improvements in 7 layers:

12-21

-- page 21 --

## Examples of Multiplicative Metrics Examples of Multiplicative Metrics

� Cache hit ratios over several levels of caches � Cache miss ratios � Percentage performance improvement between successive versions � Average error rate per hop on a multi-hop path in a network.

12-22

-- page 22 --

## Geometric Mean of Ratios Geometric Mean of Ratios

� The geometric mean of a ratio is the ratio of the geometric means of the numerator and denominator => the choice of the base does not change the conclusion. � It is because of this property that sometimes geometric mean is recommended for ratios. � However, if the geometric mean of the numerator or denominator do not have any physical meaning, the geometric mean of their ratio is meaningless as well.

12-23

-- page 23 --

## Harmonic Mean Harmonic Mean

� Used whenever an arithmetic mean can be justified for 1/*x<sub>i</sub>*

E.g., Elapsed time of a benchmark on a processor
� In the *i<sup>th</sup>* repetition, the benchmark takes *t<sub>i</sub>* seconds. Now suppose the benchmark has *m* million instructions, MIPS *x<sub>i</sub>* computed from the *i<sup>th</sup>* repetition is:

� *t<sub>i</sub>*'s should be summarized using arithmetic mean since the sum of t_i has a physical meaning => *x<sub>i</sub>*'s should be summarized using harmonic mean since the sum of 1/x 's has a physical meaning. i

12-24

-- page 24 --

## Harmonic Mean (Cont) Harmonic Mean (Cont)

� The average MIPS rate for the processor is:

� However, if *x 's* represent the MIPS rate for *n* different *i* benchmarks so that *i<sup>th</sup>* benchmark has *m<sub>i</sub>* million instructions, then harmonic mean of *n* ratios *m<sub>i</sub>*/*t<sub>i</sub>* cannot be used since the sum of the *t<sub>i</sub>*/*m<sub>i</sub>* does not have any physical meaning. � Instead, as shown later, the quantity ∑ m /∑ t is a preferred i i average MIPS rate.

12-25

|�||Weighted Harmonic Mean Weighted Harmonic Mean The weighted harmonic mean is defined as follows:|
|---|---|---|
|where,|w<sub>i</sub>|'s are weights which add up to one:|
|� �|All weights equal => Harmonic, I.e., of the benchmark:|w<sub>i</sub>=1/ n. In case of MIPS rate, if the weights are proportional to the size|
|�|Weighted harmonic mean would be:|©2010 Raj Jain www.rajjain.com 12-26|

-- page 25 --

## Mean of A Ratio Mean of A Ratio

#### 1. If the sum of numerators and the sum of denominators,

#### both have a physical meaning, the average of the ratio is the

***ratio of the averages***. For example, if *x =a /b*, the average ratio is given by: *i i* <sub>i</sub>

12-27

-- page 27 --

## Mean of a Ratio: Example Mean of a Ratio: Example

� CPU utilization

12-28

-- page 28 --

## Example (Cont) Example (Cont)

� Ratios cannot always be summarized by a geometric mean. � A geometric mean of utilizations is useless.

12-29

-- page 29 --

## Mean of a Ratio: Special Cases Mean of a Ratio: Special Cases

a. ***If the denominator is a constant and the sum of numerator*** ***has a physical meaning, the arithmetic mean of the ratios*** ***can be used***. That is, if *b =b* for all *i*'s, then:
*i*

� Example: mean resource utilization.

12-30

-- page 30 --

## Mean of Ratio (Cont) Mean of Ratio (Cont)

#### b. If the sum of the denominators has a physical meaning and

***the numerators are constant then a harmonic mean of the ratio should be used to summarize them.***

That is, if *a =a* for all *i*'s, then: *i*

#### Example: MIPS using the same benchmark

12-31

-- page 31 --

## Mean of Ratios (Cont) Mean of Ratios (Cont)

#### 2. If the numerator and the denominator are expected to follow

#### a multiplicative property such that a =c b, where c is i i

#### approximately a constant that is being estimated, then c can

***be estimated by the geometric mean of a /b***. ***i*** <sub>i</sub> � Example: Program Optimizer: � Where, *b<sub>i</sub>* and *a<sub>i</sub>* are the sizes before and after the program optimization and *c* is the effect of the optimization which is expected to be independent of the code size.

or

� = arithmetic mean of => *c* geometric mean of *b /a* *i* <sub>i</sub>

12-32

-- page 32 --

## Program Optimizer Static Size Data Program Optimizer Static Size Data

12-33

-- page 33 --

## Summarizing Variability Summarizing Variability

� “*Then there is the man who drowned crossing a* *stream with an average depth of six inches*.”

- W. I. E. Gates
12-34

-- page 34 --

## Indices of Dispersion Indices of Dispersion

1. Range: Minimum and maximum of the values observed
2. Variance or standard deviation
3. 10- and 90- percentiles
4. Semi inter-quantile range
5. Mean absolute deviation
12-35

-- page 35 --

## Range Range

� Range = Max-Min � Larger range => higher variability � In most cases, range is not very useful. � The minimum often comes out to be zero and the maximum comes out to be an ``outlier'' far from typical values. � Unless the variable is bounded, the maximum goes on increasing with the number of observations, the minimum goes on decreasing with the number of observations, and there is no ``stable'' point that gives a good indication of the actual range. � Range is useful if, and only if, there is a reason to believe that the variable is bounded.

12-36

-- page 36 --

## Variance Variance

� The divisor for *s²* is *n-1* and not *n*. � This is because only *n-1* of the *n* differences are independent. � Given *n-1* differences, *n<sup>th</sup>* difference can be computed since the sum of all *n* differences must be zero. � The number of independent terms in a sum is also called its **degrees of freedom**.

12-37

-- page 37 --

## Variance (Cont) Variance (Cont)

� Variance is expressed in units which are square of the units of the observations. => It is preferable to use standard deviation. � Ratio of standard deviation to the mean, or the **coefficient of variation** (COV), is even better because it takes the scale of measurement (unit of measurement) out of variability consideration.

12-38

-- page 38 --

## Percentiles Percentiles

� Specifying the 5-percentile and the 95-percentile of a variable has the same impact as specifying its minimum and maximum. � It can be done for any variable, even for variables without bounds. � When expressed as a fraction between 0 and 1 (instead of a percent), the percentiles are also called **quantiles**. => 0.9-quantile is the same as 90-percentile. � **Fractile**= quantile. � The percentiles at multiples of 10% are called **deciles**. Thus, the first decile is 10-percentile, the second decile is 20- percentile, and so on.

12-39

-- page 39 --

## Quartiles Quartiles

� **Quartiles** divide the data into four parts at 25%, 50%, and 75%. => 25% of the observations are less than or equal to the first quartile *Q₁*, 50% of the observations are less than or equal to the second quartile *Q₂*, and 75% are less than the third quartile *Q₃*. � Notice that the second quartile *Q₂* is also the median. � The α-quantiles can be estimated by sorting the observations and taking the [(n-1)α+1]th element in the ordered set. Here, [.] is used to denote rounding to the nearest integer. � For quantities exactly half way between two integers use the lower integer.

12-40

-- page 40 --

## Semi Inter Semi Inter--Quartile Range Quartile Range

� **Inter-quartile range** = Q_3- Q_1 � **Semi inter-quartile range** (SIQR)

12-41

-- page 41 --

## Mean Absolute Deviation Mean Absolute Deviation

� No multiplication or square root is required

12-42

-- page 42 --

## Comparison of Variation Measures Comparison of Variation Measures

� Range is affected considerably by outliers. � Sample variance is also affected by outliers but the affect is less � Mean absolute deviation is next in resistance to outliers. � Semi inter-quantile range is very resistant to outliers. � If the distribution is highly skewed, outliers are highly likely and SIQR is preferred over standard deviation � In general, SIQR is used as an index of dispersion whenever median is used as an index of central tendency. � For qualitative (categorical) data, the dispersion can be specified by giving the number of most frequent categories that comprise the given percentile, for instance, top 90%.

12-43

-- page 43 --

## Measures of Variation: Example Measures of Variation: Example

In an experiment, which was repeated 32 times, the measured CPU time was found to be {3.1, 4.2, 2.8, 5.1, 2.8, 4.4, 5.6, 3.9,

3.9, 2.7, 4.1, 3.6, 3.1, 4.5, 3.8, 2.9, 3.4, 3.3, 2.8, 4.5, 4.9, 5.3,
1.9, 3.7, 3.2, 4.1, 5.1, 3.2, 3.9, 4.8, 5.9, 4.2}.
� The sorted set is {1.9, 2.7, 2.8, 2.8, 2.8, 2.9, 3.1, 3.1, 3.2, 3.2,

3.3, 3.4, 3.6, 3.7, 3.8, 3.9, 3.9, 3.9, 4.1, 4.1, 4.2, 4.2, 4.4, 4.5,
4.5, 4.8, 4.9, 5.1, 5.1, 5.3, 5.6, 5.9}.
� 10-percentile = [ 1+(31)(0.10) = 4th element = 2.8 � 90-percentile = [ 1+(31)(0.90)] = 29th element = 5.1 � First quartile *Q₁* = [1+(31)(0.25)] = 9th element = 3.2 � Median *Q₂* = [ 1+(31)(0.50)] = 16th element = 3.9 � Third quartile *Q₁* = [ 1+(31)(0.75)] = 24th element = 4.5 �

12-44

-- page 44 --

## Selecting the Index of Dispersion Selecting the Index of Dispersion

12-45

-- page 45 --

## Selecting the Index of Dispersion (Cont) Selecting the Index of Dispersion (Cont)

� The decision rules given above are not hard and fast. � Network designed for average traffic is grossly under-designed. The network load is highly skewed => Networks are designed to carry 95 to 99-percentile of the observed load levels =>Dispersion of the load should be specified via range or percentiles. � Power supplies are similarly designed to sustain peak demand rather than average demand. � Finding a percentile requires several passes through the data, and therefore, the observations have to be stored. � Heuristic algorithms, e.g., *P²* allows dynamic calculation of percentiles as the observations are generated. � See Box 12.1 in the book for a summary of formulas for various indices of central tendencies and dispersion 12-46

-- page 46 --

## Determining Distribution of Data Determining Distribution of Data

� The simplest way to determine the distribution is to plot a histogram � Count observations that fall into each cell or bucket � The key problem is determining the cell size. � Small cells =>large variation in the number of observations per cell � Large cells => details of the distribution are completely lost. � It is possible to reach very different conclusions about the distribution shape � One guideline: if any cell has less than five observations, the cell size should be increased or a variable cell histogram should be used.

12-47

-- page 47 --

## Quantile Quantile--Quantile Quantile plots plots

*y* is the observed *q*th quantile

|�|<sub>(i)</sub>|<sub>i</sub>|
|---|---|---|
||<sub>i</sub>|<sub>i</sub>|
|�|i||
|�||<sub>i</sub>|

*x* = theoretical *q*th quantile *(x, y<sub>(i)</sub>)* plot should be a straight line To determine the *q*th quantile *x<sub>i</sub>*, need to invert the cumulative distribution function.

� or

� Table 28.1 lists the inverse of CDF for a number of distributions.

12-48

-- page 48 --

## Quantile Quantile--Quantile Quantile plots (Cont) plots (Cont)

� Approximation for normal distribution N(0,1)

� For *N(*μ*,* σ*)*, the *x<sub>i</sub>* values computed above are scaled to μ+σ *x<sub>i</sub>* before plotting.

12-49

-- page 49 --

## Quantile Quantile--Quantile Quantile Plots: Example Plots: Example

� The difference between the values measured on a system and those predicted by a model is called modeling error. The modeling error for eight predictions of a model were found to be -0.04, -0.19, 0.14, -0.09, -0.14, 0.19, 0.04, and 0.09.

12-50

-- page 50 --

## Quantile Quantile--Quantile Quantile Plot: Example (Cont) Plot: Example (Cont)

12-51

-- page 51 --

## Interpretation of Interpretation of Quantile Quantile--Quantile Quantile Data Data

12-52

-- page 52 --

## Summary Summary

� Sum of a large number of random variates is normally distributed. � Indices of Central Tendencies: Mean, Median, Mode, Arithmetic, Geometric, Harmonic means � Indices of Dispersion: Range, Variance, percentiles, Quartiles, SIQR � Determining Distribution of Data: Quantile-Quantile plots

12-53

-- page 53 --

## Homework Homework

� Read chapter 12 � Submit answers to Exercises 12.7 and 12.15

12-54

-- page 54 --

## Exercise 12.7 Exercise 12.7

� The execution times of queries on a database is normally distributed with a mean of 5 seconds and a standard deviation of 1 second. Determine the following:

a. What is the probability of the execution time being more than 8 seconds.
b. What is the probability of the execution time being less than 6 seconds.
c. What percent of responses will take between 4 and 7 seconds?
d. What is the 95-percentile execution time?
12-61

-- page 55 --

## Exercise 12.15 Exercise 12.15

� Plot a normal quantile-quantile plot for the following sample of errors:

� Are the errors normally distributed?

12-69

-- page 56 --
