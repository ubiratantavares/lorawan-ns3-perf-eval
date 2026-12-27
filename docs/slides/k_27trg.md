

# **Testing RandomNumber Generators** 

©2010 Raj Jain www.rajjain.com 

27-1 



<!-- Start of picture text -->
Overview<br><!-- End of picture text -->



1. Chi-square test 

2. Kolmogorov-Smirnov Test 

3. Serial-correlation Test 

4. Two-level tests 

5. K-dimensional uniformity or k-distributivity 6. Serial Test 

7. Spectral Test 

©2010 Raj Jain www.rajjain.com 

27-2 



## **Testing Random-Number Generators** 

Goal: To ensure that the random number generator produces a random stream. 

- Plot histograms 

- Plot quantile-quantile plot 

- Use other _t_ ests 

- Passing a test is necessary but not sufficient 

� Pass ≠ Good 

Fail ⇒ Bad 

- New tests ⇒ Old generators fail the test 

- Tests can be adapted for other distributions 

©2010 Raj Jain www.rajjain.com 

27-3 



## **Chi-Square Test** 

� Most commonly used test 

- Can be used for any distribution 

- Prepare a histogram of the observed data 

� Compare observed frequencies with theoretical _k_ = Number of cells 

_oi_ = Observed frequency for _i_ th cell _ei_ = Expected frequency 



� _D_ =0 ⇒ Exact fit 

� _D_ has  a chi-square distribution with _k_ -1 degrees of freedom. ⇒ Compare D with χ<sup>2</sup> [1- α ; _k_ -1]<sup>Pass with confidenceαif</sup><sup>_D_is less</sup> 

©2010 Raj Jain www.rajjain.com 

27-4 

## **Example 27.1** 

1000 random numbers xn = (125xn�1 + 1) mod (212) with x0 = 10 = 1= 1 (0-e)2 Cell Obsrvd Exptd e 1 100 100.0 0.000 Xχ0.9;9] = 14.68 2 96 100.0 0.160 

with x0 = 10 = 1= 1 (0-e)2 Cell Obsrvd Exptd e 1 100 100.0 0.000 Xχ0.9;9] = 14.68 2 96 100.0 0.160 3 98 100.0 0.040 4 85 100.0 2.250 5 105 100.0 0.250 口 Observed difference 6 93 100.0 0.490 = 10.380 7 97 100.0 0.090 8 125 100.0 6.250 Observed is Less 9 107 100.0 0.490 ⇒ Accept IID U(0, 1) 10 94 100.0 0.360 Total 1000 1000.0 10.380 

©2010 Raj Jain www.rajjain.com 

27-5 



## **Chi-Square for Other Distributions** 

- Errors in cells with a small _ei_ affect the chi-square statistic more 

- Best when _ei_ 's are equal. 

- ⇒ Use an equi-probable histogram with variable cell sizes 

- Combine adjoining  cells so that the new cell probabilities are approximately equal. 

- The number of degrees of freedom should be reduced to _k-r_ -1 (in place of _k_ -1), where r is the number of parameters estimated from the sample. 

- Designed for discrete distributions and for large sample sizes only ⇒ Lower significance for finite sample sizes and continuous distributions 

- If less than 5 observations, combine neighboring cells 

©2010 Raj Jain www.rajjain.com 

27-6 

## **Kolmogorov-Smirnov Test** 

口 Developed by A. N. Kolmogorov and N. V. Smirnov 口 Designed for continuous distributions 

> 口 Difference between the observed CDF (cumulative distribution function) _F_ o( _x_ ) and the expected cdf _F_ e( _x_ ) should be small. 



<!-- Start of picture text -->
Expected<br>Observed<br>fxfr<br>F(z)<br><!-- End of picture text -->

x 

©2010 Raj Jain www.rajjain.com 

27-7 

## **Kolmogorov-Smirnov Test** 

_K_<sup>+</sup> = maximum observed deviation below the expected cdf _K_<sup>-</sup> = minimum observed deviation below the expected cdf 

K+ = √n X (F0(x) � Fe(x))max 

K� = √n X� (Fe(x) � F0(x))max _K_<sup>+</sup> < _K[1-_ α _;n_ ] and _K_<sup>-</sup> < _K[1-_ α _;n]_ ⇒ Pass at α level of significance. Don't use max/min _of Fe_ ( _x_ i)- _F_ o(xi) Use _F_ e( _x_ i+1)- _F_ o( _x_ i) for _K_<sup>-</sup> max j For _U_ (0, 1): _Fe(x)=x_ K+ = √n j n- xj 口 _F_ o( _x_ ) = _j_ / _n_ , max where x > _x_ 1 _, x_ 2 _, ..., xj-_ 1 K� = √n j xj n 



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

27-8 



## **Example 27.2** 

30 Random numbers using a seed of _x0_ =15: 



� The numbers are: 

14,  11,  2,  6,  18,  23,  7,  21,  1,  3,  9,  27,  19,  26,  16,  17,  20, 29,  25,  13,  8,  24,  10,  30,  28,  22,  4,  12,  5,  15. 

©2010 Raj Jain www.rajjain.com 

27-9 



## **Example 27.2 (Cont)** 

The normalized numbers obtained by dividing the sequence by 31 are: 

0.45161,  0.35484,  0.06452,  0.19355,  0.58065,  0.74194, 0.22581,  0.67742,  0.03226,  0.09677,  0.29032,  0.87097, 0.61290,  0.83871,  0.51613,  0.54839,  0.64516,  0.93548, 0.80645,  0.41935,  0.25806,  0.77419,  0.32258,  0.96774, 0.90323,  0.70968,  0.12903,  0.38710,  0.16129,  0.48387. 

©2010 Raj Jain www.rajjain.com 

27-10 

## **Example 27.2 (Cont)** 

_K[0.9;n_ ] value for _n_ = 30 and _a_ = 0.1 is 1.0424 

j-1 j xj jn xj xj n 1 0.03226 0.00108 0.03226 max 2 0.06452 0.00215 0.03118 K�=√nj(xj �<sup>j-1</sup> n 3 0.09677 0.00323 0.03011 = √30 × 0.03026 4 0.12903 0.00430 0.02903 = 0.1767 5 0.16129 0.00538 0.02796 max 6 0.19355 0.00645 0.02688 K� √nj n 7 0.22581 0.00753 0.02581 j� xj) = √30 × 0.03026 8 0.25806 0.00860 0.02473 = 0.1767 29 0.93548 0.03118 0.00215 Observed<Table 30 0.96774 0.03226 0.00108 ⇒ Pass Max 0.03226 0.03226 

©2010 Raj Jain www.rajjain.com 

27-11 



## **Chi-square vs. K-S Test** 

K-S test 

Small samples Continuous distributions Differences between observed and expected cumulative probabilities (CDFs) 

Uses each observation in the sample without any grouping ⇒makes a better use of the data Cell size is not a problem Exact 

Chi-Square Test Large Sample Discrete distributions 

Differences between observed and hypothesized probabilities (pdfs or pmfs). 

Groups observations into a small number of cells 

Cell sizes affect the conclusion but no firm guidelines Approximate 

©2010 Raj Jain www.rajjain.com 

27-12 

## **Serial-Correlation Test** 

Nonzero covariance ⇒ Dependence.   The inverse is not true _R_ k = Autocovariance at lag _k_ = Cov[ _x_ n, _x_ n+k] n�k 1 1 Rk = n � ki=1 口 For large _n_ , _R_ k is normally distributed with a mean of zero  and a  variance of 1/[144( _n_ - _k_ )] 

- 口 100(1- α )% confidence interval for the autocovariance is: Rk 干 z1�α/2/(12√n � k) 

- For _k_ ≥ 1 Check if CI includes zero 口 For _k_ = 0, _R_ 0= variance of the sequence  Expected to be  1/12 for IID _U_ (0,1) 

©2010 Raj Jain www.rajjain.com 

27-13 



**Example 27.3: Serial Correlation Test** xn = 75xn�1 mod (231 � 1) 

10,000 random numbers with _x0_ =1: Lag<sup>AutocovarianceSt. Dev.</sup> 90% Confidence Interval k Rk of Rk<sup>Lower Limit</sup> Upper Limit 1 -0.000038 0.000833 -0.001409 0.001333 2 -0.001017 0.000833 -0.002388 0.000354 3 -0.000489 0.000833 -0.001860 0.000882 4 -0.000033 0.000834 -0.001404 0.001339 5 -0.000531 0.000834 -0.001902 0.000840 6 -0.001277 0.000834 -0.002648 0.000095 7 -0.000385 0.000834 -0.001757 0.000986 8 -0.000207 0.000834 -0.001579 0.001164 9 0.001031 0.000834 -0.000340 0.002403 10 -0.000224 0.000834 -0.001595 0.001148 

©2010 Raj Jain www.rajjain.com 

27-14 



## **Example 27.3 (Cont)** 

- All confidence intervals include zero ⇒ All covariances are statistically insignificant at 90% confidence. 

©2010 Raj Jain www.rajjain.com 

27-15 



## **Two-Level Tests** 

- If the sample size is too small, the test results may apply locally, but not globally to the complete cycle. 

- Similarly, global test may not apply locally 

- Use two-level tests 

- ⇒ Use Chi-square test on _n_ samples of size _k_ each and then use a Chi-square test on the set of _n_ Chi-square statistics so obtained 

- ⇒ Chi-square on Chi-square test. 

- Similarly, _K-S_ on _K-S_ 

- Can also use this to find a ``nonrandom'' segment of an otherwise random sequence. 

©2010 Raj Jain www.rajjain.com 

27-16 

## **k-Distributivity** 

k-Dimensional Uniformity 

Chi-square ⇒ uniformity in one dimension 

- ⇒ Given two real numbers _a1_ and _b1_ between 0 and 1 such that _b1_ > _a1_ P(a1 ≤ un < b1) = b1 � a1 ∀b1 > a1 

- This is known as 1-distributivity property of _un_ . 

The 2-distributivity is a generalization of this property  in two dimensions: 

P(a1 ≤ un�1 < b1 and a2 ≤ un < b2) 

= (b1 � a1)(b2 � a2) 

For all choices of _a1, b1, a2, b2_ in [0, 1], _b1>a1_ and _b2>a2_ 

©2010 Raj Jain www.rajjain.com 

27-17 

## **k-Distributivity (Cont)** 

> 口 k-distributed if: 

P(a1 ≤ un < b1, . . . ,ak ≤ un+k�1 < bk) (b1 � a1) · (bk � ak) 口 For all choices of _ai_ , _bi_ in [0, 1], with _bi_ > _a_ i, _i_ =1, 2, ..., _k_ . 口 k-distributed sequence is always ( _k_ -1)-distributed. The inverse is not true. 

- 口 Two tests: 

1. Serial test 

2. Spectral test 

3. Visual test for 2-dimensions: Plot successive overlapping pairs of numbers 

©2010 Raj Jain www.rajjain.com 

27-18 



## **Example 27.4** 

- _T_ ausworthe sequence generated by: 



- The sequence is _k_ - distributed for _k_ up to d / _l_ e , that is, _k_ =1. 

- � In two dimensions: Successive overlapping pairs ( _xn_ , _xn_ +1) 



©2010 Raj Jain www.rajjain.com 

27-19 



## **Example 27.5** 

- Consider the polynomial: 



- Better 2-distributivity than Example 27.4 



©2010 Raj Jain www.rajjain.com 

27-20 



## **Serial Test** 

- Goal: To test for uniformity in two dimensions or higher. 

- In two dimensions, divide the space  between 0 and 1 into _K_<sup>2</sup> cells of equal area 



<!-- Start of picture text -->
xn  +1<br>xn<br><!-- End of picture text -->



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

27-21 



## **Serial Test (Cont)** 

- Given { _x1, x2,…, xn_ }, use _n_ /2 non-overlapping pairs ( _x1, x2_ ), ( _x3, x4_ ), … and count the points in each of the _K_<sup>2</sup> cells. 

- Expected= _n_ /(2 _K_<sup>2</sup> ) points in each cell. 

- Use chi-square test to find the deviation of the actual counts from the expected counts. 

- The degrees of  freedom in this case are _K_<sup>2</sup> -1. 

- For _k_ -dimensions: use _k_ -tuples of non-overlapping values. 

- _k_ -tuples must be non-overlapping. 

- Overlapping ⇒ number of points in the cells are not independent  chi-square test cannot be used 

- In visual check one can use overlapping  or non-overlapping. 

- In the spectral test overlapping tuples are used. 

- Given n numbers, there are _n_ -1 overlapping pairs, _n_ /2 nonoverlapping pairs. 

©2010 Raj Jain www.rajjain.com 

27-22 



## **Spectral Test** 

- Goal: To determine how densely the k-tuples { _x1, x2, …, xk_ }can fill up the _k_ -dimensional hyperspace. 

- The _k_ -tuples from an LCG fall on a finite number of parallel hyper-planes. 

- Successive pairs would lie on a finite number of lines 

- In three dimensions, successive triplets lie on a finite number of planes. 

©2010 Raj Jain www.rajjain.com 

27-23 



<!-- Start of picture text -->
Example 27.6: Spectral Test<br>xn = 3xn�1 mod 31<br>Plot of overlapping pairs<br>32 口 All points lie on three<br>straight lines.<br>■<br>xn 3xn-1<br>4<br>中<br>xn 3xn-1 � 31<br>二<br>ur 16 中 xn 3xn-1 � 62<br>中<br>B ■ 口 Or:<br>中 xn = 3xn�1 � 31k k = 0, 1, 2<br>00 16 32<br><!-- End of picture text -->



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

27-24 

## **Example 27.6 (Cont)** 

In three dimensions, the points ( _xn, xn-1, xn-2_ ) for the above generator would lie on five planes given by: xn = 2xn�1 + 3xn�2 � 31k k = 0, 1, . . . , 4 Obtained by adding the following  to equation xn�1 = 3xn�2 � 31k1 k1 = 0, 1, 2 Note that _k_ + _k_ 1 will be an integer between 0 and 4. 

©2010 Raj Jain www.rajjain.com 

27-25 



## **Spectral Test (More)** 

- Marsaglia (1968): Successive k-tuples obtained from an LCG fall on, at most, ( _k_ ! _m_ )<sup>1/</sup><sup>_k_</sup> parallel hyper-planes, where _m_ is the modulus used in the LCG. 

- Example: _m_ = 2<sup>32</sup> , fewer than 2,953 hyper-planes will contain all 3-tuples, fewer than 566 hyper-planes will  contain all 4- tuples, and fewer than 41 hyper-planes will contain all 10tuples. Thus, this is a weakness of LCGs. 

- Spectral Test:  Determine the max distance between adjacent hyper-planes. 

- Larger distance ⇒ worse generator 

- In some cases, it can be done  by complete enumeration 

©2010 Raj Jain www.rajjain.com 

27-26 

## **Example 27.7** 

Compare the following two generators: xn = 3xn�1 mod 31 xn = 13xn�1 mod 31 Using a seed of _x0_ =15, first generator: 14, 11, 2, 6, 18, 23, 7, 21, 1, 3, 9, 27, 19, 26, 16, 17, 20, 29, 25, 13, 8, 24, 10, 30, 28, 22, 4, 12, 5, 15, 14. Using the same seed in the second generator: 9, 24, 2, 26, 28, 23, 20, 12, 1, 13, 14, 27, 10, 6, 16, 22, 7, 29, 5, 3, 8, 11, 19, 30, 18, 17, 4, 21, 25, 15, 9. 

©2010 Raj Jain www.rajjain.com 

27-27 



## **Example 27.7 (Cont)** 

- Every number between 1 and 30 occurs once and only once 

- ⇒ Both sequences will pass the chi-square test for uniformity 

©2010 Raj Jain www.rajjain.com 

27-28 



## **Example 27.7 (Cont)** 

### � First Generator: 



©2010 Raj Jain www.rajjain.com 

27-29 

## **Example 27.7 (Cont)** 

口 Three straight lines of positive slope or ten lines of negative slope 

口 Since the distance between the lines of positive slope is more, consider only the lines with positive slope. xn 3xn-1 xn 3xn�1 � 31 xn 3xn�1 � 62 

Distance between two parallel lines y=ax+c1 and y=ax+c2 is given by |c2 � c1|/√1 + a2 口 The distance between the above lines is               or 9.80. 31/√10 

©2010 Raj Jain www.rajjain.com 

27-30 



## **Example 27.7 (Cont)** 

� Second Generator: 



©2010 Raj Jain www.rajjain.com 

27-31 

## **Example 27.7 (Cont)** 

- 口 All points fall on seven straight lines of positive slope or six straight lines of negative slope. 

- 口 Considering lines with negative slopes: 5 

- xn 31 k = 0, 1, .. . , 5 -2<sup>xn�1 + k</sup> 2 

- 口 The distance between lines is:                                  or 5.76. (31/2)/√(1+(5/2)2) 

- 口 The second generator has a smaller maximum distance and, hence, the second generator has a better 2-distributivity. 

- 口 The set with a larger distance may **not** always be the set with fewer lines. 

©2010 Raj Jain www.rajjain.com 

27-32 



## **Example 27.7 (Cont)** 

- Either overlapping or non-overlapping _k_ -tuples can be used. 

   - With  overlapping _k_ -tuples, we have k times as many points, which makes the graph visually more complete.The number of hyper-planes and the distance between them are the same with either choice. 

- With serial test, only non-overlapping _k_ -tuples should be used. 

- � For generators with a large _m_ and for higher dimensions, finding the maximum distance becomes quite complex. See Knuth (1981) 

©2010 Raj Jain www.rajjain.com 

27-33 



## **Summary** 



1. Chi-square test is a one-dimensional test Designed for discrete distributions and large sample sizes 

2. K-S test is designed for continuous variables 

3. Serial correlation test for independence 

4. Two level tests find local non-uniformity 5. k-dimensional uniformity = k-distributivity tested by spectral test or serial test 

©2010 Raj Jain www.rajjain.com 

27-34 



## **Homework** 

� Submit detailed answer to Exercise 27.3. Print 10,000<sup>th</sup> number also. 

©2010 Raj Jain www.rajjain.com 

27-35 



## **Exercise 27.1** 

Generate 10,000 numbers using a seed of _x0_ =1 in the following generator: xn = 7 xn�1 mod (231 � 1) 

Classify the numbers into ten equal size cells and test for uniformity using the chi-square test at 90% confidence. 

©2010 Raj Jain www.rajjain.com 

27-36 



## **Exercise 27.2** 

Generate 15 numbers using a seed of _x0_ =1 in the following generator: xn = (5xn�1 + 1) mod 16 

Perform a _K-S_ test and check whether the sequence passes the test at a 95%  confidence level. 

©2010 Raj Jain www.rajjain.com 

27-37 



## **Exercise 27.3** 

Generate 10,000 numbers using a seed of x0=1 in the following LCG: xn = 48271xn�1 mod (231 � 1) 

Perform the serial correlation  test of randomness at 90% confidence and report the result. 

©2010 Raj Jain www.rajjain.com 

27-38 



**Exercise 27.4** Using the spectral test, compare the following two generators xn = 7xn�1 mod 13 xn = 11xn�1 mod 13 

Which generator has a better 2-distributivity? 

©2010 Raj Jain www.rajjain.com 

27-39 

