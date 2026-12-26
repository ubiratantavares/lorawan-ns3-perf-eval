# Introduction to Introduction to Experimental Design Experimental Design

©2010 Raj Jain www.rajjain.com 16-1

-- page 1 --

## Overview Overview

� What is experimental design? � Terminology � Common mistakes � Sample designs

16-2

-- page 2 --

## Experimental Design and Analysis Experimental Design and Analysis

**How to**: � Design a proper set of experiments for measurement or simulation. � Develop a model that best describes the data obtained. � Estimate the contribution of each alternative to the performance. � Isolate the measurement errors. � Estimate confidence intervals for model parameters. � Check if the alternatives are significantly different. � Check if the model is adequate.

16-3

-- page 3 --

## Example Example

Personal workstation design

1. Processor: 68000, Z80, or 8086.
2. Memory size: 512K, 2M, or 8M bytes
3. Number of Disks: One, two, three, or four
4. Workload: Secretarial, managerial, or scientific.
5. User education: High school, college, or post- graduate level. Five **Factors** at 3x3x4x3x3 **levels**
16-4

-- page 4 --

## Cartoon Cartoon

16-5

-- page 5 --

## Terminology Terminology

� **Response Variable**: Outcome.

E.g., throughput, response time
� **Factors**: Variables that affect the response variable.

E.g., CPU type, memory size, number of disk drives, workload used, and user's educational level. Also called predictor variables or predictors.
� **Levels**: The values that a factor can assume, E.g., the CPU type has three levels: 68000, 8080, or Z80. # of disk drives has four levels. Also called **treatment**. � **Primary Factors**: The factors whose effects need to be quantified.

E.g., CPU type, memory size only, and number of disk drives.
16-6

-- page 6 --

## Terminology (Cont) Terminology (Cont)

� **Secondary Factors**: Factors whose impact need not be quantified.

E.g., the workloads.
� **Replication**: Repetition of all or some experiments. � **Design**: The number of experiments, the factor level and number of replications for each experiment.

E.g., Full Factorial Design with 5 replications: 3× 3 × 4 × 3 × 3 or 324 experiments, each repeated five times.
� **Experimental Unit**: Any entity that is used for experiments.

E.g., users. Generally, no interest in comparing the units.
� Goal-minimize the impact of variation among the units.

16-7

-- page 7 --

## Terminology (Cont) Terminology (Cont)

� **Interaction** ⇒ Effect of one factor depends upon the level of the other.

16-8

-- page 8 --

## Common Mistakes in Experimentation Common Mistakes in Experimentation

� The variation due to experimental error is ignored. � Important parameters are not controlled. � Effects of different factors are not isolated � Simple one-factor-at-a-time designs are used � Interactions are ignored � Too many experiments are conducted. Better: two phases.

16-9

-- page 9 --

## Types of Experimental Designs Types of Experimental Designs

� **Simple Designs**: Vary one factor at a time

¾ Not statistically efficient. ¾ Wrong conclusions if the factors have interaction. ¾ Not recommended. � **Full Factorial Design**: All combinations.

¾ Can find the effect of all factors. ¾ Too much time and money. ¾ May try 2<sup>k</sup> design first.

16-10

-- page 10 --

## Types of Experimental Designs (Cont) Types of Experimental Designs (Cont)

� Fractional Factorial Designs: Less than Full Factorial ¾ Save time and expense. ¾ Less information. ¾ May not get all interactions. ¾ Not a problem if negligible interactions

16-11

-- page 11 --

## A Sample Fractional Factorial Design A Sample Fractional Factorial Design

� Workstation Design: (3 CPUs)(3 Memory levels)(3 workloads)(3 ed levels) = 81 experiments

16-12

-- page 12 --

## Summary Summary

� Goal of proper experimental design is to get the maximum information with minimum number of experiments � Factors, levels, full-factorial designs

16-13

-- page 13 --

## Exercise 16.1 Exercise 16.1

The performance of a system being designed depends upon the following three factors: ¾ CPU type: 68000, 8086, 80286 ¾ Operating System type: CPM, MS-DOS, UNIX ¾ Disk drive type: A, B, C How many experiments are required to analyze the performance if:

a. There is significant interaction among factors.
b. There is no interaction among factors.
c. The interactions are small compared to main effects.
16-14

-- page 14 --
