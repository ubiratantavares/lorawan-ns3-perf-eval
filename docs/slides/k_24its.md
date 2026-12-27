

## 24-1
©2010 Raj Jain www.rajjain.com
Introduction to
Introduction to
## Simulation
## Simulation

## 24-2
©2010 Raj Jain www.rajjain.com
## Overview
## Overview
## 
## Simulation: Key Questions
## 
Introduction to Simulation
## 
Common Mistakes in Simulation
## 
Other Causes of Simulation Analysis Failure
## 
Checklist for Simulations
## 
## Terminology
## 
Types of Models

## 24-3
©2010 Raj Jain www.rajjain.com
## Simulation: Key Questions
## Simulation: Key Questions
## 
What are the common mistakes in simulation and why most simulations fail?
## 
What language should be used for developing a simulation model?
## 
What are different types of simulations?
## 
How to schedule events in a simulation?
## 
How to verify and validate a model?
## 
How to determine that the simulation has reached a steady state?
## 
How long to run a simulation?

## 24-4
©2010 Raj Jain www.rajjain.com
Simulation: Key Questions (Cont)
Simulation: Key Questions (Cont)
## 
How to generate uniform random numbers?
## 
How to verify that a given random number generator is good?
## 
How to select seeds for random number generators?
## 
How to generate random variables with a given distribution?
## 
What distributions should be used and when?

## 24-5
©2010 Raj Jain www.rajjain.com
Introduction to Simulation
Introduction to Simulation
The best advice to those about to embark on a very large simulation is often the same
as Punch's famous advice to
those about to marry: Don't!
-Brately, Fox, and Schrage (1987)

## 24-6
©2010 Raj Jain www.rajjain.com
Common Mistakes in Simulation
Common Mistakes in Simulation
- Inappropriate Level of Detail:
More detail
## ⇒
More time
## ⇒
## More Bugs
## ⇒
More CPU
## ⇒
More parameters
## ≠
More accurate
## 2. Improper Language
General purpose
## ⇒
More portable, More efficient,  More time
- Unverified Models: Bugs4. Invalid Models: Model vs. reality5. Improperly Handled Initial Conditions6. Too Short Simulations: Need confidence intervals7. Poor Random Number Generators: Safer to use a well-known
generator
- Improper Selection of Seeds: Zero seeds, Same seeds for all
streams

## 24-7
©2010 Raj Jain www.rajjain.com
Other Causes of Simulation Analysis Failure
Other Causes of Simulation Analysis Failure
- Inadequate Time Estimate2. No Achievable Goal3. Incomplete Mix of Essential Skills
(a) Project Leadership(b) Modeling and (c) Programming(d) Knowledge of the Modeled System
- Inadequate Level of User Participation5. Obsolete or Nonexistent Documentation6. Inability to Manage the Development of a Large Complex
Computer Program Need software engineering tools
## 7. Mysterious Results

## 24-8
©2010 Raj Jain www.rajjain.com
Checklist for Simulations
Checklist for Simulations
- Checks before developing a simulation:
(a) Is the goal of the simulation properly specified?(b) Is the level of detail in the model appropriate for the goal?(c) Does the simulation team include  personnel with project
leadership, modeling, programming, and computer systemsbackgrounds?
(d) Has sufficient time been planned for the project?
- Checks during development:
(a) Has the random number generator used in the simulation
been tested for uniformity and independence?
(b) Is the model reviewed regularly with the end user?(c) Is the model documented?

## 24-9
©2010 Raj Jain www.rajjain.com
Checklist for Simulations (Cont)
Checklist for Simulations (Cont)
3.Checks after the simulation is running:
(a) Is the simulation length appropriate?(b) Are the initial transients removed before computation?(c) Has the model been verified thoroughly?(d) Has the model been validated before using its results?(e) If there are any surprising results, have they been validated?(f) Are all seeds such that the random number streams will not
overlap?

## 24-10
©2010 Raj Jain www.rajjain.com
## Terminology
## Terminology
## 
## State Variables
: Define the state of the system
Can restart simulation from state variables
E.g., length of the job queue.
## 
## Event
: Change in the system state.
E.g., arrival, beginning of
a new execution,  departure

## 24-11
©2010 Raj Jain www.rajjain.com
Types of Models
Types of Models
## 
## Continuous Time Model
: State is defined at all times
## 
## Discrete Time Models
: State is defined only at some
instants

## 24-12
©2010 Raj Jain www.rajjain.com
Types of Models (Cont)
Types of Models (Cont)
## 
## Continuous State Model
: State variables are continuous
## 
## Discrete State Models
: State variables are discrete

## 24-13
©2010 Raj Jain www.rajjain.com
Types of Models (Cont)
Types of Models (Cont)
## 
Discrete state = Discrete event model
## 
Continuous state = Continuous event model
## 
Continuity of time
## ≠
Continuity of state
## 
Four possible combinations:
- discrete state/discrete time2. discrete state/continuous time3. continuous state/discrete time4. continuous state/continuous time models

## 24-14
©2010 Raj Jain www.rajjain.com
Types of Models (Cont)
Types of Models (Cont)
## 
Deterministic and Probabilistic Models
## :
## 
Static and Dynamic Models
## :
CPU scheduling model vs.  E = mc
## 2
## .

## 24-15
©2010 Raj Jain www.rajjain.com
Linear and Nonlinear Models
Linear and Nonlinear Models
## 
Output = fn(Input)

## 24-16
©2010 Raj Jain www.rajjain.com
Open and Closed Models
Open and Closed Models
## 
External input
## ⇒
open

## 24-17
©2010 Raj Jain www.rajjain.com
Stable and Unstable Models
Stable and Unstable Models
## 
## Stable
## ⇒
Settles to steady state
## 
## Unstable
## ⇒
Continuously changing.

## 24-18
©2010 Raj Jain www.rajjain.com
## Computer System Models
## Computer System Models
## 
Continuous time
## 
Discrete state
## 
## Probabilistic
## 
## Dynamic
## 
## Nonlinear
## 
Open or closed
## 
Stable or unstable

## 24-19
©2010 Raj Jain www.rajjain.com
Selecting a Language for Simulation
Selecting a Language for Simulation
- Simulation language2. General purpose 3. Extension of a general purpose language4. Simulation package

## 24-20
©2010 Raj Jain www.rajjain.com
## Simulation Languages
## Simulation Languages
## 
Save development time
## 
Built-in facilities for time advancing,  event scheduling, entity manipulation, random variategeneration,  statistical data collection, and report generation
## 
More time for system specific issues
## 
Very readable modular code

## 24-21
©2010 Raj Jain www.rajjain.com
## General Purpose Language
## General Purpose Language
## 
Analyst's familiarity
## 
Easy availability
## 
Quick startup
## 
Time for routines for event handling, random number generation
## 
Other Issues: Efficiency, flexibility, and portability
## 
Recommendation: Learn at least one simulation language.

## 24-22
©2010 Raj Jain www.rajjain.com
Extensions of a General Purpose Language
Extensions of a General Purpose Language
## 
Examples: GASP (for FORTRAN)
## ¾
Collection of routines to handle simulation tasks
## ¾
Compromise for efficiency, flexibility, and portability.

## 24-23
©2010 Raj Jain www.rajjain.com
## Simulation Packages
## Simulation Packages
Example: QNET4, and RESQ
Input dialog
## 
Library of data structures, routines, and algorithms
## 
Big time savings
## 
## Inflexible
## ⇒
## Simplification

## 24-24
©2010 Raj Jain www.rajjain.com
Types of Simulation Languages
Types of Simulation Languages
## 
## Continuous Simulation Languages
## :
## ¾
## CSMP, DYNAMO
## ¾
Differential equations
## ¾
Used in chemical engineering
## 
## Discrete-event Simulation Languages
## :
## ¾
SIMULA and GPSS
## 
## Combined
## :
## ¾
SIMSCRIPT and GASP.
## ¾
Allow discrete, continuous,
as well as combined
simulations.

## 24-25
©2010 Raj Jain www.rajjain.com
Types of Simulations
Types of Simulations
- Emulation: Using hardware or firmware
E.g., Terminal emulator, processor emulator
Mostly hardware design issues
- Monte Carlo Simulation3. Trace-Driven Simulation4. Discrete Event Simulation

## 24-26
©2010 Raj Jain www.rajjain.com
Types of Simulation (Cont)
Types of Simulation (Cont)
Monte Carlo method
[Origin: after Count Montgomery
de Carlo, Italian gambler and random-number generator (1792-1838).] A method of jazzing up the action in certain statistical and number-analytic environments by setting up a book and inviting bets on the outcome of a computation.
- The Devil's DP Dictionary
McGraw Hill (1981)

## 24-27
©2010 Raj Jain www.rajjain.com
## Monte Carlo Simulation
## Monte Carlo Simulation
## 
Static simulation (No time axis)
## 
To model probabilistic phenomenon
## 
Need pseudorandom numbers
## 
Used for evaluating non-probabilistic expressions using probabilistic methods.

## 24-28
©2010 Raj Jain www.rajjain.com
## Monte Carlo: Example
## Monte Carlo: Example
Density function f(x) =    iff  0
## ≤
x
## ≤
## 2

## 24-29
©2010 Raj Jain www.rajjain.com
Monte Carlo: Example (Cont)
Monte Carlo: Example (Cont)

## 24-30
©2010 Raj Jain www.rajjain.com
## Trace
## Trace
## -
## -
## Driven Simulation
## Driven Simulation
## 
Trace = Time ordered record of events on a system
## 
Trace-driven simulation = Trace input
## 
Used in analyzing or tuning resource management algorithms
Paging, cache analysis, CPU scheduling, deadlock preventiondynamic storage allocation
## 
## Example
: Trace = Page reference patterns
## 
Should be independent of the system under study
E.g., trace of pages fetched depends upon the working set size
and page replacement  policy
## ¾
Not good for studying other page replacement policies
## ¾
Better to use pages referenced

## 24-31
©2010 Raj Jain www.rajjain.com
Advantages of Trace
Advantages of Trace
## -
## -
## Driven Simulations
## Driven Simulations
- Credibility2. Easy Validation: Compare simulation with measured3. Accurate Workload: Models
correlation and interference
- Detailed Trade-Offs:
Detailed workload
## ⇒
Can study small changes in algorithms
## 5. Less Randomness:
## Trace
## ⇒
deterministic input
## ⇒
Fewer repetitions
- Fair Comparison: Better than random input7. Similarity to the Actual Implementation:
Trace-driven model is similar to the system
## ⇒
Can understand complexity of implementation

## 24-32
©2010 Raj Jain www.rajjain.com
Disadvantages of Trace
Disadvantages of Trace
## -
## -
## Driven Simulations
## Driven Simulations
- Complexity: More detailed 2. Representativeness: Work
load changes with time,
equipment
- Finiteness: Few minutes fill up a disk4. Single Point of Validation: One trace = one point5. Detail6. Trade-Off: Difficult to change workload

## 24-33
©2010 Raj Jain www.rajjain.com
## Discrete Event Simulations
## Discrete Event Simulations
## 
Concentration of a chemical substance ⇒
## C
ontinuous event simulations
## 
Number of jobs
## ⇒
Discrete event
## 
Discrete state
## ≠
discrete time

## 24-34
©2010 Raj Jain www.rajjain.com
Components of Discrete Event Simulations
Components of Discrete Event Simulations
## 1. Event Scheduler
(a) Schedule event X at time T. (b) Hold event X for a time interval dt.(c) Cancel a previously scheduled event X. (d) Hold event X indefinitely (e) Schedule an indefinitely held event.
- Simulation Clock and a Time Advancing Mechanism
(a) Unit-time approach(b) Event-driven approach

## 24-35
©2010 Raj Jain www.rajjain.com
Components of Discrete Events Sims (Cont)
Components of Discrete Events Sims (Cont)
## 3. System State Variables
Global = Number of jobsLocal = CPU time required for a job
- Event Routines: One per event.
E.g.,  job arrivals, job scheduling, and job departure
- Input Routines: Get model parameters Very   parameters in a
range.
- Report Generator7. Initialization Routines: Set the
initial state. Initialize seeds.
- Trace Routines: On/off feature9. Dynamic Memory Management: Garbage collection10. Main Program

## 24-36
©2010 Raj Jain www.rajjain.com
## Event
## Event
## -
## -
## Set Algorithms
## Set Algorithms
Event Set = Ordered linked list of future event noticesInsert vs. Execute next1.
## Ordered Linked List
: SIMULA, GPSS, and GASP IV
Search from left or from right
## Head
## Tail
## Next
## Previous
## Event
n
## Next
## Previous
## Event 1
## Next
## Previous
## Event 2
Code for
event 1
Code for
event 2
Code for
event
n

## 24-37
©2010 Raj Jain www.rajjain.com
## Event
## Event
## -
## -
Set Algorithms (Cont)
Set Algorithms (Cont)
## 2.
## Indexed Linear List
## :
## ¾
Array of indexes
## ⇒
No search to find the sub-list
## ¾
Fixed or variable
## Δ
t. Only the first list is kept sorted
## Head 1
## Tail 1
## Head 3
## Tail 3
## Head 2
## Tail 2
t
t
## +
## Δ
t
t
## +
n
## Δ
t

## 24-38
©2010 Raj Jain www.rajjain.com
## Event
## Event
## -
## -
Set Algorithms (Cont)
Set Algorithms (Cont)
## 3.
## Calendar Queues
: All events of Jan 1 on one page. 1995 or
## 1996.
## 4.
## Tree Structures
:  Binary tree
## ⇒
log
## 2
n
## 5.
## Heap
: Event is a node in binary tree
## 19
## 15
## 28
## 48
## 39
## 45
## 27
## 34
## 50
## 23
## 25
## 47
(a) Tree representation of a heap.
## 1
## 2
## 3
## 45 67
## 8
## 9
## 10
## 11
## 12

## 24-39
©2010 Raj Jain www.rajjain.com
## Event
## Event
## -
## -
Set Algorithms(Cont)
Set Algorithms(Cont)
## ¾
Event time for each node is sm
aller than that of its Children
## ⇒
## R
oot is next
## ¾
Heap can be stored as arrays
## ¾
Children of node in position
i
are in positions
## 2i
and
## 2i+1
## 6.
k
-ary heaps
## :
k
-ary trees
## ¾
20-120 events: Index linear
## ¾
120+ events: Heaps
## 19
## 15
## 28
## 48
## 39
## 45
## 27
## 34
## 50
## 23
## 25
## 47
## 1234 56789101112
i
## A[
i
## ]

## 24-40
©2010 Raj Jain www.rajjain.com
## Summary
## Summary
## 1.
## Common Mistakes: Detail, Invalid, Short
## 2.
Discrete Event, Continuous time, nonlinear models
## 3.
Monte Carlo Simulation: Static models
## 4.
Trace driven simulation: Credibility, difficult trade-offs
## 5.
Even Set Algorithms: Linked list,
indexed linear list, heaps

## 24-41
©2010 Raj Jain www.rajjain.com
## Exercise 24.1
## Exercise 24.1
For each of the following models, identify all classifications that apply to it:a. y(t)=t+0.2b. y(t)=t
## 2
c. y(t+1)=y(t)+
## Δ
## ,
## Δ
is not an integer.
d. n(t+1)=2n(t)+3e. y(t)=sin(wt)f.

## 24-42
©2010 Raj Jain www.rajjain.com
## Exercise 24.2
## Exercise 24.2
Which type of simulation would you use for the following problems:1. To model destination address reference patterns in a
network traffic, given that the pattern depends upon a large number of factors.
- To model scheduling in a multiprocessor system,
given that the request arrivals have  a known distribution.
- To determine the value of
π

## 24-43
©2010 Raj Jain www.rajjain.com
## Exercise 24.3
## Exercise 24.3
What is unit-time approach
and why is it not generally
used?

## 24-44
©2010 Raj Jain www.rajjain.com
## Homework
## Homework
For each of the following models, identify all classifications that apply to it: