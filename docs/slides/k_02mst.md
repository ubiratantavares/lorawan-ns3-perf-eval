# Common Mistakes and Common Mistakes and How to Avoid Them How to Avoid Them

©2010 Raj Jain www.rajjain.com 2-1

-- page 1 --

## Overview Overview

� Common Mistakes in Evaluation � Checklist for Avoiding Common Mistakes � A Systematic Approach to Performance Evaluation � Case Study: Remote Pipes vs RPC

2-2

-- page 2 --

## Common Mistakes in Evaluation Common Mistakes in Evaluation

|1.|No Goals||
|---|---|---|
||¾ ¾ ¾|No general purpose model Goals ⇒ Techniques, Metrics, Workload Not trivial|
|2.|Biased Goals ¾ ¾|``To show that OUR system is better than THEIRS'‘ Analysts = Jury|
|3.|Unsystematic Approach||
|4.|Analysis Without Understanding the Problem||
|5.|Incorrect Performance Metrics||
|6.|Unrepresentative Workload||
|7.|Wrong Evaluation Technique||

2-3

-- page 3 --

## Common Mistakes (Cont) Common Mistakes (Cont)

8. Overlook Important Parameters
9. Ignore Significant Factors
10. Inappropriate Experimental Design
11. Inappropriate Level of Detail
12. No Analysis
13. Erroneous Analysis
14. No Sensitivity Analysis
15. Ignoring Errors in Input
16. Improper Treatment of Outliers
17. Assuming No Change in the Future
18. Ignoring Variability
19. Too Complex Analysis
2-4

-- page 4 --

## Common Mistakes (Cont) Common Mistakes (Cont)

20. Improper Presentation of Results
21. Ignoring Social Aspects
22. Omitting Assumptions and Limitations
2-5

-- page 5 --

### Checklist for Avoiding Common Mistakes Checklist for Avoiding Common Mistakes

1. Is the system correctly defined and the goals clearly stated?
2. Are the goals stated in an unbiased manner?
3. Have all the steps of the analysis followed systematically?
4. Is the problem clearly understood before analyzing it?
5. Are the performance metrics relevant for this problem?
6. Is the workload correct for this problem?
7. Is the evaluation technique appropriate?
8. Is the list of parameters that affect performance complete?
9. Have all parameters that affect performance been chosen as factors to be varied?
2-6

-- page 6 --

## Checklist (Cont) Checklist (Cont)

10. Is the experimental design efficient in terms of time and results?
11. Is the level of detail proper?
12. Is the measured data presented with analysis and interpretation?
13. Is the analysis statistically correct?
14. Has the sensitivity analysis been done?
15. Would errors in the input cause an insignificant change in the results?
16. Have the outliers in the input or output been treated properly?
17. Have the future changes in the system and workload been modeled?
18. Has the variance of input been taken into account?
2-7

-- page 7 --

## Checklist (Cont) Checklist (Cont)

19. Has the variance of the results been analyzed?
20. Is the analysis easy to explain?
21. Is the presentation style suitable for its audience?
22. Have the results been presented graphically as much as possible?
23. Are the assumptions and limitations of the analysis clearly documented?
2-8

-- page 8 --

## A Systematic Approach to A Systematic Approach to Performance Evaluation Performance Evaluation

1. State Goals and Define the System
2. List Services and Outcomes
3. Select Metrics
4. List Parameters
5. Select Factors to Study
6. Select Evaluation Technique
7. Select Workload
8. Design Experiments
9. Analyze and Interpret Data
10. Present Results Repeat
2-9

-- page 9 --

## Case Study: Remote Pipes Case Study: Remote Pipes vsvs RPC RPC

� **System Definition:**

� **Services:** Small data transfer or large data transfer.

2-10

-- page 10 --

## Case Study (Cont) Case Study (Cont)

� **Metrics:** � No errors and failures. Correct operation only. � Rate, Time, Resource per service. � Resource = Client, Server, Network This leads to: ¾ Elapsed time per call. ¾ Maximum call rate per unit of time, or equivalently, the time required to complete a block of *n* successive calls. ¾ Local CPU time per call. ¾ Remote CPU time per call. ¾ Number of bytes sent on the link per call.

2-11

-- page 11 --

## Case Study (Cont) Case Study (Cont)

� **System Parameters:** ¾ Speed of the local CPU. ¾ Speed of the remote CPU. ¾ Speed of the network. ¾ Operating system overhead for interfacing with the channels. ¾ Operating system overhead for interfacing with the networks. ¾ Reliability of the network affecting the number of retransmissions required.

2-12

-- page 12 --

## Case Study (Cont) Case Study (Cont)

� **Workload parameters:** ¾ Time between successive calls. ¾ Number and sizes of the call parameters. ¾ Number and sizes of the results. ¾ Type of channel. ¾ Other loads on the local and remote CPUs. ¾ Other loads on the network.

2-13

-- page 13 --

## Case Study (Cont) Case Study (Cont)

� **Factors:** ¾ Type of channel: Remote pipes and remote procedure calls ¾ Size of the Network: Short distance and long distance ¾ Sizes of the call parameters: small and large. ¾ Number *n* of consecutive calls=Block size: 1, 2, 4, 8, 16, 32, …, 512, and 1024.

Note:

¾ Fixed: type of CPUs and operating systems. ¾ Ignore retransmissions due to network errors ¾ Measure under no other load on the hosts and the network.

2-14

-- page 14 --

## Case Study (Cont) Case Study (Cont)

� **Evaluation Technique:** ¾ Prototypes implemented ⇒ Measurements. ¾ Use analytical modeling for validation. � **Workload:** ¾ Synthetic program generating the specified types of channel requests. ¾ Null channel requests ⇒ Resources used in monitoring and logging. � **Experimental Design:** ¾ A full factorial experimental design with 2 ×11=88 experiments will be used.

2-15

-- page 15 --

## Case Study (Cont) Case Study (Cont)

� **Data Analysis:** ¾ Analysis of Variance (ANOVA) for the first three factors ¾ Regression for number *n* of successive calls.

� **Data Presentation:** ¾ The final results will be plotted as a function of the block size *n*.

2-16

-- page 16 --

## Summary Summary

� The analysis technique, metrics, workloads depend upon the goal of the study � Metrics are based on services provided by the system � System and workload parameters determine the right set of experiments � Correct analysis and presentation of results is important

2-17

-- page 17 --

## Exercise 2.1 Exercise 2.1

� From published literature, select an article or a report that presents results of a performance evaluation study. Make a list of good and bad points of the study. What would you do different, if you were asked to repeat the study?

2-18

-- page 18 --

## Exercise 2.2 Exercise 2.2

Choose a system for performance study. Briefly describe the system and list:

a. Services
b. Performance metrics
c. System parameters
d. Workload parameters
e. Factors and their ranges
f. Evaluation technique
g. Workload Justify your choices.
� Suggestion: Each student should select a different system such as a network, database, processor, and so on.

2-19

-- page 19 --

## Homework 1 Homework 1

� Read chapters 2 � Submit answers to ¾ Exercise 2.2 assuming the system is a personal computer ¾ The solution should be limited to 3 pages.

2-20

-- page 20 --

## Common Mistakes in Homework 1 Common Mistakes in Homework 1

� Not defining the system � List of metrics not based on services � Mixing system and workload parameters

2-21

-- page 21 --

## Project Homework 1 Project Homework 1

� Search web pages, books, and journal articles from ACM Digital Library, Applied Science, Compendex, ABI/INFORM Complete, and Knovel databases at Olin Library for one of the following topics: ¾ Computer Systems Performance Analysis ¾ Computer Systems Modeling ¾ Computer Systems Simulation ¾ Experimental Design ¾ Queueing Theory � On the web try the following search points: ¾ [http://scholar.google.com](http://scholar.google.com) ¾ [http://books.google.com](http://books.google.com) ¾ [http://a9.com/](http://a9.com/)

2-22

-- page 22 --

## Project Homework 1 (Cont) Project Homework 1 (Cont)

¾ [http://citeseer.ist.psu.edu/](http://citeseer.ist.psu.edu/) ¾ [http://www.scirus.com/srsapp/](http://www.scirus.com/srsapp/) ¾ [http://searchnetworking.techtarget.com/bestWebLinks/](http://searchnetworking.techtarget.com/bestWebLinks/) ¾ See also [http://www.searchengineguide.com/pages/Science/](http://www.searchengineguide.com/pages/Science/) � Ignore all entries dated 2003 or before. List others in the following format (up to 5 each): ¾ Author, “Title,” publisher, year. (for 5 books) ¾ “Title,” URL [One line description] (for 5 web pages) ¾ Author, “Title,” source (for 5 technical/magazine articles) ¾ Title, publisher, URL (for 5 journals/magazines/periodicals) � Make a list of other interesting search points and share with the class.

2-23

-- page 23 --

### Common Mistakes in Project Homework #1 Common Mistakes in Project Homework #1

� Listing older books � Listing books/Magazines/journals that have little to do with the topic – may show up in search engines because of a minor mention of the topic or words � Web Pages – No one line descriptions

2-24

-- page 24 --
