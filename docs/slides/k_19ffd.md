# 22<sup>k</sup><sup>k--pp</sup> Fractional Fractional Factorial Designs Factorial Designs

©2010 Raj Jain www.rajjain.com 19-1

-- page 1 --

## Overview Overview

� 2<sup>k-p</sup> Fractional Factorial Designs � Sign Table for a 2<sup>k-p</sup> Design � Confounding � Other Fractional Factorial Designs � Algebra of Confounding � Design Resolution

19-2

-- page 2 --

## 22<sup>k</sup><sup>k--pp</sup> Fractional Factorial Designs Fractional Factorial Designs

� Large number of factors ⇒ large number of experiments ⇒ full factorial design too expensive ⇒ Use a fractional factorial design � 2<sup>k-p</sup> design allows analyzing k factors with only 2<sup>k-p</sup> experiments. 2<sup>k-1</sup> design requires only half as many experiments 2<sup>k-2</sup> design requires only one quarter of the experiments

19-3

-- page 3 --

<sup>77--44</sup>

## Example: 2 Example: 2 Design Design

� Study 7 factors with only 8 experiments!

19-4

-- page 4 --

## Fractional Design Features Fractional Design Features

� Full factorial design is easy to analyze due to orthogonality of sign vectors. Fractional factorial designs also use orthogonal vectors. That is: ¾ The sum of each column is zero. ∑ x =0 ∀ j i <sub>ij</sub> *j*th variable, *i*th experiment. ¾ The sum of the products of any two columns is zero. ∑ x x =0 ∀ j≠ l i ij il ¾ The sum of the squares of each column is 2<sup>7-4</sup>, that is, 8. ∑ x = 8 ∀ j i <sub>ij</sub>

19-5

-- page 5 --

## Analysis of Fractional Factorial Designs Analysis of Fractional Factorial Designs

� **Model**:

� Effects can be computed using inner products.

19-6

-- page 6 --

## Example 19.1 Example 19.1

� Factors A through G explain 37.26%, 4.74%, 43.40%, 6.75%, 0%, 8.06%, and 0.03% of variation, respectively. ⇒ Use only factors C and A for further experimentation.

19-7

-- page 7 --

## Sign Table for a 2 Sign Table for a 2<sup>k</sup><sup>k--pp</sup> Design Design

Steps:

1. Prepare a sign table for a full factorial design with k-p factors.
2. Mark the first column I.
3. Mark the next k-p columns with the k-p factors.
4. Of the (2<sup>k-p</sup>-k-p-1) columns on the right, choose p columns and mark them with the p factors which were not chosen in step 1.
19-8

-- page 8 --

<sup>77--44</sup>

## Example: 2 Example: 2 Design Design

�

19-9

-- page 9 --

<sup>44--11</sup>

## Example: 2 Example: 2 Design Design

�

19-10

-- page 10 --

## Confounding Confounding

� **Confounding**: Only the combined influence of two or more effects can be computed.

19-11

-- page 11 --

## Confounding (Cont) Confounding (Cont)

� ⇒ Effects of D and ABC are confounded. Not a problem if q<sub>ABC</sub> is negligible. 19-12

-- page 12 --

## Confounding (Cont) Confounding (Cont)

� Confounding representation: *D=ABC* Other Confoundings:

� *I=ABCD* ⇒ confounding of ABCD with the mean.

19-13

-- page 13 --

## Other Fractional Factorial Designs Other Fractional Factorial Designs

� A fractional factorial design is not unique. 2<sup>p</sup> different designs.

� Confoundings:

Not as good as the previous design.

19-14

-- page 14 --

## Algebra of Confounding Algebra of Confounding

� Given just one confounding, it is possible to list all other confoundings. � Rules: ¾ *I* is treated as unity. ¾ Any term with a power of 2 is erased.

### Multiplying both sides by A:

Multiplying both sides by B, C, D, and AB:

19-15

-- page 15 --

## Algebra of Confounding (Cont) Algebra of Confounding (Cont)

and so on. � Generator polynomial: *I=ABCD* For the second design: *I=ABC.*

� In a 2<sup>k-p</sup> design, 2<sup>p</sup> effects are confounded together.

19-16

-- page 16 --

## Example 19.7 Example 19.7

� In the 2<sup>7-4</sup> design:

� Using products of all subsets:

19-17

-- page 17 --

## Example 19.7 (Cont) Example 19.7 (Cont)

� Other confoundings:

19-18

-- page 18 --

## Design Resolution Design Resolution

� Order of an effect = Number of terms Order of *ABCD* = 4, order of I = 0. � Order of a confounding = Sum of order of two terms

E.g., AB=CDE is of order 5.
� Resolution of a Design = Minimum of orders of confoundings � Notation: R<sub>III</sub> = Resolution-III = 2<sup>k-p</sup> III � Example 1: *I=ABCD* ⇒ R<sub>IV</sub> = Resolution-IV = 2<sup>4-1</sup> IV

19-19

-- page 19 --

## Design Resolution (Cont) Design Resolution (Cont)

� Example 2: *I = ABD* ⇒ R<sub>III</sub> design. � Example 3:

� This is a resolution-III design. � A design of higher resolution is considered a better design.

19-20

-- page 20 --

## Case Study 19.1: Latex vs. troff Case Study 19.1: Latex vs. troff

19-21

-- page 21 --

## Case Study 19.1 (Cont) Case Study 19.1 (Cont)

� Design: 2<sup>6-1</sup> with I=BCDEF

19-22

-- page 22 --

## Case Study 19.1: Conclusions Case Study 19.1: Conclusions

� Over 90% of the variation is due to: Bytes, Program, and Equations and a second order interaction. � Text file size were significantly different making it's effect more than that of the programs. � High percentage of variation explained by the ``program × Equation'' interaction ⇒ Choice of the text formatting program depends upon the number of equations in the text. troff not as good for equations.

19-23

-- page 23 --

## Case Study 19.1: Conclusions (Cont) Case Study 19.1: Conclusions (Cont)

� Low ``Program × Bytes'' interaction ⇒ Changing the file size affects both programs in a similar manner. � In next phase, reduce range of file sizes. Alternately, increase the number of levels of file sizes.

19-24

-- page 24 --

## Case Study 19.2: Scheduler Design Case Study 19.2: Scheduler Design

� Three classes of jobs: word processing, data processing, and background data processing.

� Design: 2<sup>5-1</sup> with *I=ABCDE*

19-25

-- page 25 --

## Measured Throughputs Measured Throughputs

19-26

-- page 26 --

## Effects and Variation Explained Effects and Variation Explained

19-27

-- page 27 --

## Case Study 19.2: Conclusions Case Study 19.2: Conclusions

� For word processing throughput (T<sub>W</sub>): A (Preemption), B (Time slice), and AB are important. � For interactive jobs: E (Fairness), A (preemption), BE, and B (time slice). � For background jobs: A (Preemption), AB, B (Time slice), E (Fairness). � May use different policies for different classes of workloads. � Factor C (queue assignment) or any of its interaction do not have any significant impact on the throughput. � Factor D (Requiring) is not effective. � Preemption (A) impacts all workloads significantly. � Time slice (B) impacts less than preemption. � Fairness (E) is important for interactive jobs and slightly important for background jobs. 19-28

-- page 28 --

## Summary Summary

� Fractional factorial designs allow a large number of variables to be analyzed with a small number of experiments � Many effects and interactions are confounded � The resolution of a design is the sum of the order of confounded effects � A design with higher resolution is considered better

19-29

-- page 29 --

## Exercise 19.1 Exercise 19.1

### Analyze the 2<sup>4-1</sup> design:

� Quantify all main effects. � Quantify percentages of variation explained. � Sort the variables in the order of decreasing importance. � List all confoundings. � Can you propose a better design with the same number of experiments. � What is the resolution of the design?

19-30

-- page 30 --

## Exercise 19.2 Exercise 19.2

Is it possible to have a 2<sup>4-1</sup><sub>III</sub> design? a 2<sup>4-1</sup><sub>II</sub> design? 2<sup>4-</sup> <sub>IV</sub> design? If yes, give an example.

19-31

-- page 31 --

## Homework Homework

� Updated Exercise 19.1 Analyze the 2<sup>4-1</sup> design:

� Quantify all main effects. � Quantify percentages of variation explained. � Sort the variables in the order of decreasing importance. � List all confoundings. � Can you propose a better design with the same number of experiments. � What is the resolution of the design? 19-32

-- page 32 --
