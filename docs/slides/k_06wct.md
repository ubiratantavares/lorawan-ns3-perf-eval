# Workload Workload Characterization Characterization

# Techniques Techniques

©2010 Raj Jain www.rajjain.com 6-1

-- page 1 --

## Overview Overview

� Terminology � Components and Parameter Selection � Workload Characterization Techniques: Averaging, Single Parameter Histograms, Multi-parameter Histograms, Principal Component Analysis, Markov Models, Clustering � Clustering Method: Minimum Spanning Tree, Nearest Centroid � Problems with Clustering

6-2

-- page 2 --

## Terminology Terminology

� User = Entity that makes the service request

� Workload components: ¾ Applications ¾ Sites ¾ User Sessions � Workload parameters or Workload features: Measured quantities, service requests, or resource demands. For example: transaction types, instructions, packet sizes, source-destinations of a packet, and page reference pattern.

6-3

-- page 3 --

## Components and Parameter Selection Components and Parameter Selection

� The workload component should be at the SUT interface. � Each component should represent as homogeneous a group as possible. Combining very different users into a site workload may not be meaningful. � Domain of the control affects the component: Example: mail system designer are more interested in determining a typical mail session than a typical user session. � Do not use parameters that depend upon the system,

e.g., the elapsed time, CPU time.
6-4

-- page 4 --

## Components (Cont) Components (Cont)

� Characteristics of service requests: ¾ Arrival Time ¾ Type of request or the resource demanded ¾ Duration of the request ¾ Quantity of the resource demanded, for example, pages of memory � Exclude those parameters that have little impact.

6-5

-- page 5 --

## Workload Characterization Techniques Workload Characterization Techniques

1. Averaging
2. Single-Parameter Histograms
3. Multi-parameter Histograms
4. Principal Component Analysis
5. Markov Models
6. Clustering
6-6

-- page 6 --

## Averaging Averaging

� Mean

� Standard deviation:

� Coefficient Of Variation: s/x¯

� Mode (for categorical variables): Most frequent value

� Median: 50-percentile

6-7

-- page 7 --

### Case Study: Program Usage Case Study: Program Usage in Educational Environments in Educational Environments

� High Coefficient of Variation

6-8

-- page 8 --

### Characteristics of an Average Editing Session Characteristics of an Average Editing Session

� Reasonable variation

6-9

-- page 9 --

## Single Parameter Histograms Single Parameter Histograms

� *n* buckets × *m* parameters × *k* components values. � Use only if the variance is high. � Ignores correlation among parameters.

6-10

-- page 10 --

## Multi Multi--parameter Histograms parameter Histograms

� Difficult to plot joint histograms for more than two parameters.

6-11

-- page 11 --

## Principal Component Analysis Principal Component Analysis

� **Key Idea**: Use a weighted sum of parameters to classify the components. � Let x<sub>ij</sub> denote the ***i***th parameter for jth component.

## y = ∑ <sup>n</sup> w x

j i=1 i <sub>ij</sub> � Principal component analysis assigns weights w 's i such that y 's provide the maximum discrimination j among the components. � The quantity y is called the principal factor. j � The factors are ordered. First factor explains the highest percentage of the variance.

6-12

-- page 12 --

## Principal Component Analysis (Cont) Principal Component Analysis (Cont)

� Statistically: ¾ The y's are linear combinations of x's: y = ∑ <sup>n</sup> a x i j=1 <sub>ij</sub> <sub>j</sub> Here, a<sub>ij</sub> is called the loading of variable x on factor y. j <sub>i</sub>

¾ The y's form an orthogonal set, that is, their inner product is zero:

||<y, y > = ∑i j|<sub>k</sub> a<sub>ik</sub>a<sub>kj</sub> = 0|
|---|---|---|
|This is equivalent to stating that y 's are uncorrelated to each other.||i|

¾ The y's form an ordered set such that y₁ explains the highest percentage of the variance in resource demands.

6-13

-- page 13 --

## Finding Principal Factors Finding Principal Factors

� Find the correlation matrix. � Find the eigen values of the matrix and sort them in the order of decreasing magnitude. � Find corresponding eigen vectors. These give the required loadings.

6-14

-- page 14 --

## Principal Component Example Principal Component Example

6-15

-- page 15 --

## Principal Component Example Principal Component Example

� Compute the mean and standard deviations of the variables:

6-16

-- page 16 --

## Principal Component (Cont) Principal Component (Cont)

� Similarly:

6-17

-- page 17 --

## Principal Component (Cont) Principal Component (Cont)

� Normalize the variables to zero mean and unit standard deviation. The normalized values x<sub>s</sub>⁰and x⁰<sub>r</sub> are given by:

6-18

-- page 18 --

## Principal Component (Cont) Principal Component (Cont)

� Compute the correlation among the variables:

� Prepare the correlation matrix:

6-19

-- page 19 --

## Principal Component (Cont) Principal Component (Cont)

� Compute the eigen values of the correlation matrix: By solving the characteristic equation:

� The eigen values are 1.916 and 0.084.

6-20

-- page 20 --

## Principal Component (Cont) Principal Component (Cont)

� Compute the eigen vectors of the correlation matrix. The eigen vectors q₁ corresponding to λ =1.916 are defined by the following relationship: { C}{ q}₁ = λ₁ { q}₁ or:

or<sub>:</sub> q₁₁=q₂₁

6-21

-- page 21 --

## Principal Component (Cont) Principal Component (Cont)

� Restricting the length of the eigen vectors to one:

� Obtain principal factors by multiplying the eigen vectors by the normalized vectors:

� Compute the values of the principal factors. � Compute the sum and sum of squares of the principal factors.

6-22

-- page 22 --

## Principal Component (Cont) Principal Component (Cont)

� The sum must be zero. � The sum of squares give the percentage of variation explained.

6-23

-- page 23 --

## Principal Component (Cont) Principal Component (Cont)

� The first factor explains 32.565/(32.565+1.435) or 95.7% of the variation. � The second factor explains only 4.3% of the variation and can, thus, be ignored.

6-24

-- page 24 --

## Markov Models Markov Models

� Markov ⇒ the next request depends only on the last request � Described by a transition matrix:

� Transition matrices can be used also for application transitions.

E.g., P(Link|Compile)
� Used to specify page-reference locality. P(Reference module *i* | Referenced module *j*)

6-25

-- page 25 --

## Transition Probability Transition Probability

� Given the same relative frequency of requests of different types, it is possible to realize the frequency with several different transition matrices. � If order is important, measure the transition probabilities directly on the real system. � Example: Two packet sizes: Small (80%), Large (20%) ¾ An average of four small packets are followed by an average of one big packet, e.g., ssssbssssbssss.

6-26

-- page 26 --

## Transition Probability (Cont) Transition Probability (Cont)

¾ Eight small packets followed by two big packets.

� Generate a random number *x*. *x* <u><</u> 0.8 ) generate a small packet; otherwise generate a large packet.

6-27

-- page 27 --

## Clustering Clustering

6-28

-- page 28 --

## Clustering Steps Clustering Steps

1. Take a sample, that is, a subset of workload components.
2. Select workload parameters.
3. Select a distance measure.
4. Remove outliers.
5. Scale all observations.
6. Perform clustering.
7. Interpret results.
8. Change parameters, or number of clusters, and repeat steps 3-7.
9. Select representative components from each cluster.
6-29

-- page 29 --

## 1. Sampling 1. Sampling

� In one study, 2% of the population was chosen for analysis; later 99% of the population could be assigned to the clusters obtained. � Random selection � Select top consumers of a resource.

6-30

-- page 30 --

## 2. Parameter Selection 2. Parameter Selection

� Criteria: ¾ Impact on performance ¾ Variance � Method: Redo clustering with one less parameter � Principal component analysis: Identify parameters with the highest variance.

6-31

-- page 31 --

## 3. Transformation 3. Transformation

� If the distribution is highly skewed, consider a function of the parameter, e.g., log of CPU time

6-32

-- page 32 --

## 4. Outliers 4. Outliers

� Outliers = data points with extreme parameter values � Affect normalization � Can exclude only if that do not consume a significant portion of the system resources. Example, backup.

6-33

-- page 33 --

## 5. Data Scaling 5. Data Scaling

1. Normalize to Zero Mean and Unit Variance:
2. Weights:
x<sub>ik</sub> = w<sub>k</sub> x<sub>ik</sub> w<sub>k</sub> / relative importance or w<sub>k</sub> = 1/s<sub>k</sub>

3. Range Normalization: Affected by outliers.
6-34

-- page 34 --

## Data Scaling (Cont) Data Scaling (Cont)

� Percentile Normalization:

6-35

-- page 35 --

## Distance Metric Distance Metric

<sub>in</sub>} and {x

|1. Euclidean Distance: Given {x|<sub>i1</sub>, x<sub>i2</sub>, …., x|<sub>j1</sub>, x<sub>j2</sub>, ….,|
|---|---|---|
|x<sub>jn</sub>}|(x-x) }2||

n d={∑ <sub>ik</sub> <sub>jk</sub> <sup>0.5</sup> k=1

2. Weighted-Euclidean Distance:
n 2 d=∑ {a (x<sub>ik</sub>-x<sub>jk</sub>) }<sup>0.5</sup> k=1 k Here a, k=1,2,…,n are suitably chosen weights for the n k parameters.

3. Chi-Square Distance:
6-36

-- page 36 --

## Distance Metric (Cont) Distance Metric (Cont)

� The Euclidean distance is the most commonly used distance metric.

� The weighted Euclidean is used if the parameters have not been scaled or if the parameters have significantly different levels of importance.

� Use Chi-Square distance only if x<sub>.k</sub>'s are close to each other. Parameters with low values of x<sub>.k</sub> get higher weights.

6-37

-- page 37 --

## Clustering Techniques Clustering Techniques

� Goal: Partition into groups so the members of a group are as similar as possible and different groups are as dissimilar as possible. � Statistically, the intragroup variance should be as small as possible, and inter-group variance should be as large as possible. Total Variance = Intra-group Variance + Inter-group Variance

6-38

-- page 38 --

## Clustering Techniques (Cont) Clustering Techniques (Cont)

� **Nonhierarchical techniques**: Start with an arbitrary set of k clusters, Move members until the intra-group variance is minimum. � **Hierarchical Techniques**: ¾ Agglomerative: Start with n clusters and merge ¾ Divisive: Start with one cluster and divide. � Two popular techniques: ¾ Minimum spanning tree method (agglomerative) ¾ Centroid method (Divisive)

6-39

-- page 39 --

### Minimum Spanning Tree Minimum Spanning Tree--Clustering Method Clustering Method

1. Start with *k* = *n* clusters.
2. Find the centroid of the *i<sup>th</sup>* cluster, *i*=1, 2, …, *k*.
3. Compute the inter-cluster distance matrix.
4. Merge the the nearest clusters.
5. Repeat steps 2 through 4 until all components are part of one cluster.
6-40

-- page 40 --

## Minimum Spanning Tree Example Minimum Spanning Tree Example

� Step 1: Consider five clusters with ith cluster consisting solely of ith program. � Step 2: The centroids are {2, 4}, {3, 5}, {1, 6}, {4, 3}, and {5, 2}.

6-41

-- page 41 --

## Spanning Tree Example (Cont) Spanning Tree Example (Cont)

� Step 3: The Euclidean distance is:

� Step 4: Minimum inter-cluster distance = √2. Merge A+B, D+E.

6-42

-- page 42 --

## Spanning Tree Example (Cont) Spanning Tree Example (Cont)

� Step 2: The centroid of cluster pair AB is {(2+3)÷ 2, (4+5) ÷ 2}, that is, {2.5, 4.5}. Similarly, the centroid of pair DE is {4.5, 2.5}. 6-43

-- page 43 --

## Spanning Tree Example (Cont) Spanning Tree Example (Cont)

� Step 3: The distance matrix is:

� Step 4: Merge AB and C. � Step 2: The centroid of cluster ABC is {(2+3+1) ÷ 3, (4+5+6) ÷ 3}, that is, {2, 5}.

6-44

-- page 44 --

## Spanning Tree Example (Cont) Spanning Tree Example (Cont)

� Step 3: The distance matrix is:

� Step 4: Minimum distance is 12.5. Merge ABC and DE ⇒ Single Custer ABCDE

6-45

-- page 45 --

## Dendogram Dendogram

� Dendogram = Spanning Tree � Purpose: Obtain clusters for any given maximum allowable intra-cluster distance.

6-46

-- page 46 --

## Nearest Nearest Centroid Centroid Method Method

� Start with *k* = 1. � Find the centroid and intra-cluster variance for *i<sup>th</sup>* cluster, *i*= 1, 2, …, *k*. � Find the cluster with the highest variance and arbitrarily divide it into two clusters. ¾ Find the two components that are farthest apart, assign other components according to their distance from these points. ¾ Place all components below the centroid in one cluster and all components above this hyper plane in the other. � Adjust the points in the two new clusters until the inter-cluster distance between the two clusters is maximum. � Set *k* = *k+1*. Repeat steps 2 through 4 until *k = n*.

6-47

-- page 47 --

## Cluster Interpretation Cluster Interpretation

� Assign all measured components to the clusters. � Clusters with very small populations and small total resource demands can be discarded. (Don't just discard a small cluster) � Interpret clusters in functional terms, e.g., a business application, Or label clusters by their resource demands, for example, CPU-bound, I/O-bound, and so forth. � Select one or more representative components from each cluster for use as test workload.

6-48

-- page 48 --

## Problems with Clustering Problems with Clustering

6-49

-- page 49 --

## Problems with Clustering (Cont) Problems with Clustering (Cont)

� Goal: Minimize variance. � The results of clustering are highly variable. No rules for: ¾ Selection of parameters ¾ Distance measure ¾ Scaling � Labeling each cluster by functionality is difficult. ¾ In one study, editing programs appeared in 23 different clusters. � Requires many repetitions of the analysis.

6-50

-- page 50 --

## Summary Summary

� Workload Characterization = Models of workloads � Averaging, Single parameter histogram, multi-parameter histograms, … � Principal component analysis consists of finding parameter combinations that explain the most variation � Clustering: divide workloads in groups that can be represented by a single benchmark

6-51

-- page 51 --

## Exercise 6.1 Exercise 6.1

� The CPU time and disk I/Os of seven programs are shown in Table below. Determine the equation for principal factors.

6-52

-- page 52 --

## Exercise 6.2 Exercise 6.2

� Using a spanning-tree algorithm for cluster analysis, prepare a Dendogram for the data shown in Table below. Interpret the result of your analysis.

6-53

-- page 53 --

## Homework Homework

� Read chapter 6 � Submit answers to exercises 6.1 and 6.2

6-55

-- page 54 --
