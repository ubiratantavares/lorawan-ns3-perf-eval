

# **General Full Factorial Designs With** **_k_ Factors** 

©2010 Raj Jain www.rajjain.com 

23-1 



## **Overview** 

� Model � Analysis of a General Design � Informal Methods � Observation Method � Ranking Method � Range Method 

©2010 Raj Jain www.rajjain.com 

23-2 

**General Full Factorial Designs With k Factors** Model: k factors ⇒ 2<sup>k</sup> -1 effects _k_ main effects k two factor interactions, 2 k three factor interactions, 3 

and so on. **Example** : 3 factors A, B, C: Yijkl+ +  +  +  + fg +  + n = +γABCijk + eijkl i = 1, . . . , a;  j = 1, . . . , b; k = 1, . . . , c; l = 1, . . . , r; 

©2010 Raj Jain www.rajjain.com 

23-3 

## **Model Parameters** 

Response in the lth replication with factors Yijkl A, B, and C at levels i, j, and k, respectively. Mean response μ αi Effect of factor A at level i βj Effect of factor B at level j ξk Effect of factor C at level k Interaction between A and B at levels i and j. YABij YABCijk Interaction between A, B, C at levels i, j, and k. and so on Analysis: Similar to that with two factors � = y.... αi = ¯i... � y..... The sums of squares, degrees of freedom, and F-test also extend  as expected. } 

©2010 Raj Jain www.rajjain.com 

23-4 

**Case Study 23.1: Paging Process** Factors and Levels for Page Swap Study Symbol Factor Levels 1 2 3 A Page Replacement Algorithm LRUV FIFO RAND D Deck Arrangement GROUP FREQY ALPHA P Problem Program Small Medium Large M Memory Pages 24P 20P 16P 

Total 81 experiments. 

©2010 Raj Jain www.rajjain.com 

23-5 

## **Case Study 23.1 (Cont)** 

###### 口 Total Number of Page Swaps 

|Algor- <br>|Prog-||GROU<br>|P<br>||FREQ<br>|Y||ALPH<br>|A<br>|
|---|---|---|---|---|---|---|---|---|---|---|
|ithm|ram|24P|20P|16P|24P|20P|16P|24P|20P|16P|
|LRUV|Small|32|48|538|52|244|998|59|536|1348<br>|
||Medium|53|81|1901|112|776|3621|121|1879|4639|
||Large|142|197|5689|262|2625|10012|980|5698|12880|
|FIFO|Small|49|67|789|79|390|1373|85|814|1693|
||Medium|100|134|3152|164|1255|4912|206|3394|5838|
||Large|233|350|9100|458|3688|13531|1633|10022|17117|
|RAND|Small|62|100|1103|111|480|1782|111|839|2190|
||Medium|96|245|2807|237|1502|6007|286|3092|7654|
||Large|265|2012|12429|517|4870|18602|1728|8834|23134|



口 

###### ymax/ymin = 23134/32 = 723 ⇒ log transformation 

©2010 Raj Jain www.rajjain.com 

23-6 

## **Case Study 23.1 (Cont)** 

> 口 Transformed Data For the Paging Study 

|Algor- <br>|Prog-<br>G<br>|ROUP<br>|F<br>|REQY<br>A<br>|LPHA<br>|
|---|---|---|---|---|---|
|ithm|ram<br>24P|20P 16P|24P|20P 16P 24P|20P 16P|
|LRUV|Small<br>1.51|1.68 2.73|1.72|2.39 3.00 1.77|2.73 3.13|
||Medium 1.72|1.91 3.28|2.05|2.89 3.56 2.08|3.27 3.67|
||Large<br>2.15 <br>|2.29 3.76|2.42|3.42 4.00 2.99|3.76 4.11|
|FIFO|Small<br>1.69 <br>|1.83 2.90 <br>|1.90 <br>|2.59 3.14 1.93 <br>|2.91 3.23<br>|
||Medium 2.00 <br>|2.13 3.50 <br>|2.21 <br>|3.10 3.69 2.31 <br>|3.53 3.77<br>|
||Large<br>2.37 <br><br>|2.54 3.96 <br>|2.66 <br>|3.57 4.13 3.21 <br>|4.00 4.23<br>|
|RAND|Small<br>1.79 <br>|2.00 3.04 <br>|2.05 <br>|2.68 3.25 2.05 <br>|2.92 3.34<br>|
||Medium 1.98 <br>|2.39 3.58 <br>|2.37 <br>|3.18 3.78 2.46 <br>|3.49 3.88<br>|
||Large<br>2.42|2.30 4.09|2.71|3.69 4.27 3.24|3.95 4.36|



©2010 Raj Jain www.rajjain.com 

23-7 

**Case Study 23.1 (Cont)** 口 Effects: α1 = y1... � y.... = 2.74 � 2.90 = �0.16 Main Effects Level Factor 1 2 3 A -0.16 0.02 0.14 D -0.36 0.07 0.29 P -0.47 -0.02 0.49 M -0.69 -0.01 0.70 

> 口 Also A Six two-factor interactions, Four three-factor interactions, and 

> A One four-factor interaction. 

©2010 Raj Jain www.rajjain.com 

23-8 



## **Case Study 23.1: ANOVA Table** 

|Compo-|Sum of <br>|%Variation|DF|Mean<br>|
|---|---|---|---|---|
|nent|Squares<br>|||Square|
|y|730.01<br>||81<br>||
|y<br>¯|681.21<br>||1<br>||
|y-....<br>|48.80<br>|100%<br>|80||
|Main Effects<br>|45.80<br>|93.85%|8<br>|5.7|
|A<br>|1.30<br>||2<br>||
|D<br>|6.10<br>||2<br>||
|P<br>|12.30<br>||2<br>||
|M<br>|26.20<br>||2<br>||
|First-order Interactions<br>|2.40<br>|4.91%|24<br>|0.1|
|AD<br>|0.07<br>||4||
|AP<br>|0.02<br>||4||
|AM<br>|0.03<br>||4||
|DP<br>|0.15||4||
|DM<br>|1.96<br>||4||
|PM<br>|0.14<br>||4<br>||
|Second-order Interactions<br>|0.48<br>|0.98%|32<br>|0.015|
|ADP<br>|0.05<br>||8<br>||
|ADM<br>|0.13<br>||8<br>||
|APM|0.04<br>||8||
|DPM<br>|0.26<br>||8||
|Third-order Interaction<br>(ADPM)|0.07|0.14%|16|0.004|



©2010 Raj Jain www.rajjain.com 

23-9 

**Case Study 23.1: Simplified model** Most interactions except DM are small. Yijkl = � + αi + βj + γk + δl + ξjl μ grand mean Effect of A αi βj Effect of D Where, Effect of P 1g Effect of M ξjl Interaction between D and M. 

©2010 Raj Jain www.rajjain.com 

23-10 

### **Case Study 23.1: Simplified Model (Cont)** 

Interactions Between Deck Arrangement and Memory Pages 



<!-- Start of picture text -->
M<br>1 2 3<br>D 1 0.11 -0.30 0.19<br>2 -0.05 0.09 -0.04<br>3 -0.06 0.21 -0.15<br><!-- End of picture text -->

©2010 Raj Jain www.rajjain.com 

23-11 

## **Case Study 23.1: Error Computation** 

|Algor- <br>|Prog-<br><br>|GROU<br>|P<br>|F<br>|REQY<br><br>||ALPHA<br>||
|---|---|---|---|---|---|---|---|---|
|ithm<br>|ram<br>24P <br><br>|20P<br>|16P<br>|24P <br>|20P<br>16P <br>|24P <br>|20P<br>|16P<br>|
|LRUV|Small<br>0.18 <br>|0.08 <br>|-0.07 <br>|0.11 <br>|-0.04 -0.02 <br>|-0.05 <br>|-0.04 <br>|0.01<br>|
||Medium -0.05|-0.13|0.04|0.01|0.02 0.10|-0.18|0.07|0.11|
||Large<br>-0.13 <br><br>|-0.26 <br>|0.01 <br>|-0.14 <br>|0.04 0.03 <br>|0.22 <br>|0.04 <br>|0.04<br>|
|FIFO|Small<br>0.17 <br>|0.04 <br>|0.09 <br>|0.11 <br>|-0.02 -0.07 <br>|-0.08 <br>|-0.04 <br>|-0.08<br>|
||Medium 0.05 <br>|-0.10 <br>|0.07 <br>|-0.02 <br>|0.04 0.05 <br>|-0.13 <br>|0.14 <br>|0.02<br>|
||Large<br>-0.10 <br><br>|-0.20 <br>|0.02 <br>|-0.00 <br>|0.00 -0.03 <br>|0.25 <br>|0.09 <br>|-0.02<br>|
|RAND|Small<br>0.16 <br>|0.09 <br>|-0.06 <br>|0.14 <br>|-0.05 -0.07 <br>|-0.08 <br>|-0.08 <br>|-0.08<br>|
||Medium -0.10 <br>|0.04 <br>|0.04 <br>|-0.02 <br>|0.00 0.01 <br>|-0.11 <br>|-0.02 <br>|-0.02<br>|
||Large<br>-0.17|0.44|0.04|-0.15|0.00 -0.01|0.16|-0.08|-0.01|



©2010 Raj Jain www.rajjain.com 

23-12 



## **Case Study 23.1: Visual Test** 



� Almost a straight line. � Outlier was verified. 

©2010 Raj Jain www.rajjain.com 

23-13 



**Case Study 23.1: Final Model** -0.16 -0.36 -0.47 -0.69 LPS = 2.90+ A +0.02 D +0.07 P -0.02 W -0.01 +0.14 +0.29 +0.49 +0.70 Replacement Algorithm 1. GROUP 1. Small 1. 24P Log (Pages 1. LRUV 2. FREQY 2. Medium 2. 20P Swapped) 2. FIFO 3. ALPHA 3. Large 3. 16P 3. RAND 

M -0.27 1.40 1.30 +D -0.60 0.80 -0.20 ±0.12 3.30 -2.20-1.10 



Standard Error = Stdv of sample mean = Stdv of Error 

©2010 Raj Jain www.rajjain.com 

23-14 



## **Observation Method** 

� To find the best combination. � Example: Scheduler Design 

� Three Classes of Jobs: 

- Word processing 

- Interactive data processing 

� Background data processing 

- Five Factors 2<sup>5-1</sup> design 

©2010 Raj Jain www.rajjain.com 

23-15 



## **Example 23.1: Measured Throughputs** 

|No.|A|B|C|D|E|Tw|TI|TB|
|---|---|---|---|---|---|---|---|---|
|1|-1|-1|-1|-1|1|15.0|25.0|15.2|
|2|1|-1|-1|-1|-1|11.0|41.0|3.0|
|3|-1|1|-1|-1|-1|25.0|36.0|21.0|
|4|1|1|-1|-1|1|10.0|15.7|8.6|
|5|-1|-1|1|-1|-1|14.0|63.9|7.5|
|6|1|-1|1|-1|1|10.0|13.2|7.5|
|7|-1|1|1|-1|1|28.0|36.3|20.2|
|8|1|1|1|-1|-1|11.0|23.0|3.0|
|9|-1|-1|-1|1|-1|14.0|66.1|6.4|
|10|1|-1|-1|1|1|10.0|9.1|8.4|
|11|-1|1|-1|1|1|27.0|34.6|15.7|
|12|1|1|-1|1|-1|11.0|23.0|3.0|
|13|-1|-1|1|1|1|14.0|26.0|12.0|
|14|1|-1|1|1|-1|11.0|38.0|2.0|
|15|-1|1|1|1|-1|25.0|35.0|17.2|
|16|1|1|1|1|1|11.0|22.0|2.0|



©2010 Raj Jain www.rajjain.com 

23-16 



## **Example 23.1: Conclusions** 

To get high throughput for word processing jobs,: 

1. There should not be any preemption (A=-1) 

2. The time slice should be large (B=1) 

3. The fairness should be on (E=1) 

4. The settings for queue assignment and re-queueing do not matter. 

©2010 Raj Jain www.rajjain.com 

23-17 

## **Ranking Method** 

###### 口 

##### Sort the experiments. 

|No.|A|B|C|D|E|Tw|TI|TB|
|---|---|---|---|---|---|---|---|---|
|7|-1|1|1|-1|1|28.0 <br>|36.3 <br>|20.2<br>|
|11|-1|1|-1|1|1|27.0|34.6|15.7|
|15|-1|1|1|1|-1|25.0|35.0|17.2|
|3|-1|1|-1|-1|-1|25.0|36.0|21.0|
|1|-1|-1|-1|-1|1 <br>|15.0 <br>|25.0 <br>|15.2<br>|
|5|-1|-1|1|-1|-1 <br>|14.0 <br>|63.9 <br>|7.5<br>|
|9|-1|-1|-1|1|-1|14.0|66.1|6.4|
|13|-1|-1|1|1|1 <br>|14.0 <br>|26.0 <br>|12.0<br>|
|2|1|-1|-1|-1|-1|11.0|41.0|3.0|
|8|1|1|1|-1|-1|11.0|23.0|3.0|
|12|1|1|-1|1|-1|11.0|23.0|3.0|
|14|1|-1|1|1|-1|11.0|38.0|2.0|
|16|1|1|1|1|1|11.0|22.0|2.0<br>|
|6|1|-1|1|-1|1|10.0 <br>|13.2<br>|7.5<br>|
|4<br>|1|1|-1|-1|1|10.0 <br>|15.7 <br>|8.6|
|10|1|-1|-1|1|1|10.0|9.1|8.4|



©2010 Raj Jain www.rajjain.com 

23-18 



## **Example 23.2: Conclusions** 

1. A=-1 (no preemption) is good for word processing jobs and also that A=1 is bad. 

2. B=1 (large time slice) is good for such jobs.  No strong negative comment can be made about B=-1. 

3. Given a choice C should be chosen at 1, that is, there should be two queues. 

4. The effect of E is not clear. 

5. If top rows chosen, then E=1 is a good choice. 

©2010 Raj Jain www.rajjain.com 

23-19 

## **Range Method** 

Range = Maximum-Minimum Factors with large range are important. Level Range of Factor 1 2 3 of Averages Replacement Algorithm<sup>205629863781</sup> 1725 Deck Arrangement 1584 2913 4326 2742 Problem Program 592 2047 6185 5593 Memory Size 305 20066512 6207 

Memory size is the most influential factor. 口 Problem program, deck arrangement, and replacement algorithm are next in order. 

©2010 Raj Jain www.rajjain.com 

23-20 



## **Summary** 



- A general k factor design can have k main effects, two factor interactions, three factor interactions, and so on. 

- Information Methods: 

   - Observation: Find the highest or lowest response 

   - � Ranking: Sort all responses 

   - Range: Largest - smallest average response 

©2010 Raj Jain www.rajjain.com 

23-21 



## **Exercise 23.1** 

Using the observation method on data of Table 23.8, find the factor levels that maximize the throughput for interactive jobs (TI). Repeat the problem for background jobs (TB). 

©2010 Raj Jain www.rajjain.com 

23-22 



**Exercise 23.2** Repeat Exercise 23.1 using ranking method. 

©2010 Raj Jain www.rajjain.com 

23-23 

## **Homework** 

#### Analyze the following results using observation and ranking methods. No. A B C D 日 T 

|No.|A|B|C D<br>日<br>T|
|---|---|---|---|
|1 <br>|-1 <br>|11|1 13.2<br>|
|23|<br> <sup>1</sup><br>|<br>|-1<br>4.0<br>|
||<br>-1 <br>|1<br>|-1 22.0<br><br>|
||1 <br>|1<br>|1<br>9.6<br>|
||11||6.5<br>|
||<br>||8.5|
|78|<br>11|<br>|21.2<br>|
|<br>|<br>|1<br>|-1<br>2.0<br><br>|
|9 <br>|-1 <br>|11|1 -1<br>7.4<br><br>|
|10 <br>|<br> 1<br>|<br>|1 1<br>7.4<br>|
|11 <br>|-1 <br>|1<br>|1 1 14.7<br><br>|
|12 <br>|1 <br>|1<br>|1 11<br>4.0<br>|
|13 <br>|-1 <br>|11|<br> 1<br>1<br>13.0<br><br>|
|14 <br>15 <br>|<br> 1<br> -1 <br>|<br> 1<br>|<br>111<br>1 11<br>3.0<br>1<br>18.2<br><br>|
|16|1|1|1 1<br>3.0|



©2010 Raj Jain www.rajjain.com 

23-24 

