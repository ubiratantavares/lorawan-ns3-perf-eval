

## 31-1
©2010 Raj Jain www.rajjain.com
Analysis of
Analysis of
## A Single
## A Single
## Queue
## Queue

## 31-2
©2010 Raj Jain www.rajjain.com
## Overview
## Overview
## 
## Birth Death Processes
## 
M/M/1 Queue
## 
M/M/m Queue
## 
M/M/m/B Queue with Finite Buffers
## 
Results for other Queueing systems

## 31-3
©2010 Raj Jain www.rajjain.com
## Birth
## Birth
## -
## -
## Death Processes
## Death Processes
## 
Jobs arrive one at a time (and not as a batch).
## 
State =  Number of jobs
n
in the system.
## 
Arrival of a new job changes the state to
n+1
## ⇒
birth
## 
Departure of a job changes the system state to
n-1
## ⇒
## Death
## 
State-transition diagram:
## 0
## 1
## 2
j-1
j
j+1
## ...
λ
## 0
λ
## 1
λ
## 2
λ
j
## −1
λ
j
λ
j
## +1
μ
## 1
μ
## 2
μ
## 3
μ
j
μ
j
## +1
μ
j
## +2

## 31-4
©2010 Raj Jain www.rajjain.com
## Birth
## Birth
## -
## -
Death Processes(Cont)
Death Processes(Cont)
## 
When the system is in state
n
, it has
n
jobs in it.
## ¾
The new arrivals take place at a rate
λ
n
## .
## ¾
The service rate is
μ
n
## .
## 
We assume that both the inter-
arrival times and  service times
are exponentially distributed.

## 31-5
©2010 Raj Jain www.rajjain.com
## Theorem: State Probability
## Theorem: State Probability
## 
The steady-state probability
p
n
of a birth-death process being in
state
n
is given by:
## 
## Here,
p
## 0
is the probability of being in the zero state.

## 31-6
©2010 Raj Jain www.rajjain.com
## Proof
## Proof
## 
Suppose the system is in state
j
at time
t
. There are
j
jobs in the
system. In the next time interval of a very small duration
## Δ
t, the
system can move to state
j-1
or
j+1
with  the following
probabilities:

## 31-7
©2010 Raj Jain www.rajjain.com
Proof(Cont)
Proof(Cont)
## 
If there are no arrivals or departures, the system will stay in state
j
and, thus:
## 
## Δ
t
= small
## ⇒
zero probability of two events (two arrivals, two
departure, or a arrival and a departure) occurring during this interval
p
j
## (t)
= probability of being in state
j
at time
t

## 31-8
©2010 Raj Jain www.rajjain.com
Proof(Cont)
Proof(Cont)
## 
## The
j
th
equation above can be written as follows:
## 
Under steady state,
p
j
## (t)
approaches a fixed value
p
j
## ,
that is:

## 31-9
©2010 Raj Jain www.rajjain.com
Proof(Cont)
Proof(Cont)
## 
Substituting these in the
j
th
equation, we get:
## 
The solution to this set of equations is:

## 31-10
©2010 Raj Jain www.rajjain.com
Proof(Cont)
Proof(Cont)
## 
The sum of all probabilities must be equal  to one:

## 31-11
©2010 Raj Jain www.rajjain.com
M/M/1 Queue
M/M/1 Queue
## 
## M/M/1
queue is the most commonly used type of queue
## 
Used to model single processor systems or to model individual devices in a computer system
## 
Assumes that the interarrival times and the service times are exponentially distributed and there is only one server.
## 
No buffer or population size limitations and the  service discipline is FCFS
## 
Need to know only the mean arrival rate
λ
and the mean
service rate
μ
## .
## 
State = number of jobs in the system
## 0
## 1
## 2
## J-1
## J
## J+1
## ...
λλλ  λλλ
μμ μ  μ μμ

## 31-12
©2010 Raj Jain www.rajjain.com
Results for M/M/1 Queue
Results for M/M/1 Queue
## 
Birth-death processes with
## 
Probability of
n
jobs in the system:

## 31-13
©2010 Raj Jain www.rajjain.com
Results for M/M/1 Queue(Cont)
Results for M/M/1 Queue(Cont)
## 
The quantity
λ
## /
μ
is called traffic intensity and is usually
denoted by symbol
ρ
## . Thus:
## 
n
is geometrically distributed.
Utilization of the server = Probability of having one or more jobs in the system:

## 31-14
©2010 Raj Jain www.rajjain.com
Results for M/M/1 Queue(Cont)
Results for M/M/1 Queue(Cont)
## 
Mean number of jobs in the system:
## 
Variance of the number of jobs in the system:

## 31-15
©2010 Raj Jain www.rajjain.com
Results for M/M/1 Queue(Cont)
Results for M/M/1 Queue(Cont)
## 
Probability of n or more jobs in the system:
## 
Mean response time (using the Little's law):
Mean number in the system = Arrival rate
## ×
Mean response time}
That is:

## 31-16
©2010 Raj Jain www.rajjain.com
Results for M/M/1 Queue(Cont)
Results for M/M/1 Queue(Cont)
## 
Cumulative distribution  function of the response time:
## 
The response time is exponentially distributed.
## ⇒
q-
percentile of the response time

## 31-17
©2010 Raj Jain www.rajjain.com
Results for M/M/1 Queue(Cont)
Results for M/M/1 Queue(Cont)
## 
Cumulative distribution function of the waiting time:
## 
This is a truncated exponential distribution. Its q-percentile  is given by:
## 
The above formula applies only if
q
is greater than
## 100(1-
ρ
## ).
All lower percentiles are zero.

## 31-18
©2010 Raj Jain www.rajjain.com
Results for M/M/1 Queue(Cont)
Results for M/M/1 Queue(Cont)
## 
Mean number of jobs in the queue:
## 
## Idle
## ⇒
there are no jobs in the system
## 
The time interval between two
successive idle intervals
## 
All results for
## M/M/1
queues including some for the busy
period are summarized in Box 31.1 in the book.

## 31-19
©2010 Raj Jain www.rajjain.com
## Example 31.2
## Example 31.2
## 
On a network gateway, measurements show that the packets arrive at a mean rate of 125 packets per  second (pps) and the gateway takes about two milliseconds to forward  them. Using  an M/M/1 model, analyze the gate
way. What is the probability
of buffer overflow if the gateway had only 13 buffers? How  many buffers do we need to keep packet loss below one packet per million?
## 
Arrival rate
λ
= 125 pps
## 
Service rate
μ
= 1/.002 = 500 pps
## 
## Gateway Utilization
ρ
## =
λ
## /
μ
## = 0.25
## 
Probability of n packets in the gateway =
## (1-
ρ
## )
ρ
n
## = 0.75(0.25)
n
## )

## 31-20
©2010 Raj Jain www.rajjain.com
Example 31.2(Cont)
Example 31.2(Cont)
## 
Mean Number of packets in the gateway =
## (
ρ
## /(1-
ρ
## ) = 0.25/0.75  = 0.33)
## 
Mean time spent in the gateway =
## ((1/
μ
## )/(1-
ρ
## )= (1/500)/(1-0.25)  = 2.66
milliseconds
## 
Probability of buffer overflow
## 
To limit the probability of loss to less than 10
## -6
## :
We need about ten buffers.

## 31-21
©2010 Raj Jain www.rajjain.com
Example 31.2(Cont)
Example 31.2(Cont)
## 
The last two results about buffer overflow are approximate.  Strictly speaking, the gateway should actually be modeled as a finite buffer
## M/M/1/B
queue.  However, since the utilization is
low and the number of buffers is far above  the mean queue length, the results obtained are a close approximation.

## 31-22
©2010 Raj Jain www.rajjain.com
## Summary
## Summary
## 
Birth-death processes: Compute probability of having n jobs in the system
## 
M/M/1 Queue: Load-independent => Arrivals and service do not depend upon the number in the system
λ
n
## =
λ, μ
n
## =
μ
## 
## Traffic Intensity:
ρ
## =
λ
## /
μ
## 
Mean Number of Jobs in the system =
ρ
## /(1-
ρ
## )
## 
## Mean Response Time = (1/
μ
## )/(1-
ρ
## )

## 31-23
©2010 Raj Jain www.rajjain.com
## Homework
## Homework
## 
Submit answers to modified Exercise 31.3
The average response time on a database system is
five
seconds.
During a one minute observation interval, the idle time on the system was measured to be
twelve
seconds. Using an
## M/M/1
model for the system, determine the following:
## ¾
a. System utilization
## ¾
b. Average service time per query
## ¾
c. Number of queries completed during the observation
interval
## ¾
d. Average number of jobs in the system
## ¾
e. Probability of number of jobs in the system being greater
than
## 10
## ¾
f.
## 90
-percentile response time
## ¾
g.
## 90
-percentile waiting time