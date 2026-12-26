# The Art of The Art of Data Presentation Data Presentation

©2010 Raj Jain www.rajjain.com 10-1

-- page 1 --

## Overview Overview

� Types of Variables � Guidelines for Preparing Good Charts � Common Mistakes in Preparing Charts � Pictorial Games � Special Charts for Computer Performance ¾ Gantt Charts ¾ Kiviat Graphs ¾ Schumacher Charts � Decision Maker’s Games

10-2

-- page 2 --

## Types of Variables Types of Variables

� Type of computer: Super computer, minicomputer, microcomputer � Type of Workload: Scientific, engineering, educational � Number of processors � Response time of system

10-3

-- page 3 --

## Guidelines for Preparing Good Charts Guidelines for Preparing Good Charts

� Require minimum effort from the reader Direct labeling vs. legend box

� Maximize Information: Words in place of symbols Cleary label the axes

10-4

-- page 4 --

## Guidelines (cont) Guidelines (cont)

� Minimize Ink: No grid lines, more details

� Use Commonly accepted practices: origin at (0,0) Independent variable (cause) along x axis, linear scales, increasing scales, equal divisions � Avoid ambiguity: Show coordinate axes, scale divisions, origin. Identify individual curves and bars. � See checklist in Box 10.1 10-5

-- page 5 --

## Common Mistakes in Preparing Charts Common Mistakes in Preparing Charts

� Presenting too many alternatives on a single chart Max 5 to 7 messages => Max 6 curves in a line charts, no more than 10 bars in a bar chart, max 8 components in a pie chart � Presenting many y variables on a single chart

10-6

-- page 6 --

## Common Mistakes in Charts (Cont) Common Mistakes in Charts (Cont)

� Using symbols in place of text

� Placing extraneous information on the chart: grid lines, granularity of the grid lines � Selecting scale ranges improperly: automatic selection by programs may not be appropriate 10-7

-- page 7 --

## Common Mistakes in Charts (Cont) Common Mistakes in Charts (Cont)

� Using a line chart in place of column chart: line => Continuity

MIPS

#### CPU Type

10-8

-- page 8 --

## Pictorial Games Pictorial Games

� Using non-zero origins to emphasize the difference Three quarter high-rule => height/width > 3/4

10-9

-- page 9 --

## Pictorial Games (Cont) Pictorial Games (Cont)

� Using double-whammy graph for dramatization Using related metrics

10-10

-- page 10 --

## Pictorial Games (Cont) Pictorial Games (Cont)

� Plotting random quantities without showing confidence intervals

10-11

-- page 11 --

## Pictorial Games (Cont) Pictorial Games (Cont)

� Pictograms scaled by height

Mine Yours Performance = 2 Performance = 1

10-12

-- page 12 --

## Pictorial Games (Cont) Pictorial Games (Cont)

� Using inappropriate cell size in histograms

Frequency Frequency

[0,2) [2,4) [4,6) [6,8) [8,10) [10,12) [0,6) [6,12) Response Time Response Time

10-13

-- page 13 --

## Pictorial Games (Cont) Pictorial Games (Cont)

� Using broken scales in column charts

Resp. Resp. Time Time

A BCDE F A BCDE F System System

10-14

-- page 14 --

### Special Charts for Computer Performance Special Charts for Computer Performance

� Gantt charts � Kiviat Graphs � Schumacher's charts

10-15

-- page 15 --

## Gantt Charts Gantt Charts

� Shows relative duration of a number of conditions

CPU

IO Channel <u>5 15</u> Network

0% 20% 40% 60% 80% 100% Utilization

10-16

-- page 16 --

## Example: Data for Gantt Chart Example: Data for Gantt Chart

10-17

-- page 17 --

## Draft of the Gantt Chart Draft of the Gantt Chart

10-18

-- page 18 --

## Final Gantt Chart Final Gantt Chart

10-19

-- page 19 --

## Kiviat Kiviat Graphs Graphs

� Radial chart with even number of metrics � HB and LB metrics alternate � Ideal shape: star CPU Busy CPU in CPU Only Supervisor State Busy CPU/Channel CPU in Overlap Problem State Channel only CPU Busy Wait Any Channel Busy 10-20

-- page 20 --

## Kiviat Kiviat Graph for a Balanced System Graph for a Balanced System

||CPU||
|---|---|---|
|CPU Only|Busy|CPU in|
|Busy||Supervisor State|

CPU/Channel CPU in Overlap Problem State

Channel only CPU Busy Any Channel Wait Busy � **Problem**: Inter-related metrics CPU busy = problem state + Supervisor state CPU wait = 100 – CPU busy Channel only – any channel –CPU/channel overlap CPU only = CPU busy – CPU/channel overlap 10-21

-- page 21 --

## Shapes of Shapes of Kiviat Kiviat Graphs Graphs

CPU Keel boat I/O Wedge I/O Arrow

10-22

-- page 22 --

## Merrill Merrill’’s Figure of Merit ( s Figure of Merit (FoM FoM))

� Performance = {x, x, x, …, x<sub>2n</sub>} Odd values are HB and even values are LB

� x<sub>2n+1</sub> is the same as x₁ � Average FOM = 50%

10-23

-- page 23 --

## Example: Example: FoM FoM

� System A:

10-24

-- page 24 --

## FoM FoM Example (Cont) Example (Cont)

� System B:

System B has a higher figure of merit and it is better.

10-25

-- page 25 --

## Figure of Merit: Known Problems Figure of Merit: Known Problems

� All axes are considered equal � Extreme values are assumed to be better � Utility is not a linear function of FoM � Two systems with the same FoM are not equally good. � System with slightly lower FoM may be better

10-26

-- page 26 --

## Kiviat Kiviat Graphs For Other Systems Graphs For Other Systems

� Networks:

Application Throughput Link Packets Overhead With Error

|Link||Implicit|
|---|---|---|
|Utilization|Duplicate Packets|Acks|

10-27

-- page 27 --

## Schumacher Charts Schumacher Charts

� Performance matrix are plotted in a tabular manner � Values are normalized with respect to long term means and standard deviations � Any observations that are beyond mean ± one standard deviation need to be explained � See Figure 10.25 in the book

10-28

-- page 28 --

## Performance Analysis Rat Holes Performance Analysis Rat Holes

#### Workload Metrics Configuration Details

10-29

-- page 29 --

## Reasons for not Accepting an Analysis Reasons for not Accepting an Analysis

� This needs more analysis. � You need a better understanding of the workload. � It improves performance only for long IOs/packets/jobs/files, and most of the IOs/packets/jobs/files are short. � It improves performance only for short IOs/packets/jobs/files, but who cares for the performance of short IOs/packets/jobs/files, its the long ones that impact the system. � It needs too much memory/CPU/bandwidth and memory/CPU/bandwidth isn't free. � It only saves us memory/CPU/bandwidth and memory/CPU/bandwidth is cheap. See Box 10.2 on page 162 of the book for a complete list

10-30

-- page 30 --

## Summary Summary

1. Qualitative/quantitative, ordered/unordered, discrete/continuous variables
2. Good charts should require minimum effort from the reader and provide maximum information with minimum ink
3. Use no more than 5-6 curves, select ranges properly, Three-quarter high rule
4. Gantt Charts show utilizations of various components
5. Kiviat Graphs show HB and LB metrics alternatively on a circular graph
6. Schumacher Charts show mean and standard deviations
7. Workload, metrics, configuration, and details can always be challenged. Should be carefully selected.
10-31

-- page 31 --

## Exercise 10.1 Exercise 10.1

What type of chart (line or bar) would you use to plot:

|a.|CPU usage for 12 months of the year|
|---|---|
|b.|CPU usage as a function of time in months|
|c.|Number of I/O's to three disk drives: A, B, and C|
|d.|Number of I/O's as a function of number of disk drives in|

a system

10-32

-- page 32 --

## Exercise 10.2 Exercise 10.2

� List the problems with the following charts

10-33

-- page 33 --

## Exercise 10.3 Exercise 10.3

� On a system consisting of 3 resources, called A, B, and C. The measured utilizations are shown in the following table. A zero in a column indicates that the resource is not utilized. Draw a Gantt chart showing utilization profiles.

10-34

-- page 34 --

## Exercise 10.4 Exercise 10.4

� The measured values of the eight performance metrics listed in Example 10.2 for a system are: 70%, 10%, 60%, 20%, 80%, 30%, 50%, and 20%. Draw the Kiviat graph and compute its figure of merit.

10-35

-- page 35 --

## Exercise 10.5 Exercise 10.5

� For a computer system of your choice, list a number of HB and LB metrics and draw a typical Kiviat graph using data values of your choice.

10-36

-- page 36 --

## Homework Homework

� Read Chapter 10 � Submit solutions to exercises 10.3 and 10.4 Approximate hand-drawn figures are sufficient

10-37

-- page 37 --
