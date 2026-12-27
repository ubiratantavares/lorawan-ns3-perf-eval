

# **One Factor Experiments** 

©2010 Raj Jain www.rajjain.com 

20-1 



<!-- Start of picture text -->
Overview<br><!-- End of picture text -->



� Computation of Effects � Estimating Experimental Errors � Allocation of Variation 

� ANOVA Table and F-Test � Visual Diagnostic Tests 

� Confidence Intervals For Effects 

� Unequal Sample Sizes 

©2010 Raj Jain www.rajjain.com 

20-2 

## **One Factor Experiments** 

口 Used to compare alternatives of a single categorical variable. fi( + fp + n = f For example, several processors, several caching schemes r Number of replications ith response with jth alternative Yij μ mean response Effect of alternative j αj eij Error term 

∑aj =0 

©2010 Raj Jain www.rajjain.com 

20-3 





<!-- Start of picture text -->
Computation of Effects<br>r a a r a<br>二<br>eij<br>∑∑Yij<br>ar�+ r∑aj +∑∑<br>i=1 j=1 j=1 i=1 j=1<br>0+0+rp<br>r a<br>1∑∑yij = y..<br>μ =ar i=1 j=1<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

20-4 



## **Computation of Effects (Cont)** 



<!-- Start of picture text -->
1-r<br>y.j ∑yij<br>i=1<br>r<br>1-r∑(� + aj + eij)<br>i=1<br>r<br>一r<br>1 (r� + rαj + ∑eeij<br>i=1<br>� + αj + 0<br>αj = ¯.j � � = ¯. j � y..<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

20-5 

## **Example 20.1: Code Size Comparison** 

R V Z 144 101 130 120 144 180 176 211 141 288 288 374 144 72 302 

> 口 Entries in a row are unrelated. (Otherwise, need a two factor analysis.) 

©2010 Raj Jain www.rajjain.com 

20-6 



## **Example 20.1 Code Size (Cont)** 

R V Z 144 101 130 120 144 180 176 211 141 288 288 374 144 72 302 Col Sum Σy.1 =872 ∑Σ y.2 =816 Σ y.3 =1127 Σ y.. = 2815 Col Mean ¯.1 =174.4 ¯.2 =163.2 ¯.3 =225.4 μ=y..=187.7 Col Effect α1=¯.1-¯.. α2=¯.2-¯.. α3=¯.3-¯.. =-13.3 =-24.5 =37.7 

©2010 Raj Jain www.rajjain.com 

20-7 



## **Example 20.1: Interpretation** 

- Average processor requires 187.7 bytes of storage. 

- The effects of the processors  R, V, and Z are -13.3, -24.5, and 37.7, respectively.  That is, 

   - R requires 13.3 bytes less than an  average processor 

   - V requires 24.5 bytes less than  an average processor, and 

   - Z requires 37.7 bytes more than  an average processor. 

©2010 Raj Jain www.rajjain.com 

20-8 

## **Estimating Experimental Errors** 

> 口 Estimated response for _j_ th alternative: ¯j = � + αj 

> 口 Error: eij = yj � yj 

> 口 Sum of squared errors (SSE): 

r a SSE = ∑∑2 i=1 j=1 

©2010 Raj Jain www.rajjain.com 

20-9 



**Example 20.2** 144 101 130 187.7 187.7 187.7 120 144 180 187.7 187.7 187.7 176 211 141 187.7 187.7 187.7 288 288 374 187.7 187.7 187.7 144 72 302 187.7 187.7 187.7 -13.3 -24.5 37.7 -13.3 -24.5 37.7 十 -13.3 -24.5 37.7 -13.3 -24.5 37.7 -13.3 -24.5 37.7 -30.4 -62.2 -95.4 -54.4 -19.2 -45.4 十 1.6 47.8 -84.4 113.6 124.8 148.6 -30.4 -91.2 76.6 SSE (�30.4)2 + (�54.4)2 + · . . + (76.6)2 = 94365.20 

SSE 

©2010 Raj Jain www.rajjain.com 

20-10 



**Allocation of Variation** f?( + fp + n = f?h yij = �2 + αz + e j + 2�αj + 2�eij + 2αjeij ∑yj = ∑�²+∑az +∑ i,j i,j i,j i,j +Cross product terms SSY = SS0 + SSA + SSE a SS0 = ∑∑�² = ar�² i=1 j=1 

©2010 Raj Jain www.rajjain.com 

20-11 



<!-- Start of picture text -->
Allocation of Variation (Cont)<br>r a<br>SSA =<br>∑∑a<br>i=1 j=1<br>a<br>∑a2<br>j=1<br>Total variation of y (SST):<br>SST<br>∑(yi,j � y..)2<br>i,j<br>∑yj � ary?<br>i,j<br>SSY — SS0 = SSA + SSE<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

20-12 



**Example 20.3** SSY = 1442 + 1202 + · . . + 3022 = 633639 SS0 ar�² 3 × 5 × (187.7)2 = 528281.7 SSA = r∑α2 j 

5[(�13.3)2 + (�24.5)2 + (37.6)2] 10992.1 

SST SSY - SS0 633639.0 - 528281.7 = 105357.3 SSE SST -SSA 105357.3 - 10992.1 = 94365.2 

©2010 Raj Jain www.rajjain.com 

20-13 

## **Example 20.3 (Cont)** 

Percent variation explained by processors = 100 ×105357.3<sup>10992.13= 10.4%</sup> 89.6% of variation in code size is due to experimental  errors (programmer differences). Is 10.4% statistically significant? 

©2010 Raj Jain www.rajjain.com 

20-14 

## **Analysis of Variance (ANOVA)** 

口 Importance ≠ Significance 

> 口 Important ⇒ Explains a high percent of variation 

> 口 Significance ⇒ High contribution to the variation compared to that by errors. Degree of freedom 

= Number of independent values required to compute 

SSY SS0 SSA 十 SSE ar 1 十 (a-1) 十 a(r-1) 

Note that the degrees of freedom also add up. 

©2010 Raj Jain www.rajjain.com 

20-15 



## **F-Test** 

� Purpose: To check if SSA is _significantly_ greater than SSE. Errors are normally distributed ⇒ SSE and SSA have chisquare distributions. 

The ratio (SSA/ νΑ )/(SSE/ ν e)  has an F distribution. where ν A=a-1 = degrees of freedom for SSA ν e=a(r-1)  =  degrees of freedom for SSE 

Computed ratio > F[1- α ; ν A, ν e] ⇒ SSA is significantly higher than SSE. SSA/ ν A is called mean square of A or (MSA). Similary, MSE=SSE/ ν e 

©2010 Raj Jain www.rajjain.com 

20-16 



### **ANOVA Table for One Factor Experiments** 

Compo- Sum of %Variation DF Mean F- F- nent Squares Square Comp. Table y SSY=∑ ar SS0=ar�2 1 y.. SST=SSY-SS0 100 ar-1 y-y.. MSA A SSA = rΣ 100<sup>SSA</sup> a-1 MSA =<sup>SSA</sup> F SST MSE [1 � α; a � 1, a(r � 1)] SSE SSE e SSE=SST- SSA 100 SST a(r � 1)MSE<sup>二</sup> a(r�1) 



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

20-17 

## **Example 20.4: Code Size Comparison** 

CompoSum of %Variation DF Mean F- F- nent Squares Square Comp. Table 633639.00 y 528281.69 y.. 105357.31 100.0% 14 y-y.. A 10992.13 10.4% 2 5496.1 0.7 2.8 Errors 94365.20 89.6% 12 7863.8 se=√MSE = √7863.77= 88.68 

Computed F-value < F from Table  The variation in the code sizes  is mostly due to experimental errors and not because of any significant difference among the processors. 

©2010 Raj Jain www.rajjain.com 

20-18 



## **Visual Diagnostic Tests** 

##### **Assumptions** : 

1. Factors effects are additive. 

2. Errors are additive. 

3. Errors are independent of factor levels. 

4. Errors are normally distributed. 5. Errors have the same variance for all factor levels. **Tests** : 

- Residuals versus predicted response: No trend ⇒ Independence Scale of errors << Scale of response ⇒ Ignore visible trends. 

- Normal quantilte-quantile plot linear ⇒ Normality 

©2010 Raj Jain www.rajjain.com 

20-19 



## **Example 20.5** 



- Horizontal and vertical scales similar ⇒ Residuals are not small ⇒ Variation due to factors is small 

- compared to the unexplained variation 

- No visible trend in the spread 

� Q-Q plot is S-shaped ⇒ shorter tails than  normal. 

©2010 Raj Jain www.rajjain.com 

20-20 

## **Confidence Intervals For Effects** 

#### Estimates are random variables 



<!-- Start of picture text -->
Parameter Estimate Variance<br>S<br>2e/ar<br>μ y..<br>S2e(a � 1)/ar<br>αj ¯.j-¯..<br>S2e/r<br>�+αj y.j<br>a hj ¯.j<br>∑j=1 hjaj, Σj=1 hj=0 ∑j=1 s2 h2/r<br>∑<br>S2e<br>a(r�1)<br>Degrees of freedom for errors = a(r-1)<br>口<br>For the confidence intervals, use t values at a(r-1) degrees of<br>freedom.<br>Mean responses:  yj = � + αj<br>口<br>Contrasts  ∑ hj  α j: Use for  α 1- α 2<br>©2010 Raj Jain www.rajjain.com<br>20-21<br><!-- End of picture text -->



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->



**Example 20.6: Code Size Comparison** Error variance s2 94365.2 = 7863.8 12 Std Dev of errors √(Var. of errors) 88.7 Std Dev of � = se/√ar = 88.7/√15 = 22.9 Std Dev of αj = se√{(a � 1)/(ar)} 88.7√(2/15) = 32.4 

©2010 Raj Jain www.rajjain.com 

20-22 

## **Example 20.6 (Cont)** 

0 For 90% confidence, t[0.95; 12]= 1.782. 口 90% confidence intervals: 

μ 197.7 ≠ (1.782)(22.9) = (146.9, 228.5) α1 �13.3 干 (1.782)(32.4) = (�71.0, 44.4) α2 �24.5 干 (1.782)(32.4) = (�82.2, 33.2) α3 37.6 干 (1.782)(32.4) = (�20.0, 95.4) 

The code size  on an average processor is significantly different from zero. 

口 Processor effects are not significant. 

©2010 Raj Jain www.rajjain.com 

20-23 

**Example 20.6 (Cont)** Using h1=1, h2=-1, h3=0, ( ∑ hj=0): Mean α1 � α2 = ¯.1 � ¯.2 = 174.4 � 163.2 = 11.2 Std dev of α1 � α2 = se√(∑hz/r) 88.7√(2/5) = 56.1 90% CI for α1 � α2 11.2 干 (1.782)(56.1) (-88.7, 111.1) 

CI includes zero ⇒ one isn't superior to other. 

©2010 Raj Jain www.rajjain.com 

20-24 

## **Example 20.6 (Cont)** 

口 Similarly, 90% CI for α1 � α3 = (174.4 � 225.4) 干 (1.782)(56.1) = (�150.9, 48.9) 90% CI for α2 � α3 = (163.2 � 225.4) 干 (1.782)(56.1) = (�162.1, 37.7) 

Any one processor is not superior to another. 

©2010 Raj Jain www.rajjain.com 

20-25 

**Unequal Sample Sizes** Yij = � + αj + eij a ∑rjaj =0 j=1 

> 口 By definition: 

> 口 Here, rj is the number of observations at _j_ th level. N =total number of observations: a N =∑rj j=1 

©2010 Raj Jain www.rajjain.com 

20-26 



<!-- Start of picture text -->
Parameter Estimation<br>Parameter Estimate Variance<br>S<br>s2/N<br>μ y..<br>s<br>αj y.j-¯..<br>S<br>fx+n y.j /rj<br>Σhjαj,Σhj=0 hj y.j S2e<br>∑j=1 (h2/rj)<br>S<br>2e<br>∑e2j/{N �a}<br>Degrees of freedom for errors = N-a<br>©2010 Raj Jain www.rajjain.com<br>20-27<br><!-- End of picture text -->



## **Analysis of Variance** 

Compo- Sum of %Variation DF Mean F- F- nent Squares Square Comp. Table N y SSY=∑y2j SS0=N�2 1 y.. SST=SSY-SS0 100 N-1 y-y.. A a-1 MSA=<sup>SSA</sup> MSA SSA = Σj=1 rjα2<sup>100SSA</sup> SST a-1 MSE F[1-α;a-1,N-a] SSE SSE e SSE=SST- SSA 100 SST N-a MSE= N-a 



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

20-28 

## **Example 20.7: Code Size Comparison** 

R V Z 144 101 130 120 144 180 176 211 141 288 288 144 Column Sum 872 744 451 2067 Column Mean 174.40 186.00 150.33 172.25 Column effect 2.15 13.75 -21.92 

> 口 All means are obtained by dividing by the number of observations added. The column effects are 2.15, 13.75, and -21.92. 

©2010 Raj Jain www.rajjain.com 

20-29 



## **Example 20.6: Analysis of Variance** 

144 101 130 172.25 172.25 172.25 2.15 13.75 -21.92 120 144 180 172.25 172.25 172.25 2.15 13.75 -21.92 176 211 141 172.25 172.25 172.25 十 2.15 13.75 -21.92 288 288 172.25 172.25 2.15 13.75 144 172.25 2.15 -30.40 -85.00 -20.33 -54.40 -42.00 29.67 十 1.60 25.00 -9.33 113.60 102.00 -30.40 

©2010 Raj Jain www.rajjain.com 

20-30 

## **Example 20.6 ANOVA (Cont)** 

口 Sums of Squares: SSY ∑yj = 397375 SS0 Nμ² = 356040.75 SSA 5α2 + 4α2 +3α2 = 2220.38 SSE = (�30.40)2 + (�54.40)2 + · . . +(-9.33)2 = 39113.87 SST = SSSY - SS0 = 41334.25 

1 Degrees of Freedom: SSY SS0 SSA 十 SSE N 1 十 (a-1) 十 N-a 12 1 十 2 十 9 

©2010 Raj Jain www.rajjain.com 

20-31 

**Example 20.6 ANOVA Table** CompoSum of %Variation DF Mean F- F- nent Squares Square Comp. Table 397375.00 y 356040.75 y.. 41334.25 100.00% 11 y-y.. A 2220.38 5.37% 2 1110.19 0.26 3.01 Errors 39113.87 94.63% 9 4345.99 se=√MSE= √4345.99= 65.92 口 **Conclusion** : Variation due processors is insignificant as compared to that due to modeling errors. 



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->

20-32 

## **Example 20.6 Standard Dev. of Effects** 

口 Consider the effect of processor Z:  Since, α3 y.3 - y.. 1 1 二3<sup>(y13 + y23 + y33) -</sup> 12(y11 +y21 + · · · + y32 + y42 + y13 + y23 + y33) 1 1 4(y13 + y23 + y33) 12(y11 + y21 + · · + y32 + y42) 口 Error in α 3 = ∑ Errors in terms   on the right hand side: 1 1 eα3 (e13 + e23 + e33) (e11 + e21 + · · · + e32 + e42) 4 12 0 eij's are normally distributed ⇒ α 3 is normal with 1 1 Sα3<sup>2</sup> 42× 3s2<sup>2</sup> e 十122× 9s<sup>2</sup> = 1086.36 

©2010 Raj Jain www.rajjain.com 

20-33 



<!-- Start of picture text -->
Summary<br><!-- End of picture text -->

> 口 Model for One factor experiments: 

> 口 Computation of effects Yij = � + αj + eij ∑j=1aj = 0 

> 口 Allocation of variation, degrees of freedom ANOVA table Standard deviation of errors Confidence intervals for effects and contracts 

> 口 Model assumptions and visual tests 

©2010 Raj Jain www.rajjain.com 

20-34 



## **Exercise 20.1** 

For a single factor design, suppose we want to  write an expression for α j in terms of yij's: αj = a11jY11 + a12jY12 + . . · + arajYra 

What are the values of a..j's? From the above expression, the error in α j is seen to be: eαj = a11je11 + a12je12 + . . . + arajera 

Assuming errors eij are normally distributed with zero mean and variance σ e2, write an expression for variance  of e α j. Verify that your answer matches that in Table 20.5. 

©2010 Raj Jain www.rajjain.com 

20-35 



## **Homework** 

Analyze the following one factor experiment: 

R V Z 145 102 131 120 144 180 177 212 142 288 144 

1. Compute the effects 

2. Prepare ANOVA table 

3. Compute confidence intervals for effects and interpret 

4. Compute Confidence interval for α 1- α 3 

5. Show graphs for visual tests and interpret 

©2010 Raj Jain www.rajjain.com 

20-36 

