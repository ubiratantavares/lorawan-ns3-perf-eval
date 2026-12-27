

# **Random-Number Generation** 

©2010 Raj Jain www.rajjain.com 

26-1 



<!-- Start of picture text -->
Overview<br><!-- End of picture text -->



- Desired properties of a good generator 

- � Linear-congruential generators 

- Tausworthe generators 

- Survey of random number generators 

- Seed selection 

- Myths about random number generation 

©2010 Raj Jain www.rajjain.com 

26-2 



### **Random-Number Generation** 

- Random Number = Uniform (0, 1) 

- Random Variate = Other distributions 

- = Function(Random number) 

©2010 Raj Jain www.rajjain.com 

26-3 

**A Sample Generator** xn = f(xn�1, xn�2, ...) For example, xn = 5xn�1 + 1 mod 16 口 Starting with x0=5: x1 = 5(5) + 1 mod 16 = 26 mod 16 = 10 The first 32 numbers obtained by the above procedure 10, 3, 0, 1, 6, 15, 12, 13, 2, 11, 8, 9, 14, 7, 4, 5 10, 3, 0, 1, 6, 15, 12, 13, 2, 11, 8, 9, 14, 7, 4, 5. By dividing x's by 16: 0.6250, 0.1875, 0.0000, 0.0625, 0.3750, 0.9375, 0.7500, 0.8125,  0.1250, 0.6875, 0.5000, 0.5625, 0.8750, 0.4375, 0.2500, 0.3125, 0.6250,   0.1875, 0.0000, 0.0625, 0.3750, 0.9375, 0.7500, 0.8125, 0.1250, 0.6875, 0.5000, 0.5625, 0.8750, 0.4375, 0.2500, 0.3125. 

©2010 Raj Jain www.rajjain.com 

26-4 

### **Terminology** 

口 **Seed** = _x0_ 口 **Pseudo-Random** : Deterministic yet would pass randomness tests 



<!-- Start of picture text -->
口 Fully Random: Not repeatable<br>0<br>Cycle length ,  Tail ,  Period<br>Seed<br>4<br>← Tail Cycle length<br>Period<br>©2010 Raj Jain www.rajjain.com<br>26-5<br><!-- End of picture text -->



<!-- Start of picture text -->
©2010 Raj Jain www.rajjain.com<br><!-- End of picture text -->



### **Desired Properties of a Good Generator** 

- It should be efficiently computable. 

- The period should be large. 

- The successive values should be independent and uniformly distributed 

©2010 Raj Jain www.rajjain.com 

26-6 



### **Types of Random-number Generators** 

- Linear congruential generators 

- Tausworthe generators 

- Extended Fibonacci generators 

- Combined generators 

©2010 Raj Jain www.rajjain.com 

26-7 



### **Linear-Congruential Generators** 

- Discovered by D. H. Lehmer in 1951 

- The residues of successive powers of a number have good randomness properties. 



Equivalently, 



- _a_ = multiplier 

_m_ = modulus 

©2010 Raj Jain www.rajjain.com 

26-8 

**Linear-Congruential Generators (Cont)** Lehmer's choices: _a_ = 23 and _m_ = 10<sup>8</sup> +1 Good for ENIAC, an 8-digit decimal machine. 口 Generalization: xn = axn�1 + b mod m 

口 Can be analyzed easily using the theory of congruences ⇒ Mixed Linear-Congruential Generators or Linear-Congruential Generators (LCG) 

> 口 Mixed = both multiplication by _a_ and addition of _b_ 

©2010 Raj Jain www.rajjain.com 

26-9 



### **Selection of LCG Parameters** 

- _a, b_ , and _m_ affect the period and autocorrelation 

- The modulus _m_ should be large. 

- The period can never be more than _m._ 

- For mod _m_ computation to be efficient, _m_ should be a power of 2 ⇒ Mod _m_ can be obtained  by truncation. 

©2010 Raj Jain www.rajjain.com 

26-10 



### **Selection of LCG Parameters (Cont)** 

- If _b_ is nonzero, the maximum possible period _m_ is 

- obtained if and only if: 

- Integers _m_ and _b_ are relatively prime, that is, have no common factors other than 1. 

- Every prime number that is a factor of _m_ is also a  factor of _a_ -1. 

- If integer _m_ is a multiple of 4, _a_ -1 should be a  multiple of 4. 

- Notice that all of these conditions are met if _m=2_<sup>_k_</sup> , a = 4c + 1, and _b_ is odd. Here, _c, b_ , and _k_ are positive integers. 

©2010 Raj Jain www.rajjain.com 

26-11 

### **Period vs. Autocorrelation** 

> 口 A generator that has the maximum possible period is called a full-period generator. xn = (234 + 1)xn�1 + 1 mod 235 xn = (218 + 1)xn�1 + 1 mod 235 

- 口 Lower autocorrelations between successive numbers are preferable. 

- 口 Both generators have the same full period, but the first one has a correlation of 0.25 between _xn-1_ and _xn_ ,  whereas the second one has a negligible correlation of less than 2<sup>-18</sup> 

©2010 Raj Jain www.rajjain.com 

26-12 

**Multiplicative LCG** 口 Multiplicative LCG: _b_ =0 xn = axn�1 mod m 

> 口 Two types: _m = 2_<sup>_k_</sup> _m_ ≠ _2_<sup>_k_</sup> 

©2010 Raj Jain www.rajjain.com 

26-13 



### **Multiplicative LCG with m=2**<sup>**k**</sup> 

� _m_ = 2<sup>_k_</sup> ⇒ trivial division 

   - ⇒ Maximum possible period _2_<sup>_k-2_</sup> 

- Period achieved if multiplier a is of the form 8 _i_ § 3, 

- and the initial seed is an odd integer 

- One-fourth the maximum possible may not be too small 

- Low order bits of random numbers obtained using multiplicative LCG's with _m=2_<sup>_k_</sup> have a cyclic pattern 

©2010 Raj Jain www.rajjain.com 

26-14 

**Example 26.1a** xn = 5xn�1 mod 25 

> 口 Using a seed of _x_ 0=1: 5,  25,  29,  17,  21,  9,  13,  1,  5,… Period = 8 = 32/4 

> 口 With _x_ 0 = 2, the sequence is:  10,  18,  26,  2,  10,… Here, the period is only 4. 

©2010 Raj Jain www.rajjain.com 

26-15 

**Example 26.1b** Multiplier not of the form 8i ± 3: xn = 7xn�1 mod 25 

> 口 Using a seed of x0 = 1, we get the sequence: 7, 17,  23,  1,  7,… 

0 The period is only 4 

©2010 Raj Jain www.rajjain.com 

26-16 



### **Multiplicative LCG with m ≠ 2**<sup>**k**</sup> 

- Modulus _m_ = prime number 

With a proper multiplier _a_ , period = _m-_ 1 

Maximum possible period = _m_ 

- If and only if the multiplier a is a _primitive root_ of the modulus _m_ 

- _a_ is a primitive root of _m_ if and only if _a_<sup>_n_</sup> mod _m_ ≠ 1 for _n =_ 1, 

- 2, _…, m-_ 2. 

©2010 Raj Jain www.rajjain.com 

26-17 



### **Example 26.2** 



� Starting with a seed of _x0_ =1: 

1, 3, 9, 27, 19, 26, 16, 17, 20, 29, 25, 13, 8, 24, 10, 30, 28, 22, 4, 12, 5, 15, 14, 11, 2, 6,  18, 23, 7, 21, 1, … 

The period is 30 

⇒ 3 is a primitive root of 31 

- With a multiplier of _a_ = 5: 1, 5, 25, 1,… 

- The period is only 3 ⇒ 5 is not a primitive root of 31 



- Primitive roots of 31= 3, 11, 12, 13, 17, 21, 22, and 24. 

©2010 Raj Jain www.rajjain.com 

26-18 

### **Schrage's Method** 

PRN computation assumes: 

No round-off errors, integer arithmetic and no overflows ⇒ **C** an't do it in BASIC Product a _xn-_ 1 > Largest integer ⇒ Overflow 口 Identity: ax mod m = g(x) + mh(x) Where: g(x) = a(x mod q) � r(x div q) And: h(x) = (x div q) � (ax div m) Here, q = m div  a, r = m mod  a `A div  B' = dividing A by B and truncating the result. 1 For all x's in the range 1, 2, …, m-1, computing g(x) involves numbers less than m-1. 

If r < q,  h(x) is either 0 or 1, and it can be inferred from g(x); h(x) is 1 if and only if g(x) is negative. 

©2010 Raj Jain www.rajjain.com 

26-19 

**Example 26.3** xn = 75xn�1 mod (231 � 1) 

2<sup>31</sup> -1 = 2147483647 = prime number 

7<sup>5</sup> = 16807 is one of its 534,600,000 primitive roots 

The product a _xn-1_ can be as large as  16807 × 2147483647 ≈ 1.03 × 2<sup>45</sup> . 

> 口 Need 46-bit integers a 16807 

m 

2147483647 

   - m div a = 2147483647 div 16807 = 12773 

   - q r m mod a = 2147483647 mod 16807 = 2836 

- 口 For a correct implementation, _x0_ = 1 ⇒ x _10000_ = 1,043,618,065. 

©2010 Raj Jain www.rajjain.com 

26-20 



**Generator Using Integer Arithmetic** FUNCTION Random(VAR x:INTEGER) : REAL; 

CONST a = 16807; (* Multiplier *) m = 2147483647; (* Modulus *) q = 127773; (* m div a *) r = 2836; (*    *) VAR x_div_q, x_mod_q, x_new: INTEGER; 

BEGIN x_div_q := x DIV q; x_mod_q := x MOD q; x_new := a*x_mod_q - r*x_div_q; IF x_new > O THEN x := x_new ELSE x := x_new + m; Random := x/m; END; 

©2010 Raj Jain www.rajjain.com 

26-21 



## **Generator Using Real Arithmetic** :U :  )E DLE 

CONST 

a = 16807.0D0; (* Multiplier *) m =2147483647.0D0; (* Modulus *) q = 127773.0D0; (* m div a *) r = 2836.0D0; (*    *) 

VAR x_div_q, x_mod_q, x_new: DOUBLE; 

BEGIN x_div_q := TRUNC(x/q); x_mod_q := x-q*x_div_q; x_new := a*x_mod_q - r*x_div_q; IF x_new > O.ODO THEN x := x_new ELSE x := x_new + m; Random := x/m; END; 

©2010 Raj Jain www.rajjain.com 

26-22 

### **Tausworthe Generators** 

- 口 Need long random numbers for cryptographic applications 

- 口 Generate random sequence of binary digits (0 or 1) 

- 口 Divide the sequence into strings of desired length 

- 口 Proposed by Tausworthe (1965) bn = cq�1bn�1 ⊕ cq�2bn�2 ⊕ cq�3bn�3 ⊕ ··· ⊕ c0bn�q 

- Where ci and bi are binary variables with values of 0 or 1, and ⊕ is the exclusive-or (mod 2 addition) operation. 

- 口 Uses the last _q_ bits of the sequence ⇒ autoregressive sequence of order _q_ or AR( _q_ ). 

- 口 An AR( _q_ ) generator can have a maximum period of 2<sup>_q_</sup> -1. 

©2010 Raj Jain www.rajjain.com 

26-23 

### **Tausworthe Generators (Cont)** 

_D_ = delay operator such that Db(n) = b(n + 1) Dªb(i � q) = cq�1Dα�1b(i � q) + cq�2Dq�2b(i � q) + · . · + c0b(i � q) mod 2 D9 � cq�1Dα�1 � cq�2Da�2 � . . . � c0 = 0 mod 2 Da + cq�1D9�1 + cq�2Dq�2 + . . · + c0 = 0 mod 2 **Characteristic polynomial:** xα + cq�1x9�1 + cq�2xα�2 + . . . + c0 The period is the  smallest positive integer _n_ for which _x_<sup>_n_</sup> -1 is divisible by the characteristic  polynomial. 

- 0 The maximum possible period with a polynomial of order _q_ is 2<sup>_q_</sup> -1. The polynomials that give this period are called **primitive polynomials** . 

©2010 Raj Jain www.rajjain.com 

26-24 

### **Example 26.4** 

_x_<sup>7</sup> _+x_<sup>3</sup> _+_ 1 Using _D_ operator in place of _x:_ D7b(n) + D3b(n) + b(n) = 0 mod 2 Or: bn+7 + bn+3 + bn = 0 mod 2 n = 0, 1, 2, . . . Using the exclusive-or operator bn+7 ⊕ bn+3 ⊕ bn = 0 n = 0, 1, 2, . . . Or: bn+7 = bn+3 ⊕ bn n = 0, 1, 2, . . . Substituting _n_ -7 for _n_ : bn = bn�4 ⊕ bn�7 n = 7, 8, 9, . . . 

©2010 Raj Jain www.rajjain.com 

26-25 

### **Example 26.4 (Cont)** 

> 口 Starting with _b0 = b1 =_ L _= b6_ = 1: b7<sup>= b3 ⊕ b0 = 1 ⊕ 1 = 0</sup> bs b4 ⊕ b1 = 1⊕1 = 0 b9 b5⊕ b2 =1⊕1 = 0 b10 = b6 ⊕ b3 = 1 ⊕ 1 = 0 b11 b7 ⊕ b4 = 0 ⊕ 1 = 1 

> 口 The complete sequence is: 

1111111 0000111 0111100 1011001 0010000 0010001 0011000 1011101  0110110  0000110 0110101 0011100 1111011 0100001 0101011 1110100 1010001  1011100 <u>0111111 1000011 1000000.</u> 口 Period = 127 or 2<sup>7</sup> -1 bits ⇒ The polynomial _x_<sup>7</sup> _+x_<sup>3</sup> +1 is a primitive polynomial. 

©2010 Raj Jain www.rajjain.com 

26-26 



### **Combined Generators** 

1. Adding random numbers obtained by two or more generators. _w_ n=( _x_ n+ _y_ n) mod _m_ 

For example, L'Ecuyer (1986): xn = 40014xn�1 mod 2147483563 

yn = 40692yn�1 mod 2147483399 

This would produce: wn = (xn � yn) mod 2147483562 Period = 2.3 × 10<sup>18</sup> 

©2010 Raj Jain www.rajjain.com 

26-41 



### **Combined Generators (Cont)** 

Another Example: For 16-bit computers: wn = 157wn�1 mod 32363 xn = 146xn�1 mod 31727 yn = 142yn�1 mod 31657 

Use: 

vn = (wn � xn + yn) mod 32362 This generator has a period of 8.1 × 10<sup>12</sup> . 

©2010 Raj Jain www.rajjain.com 

26-42 



### **Combined Generators (Cont)** 

2. Exclusive-or random numbers obtained by two or more generators. 

3. Shuffle. Use one sequence  as an index to decide which of several numbers generated by the second sequence should be returned. 

©2010 Raj Jain www.rajjain.com 

26-43 



### **Combined Generators (Cont)** 

� Algorithm M: 

a) Fill an array of size, say, 100. b) Generate a new _yn_ (between 0 and _m_ -1) c) Index _i_ = _1_ +100 _yn_ / _m_ 

_d) i_ th element of the array is returned as the next random number e) A new value of _xn_ is generated and stored in the _i_ th location 

©2010 Raj Jain www.rajjain.com 

26-44 



### **Survey of Random-Number Generators** 

- A currently popular multiplicative LCG is: 



   - Used in: 

         - SIMPL/I system (IBM 1972), 

         - APL system from IBM (Katzan 1971), 

         - PRIMOS operating system from Prime Computer (1984), and 

         - Scientific library from IMSL (1980) 

   - 2<sup>31</sup> -1 is a prime number and 7<sup>5</sup> is a primitive root of it 

      - ⇒ Full period of 2<sup>31</sup> -2. 

- This generator has been extensively analyzed and shown to be good. 

- Its low-order bits are uniformly distributed. 

©2010 Raj Jain www.rajjain.com 

26-45 

### **Survey of RNG’s (Cont)** 

Fishman and Moore (1986)'s exhaustive search of m=2<sup>31</sup> -1: xn = 48271xn�1 mod (231 � 1) xn = 69621xn�1 mod (231 � 1) 

> 口 SIMSCRIPT II.5 and in DEC-20 FORTRAN: xn = 630360016xn�1 mod (231 � 1) 

©2010 Raj Jain www.rajjain.com 

26-46 



### **Survey of RNG’s (Cont)** 

- ``RANDU'' (IBM 1968): Very popular in the 1960s: 



- Modulus and the multiplier were selected primarily to facilitate easy computation. 

- Multiplication by 2<sup>16</sup> +3=65539 can be easily accomplished 

- by a few shift and add  instructions. 

- Does not have a full period and has been shown to be 

- flawed in many respects. 

- Does not have good randomness properties (Knuth, p 173). 

- Triplets lie on a total of 15 planes 

   - ⇒ Unsatisfactory three-distributivity 

- Like all LCGs with m=2<sup>k</sup> , the lower order bits of this generator have a small period.  RANDU is no longer used 

©2010 Raj Jain www.rajjain.com 

26-47 



### **Survey of RNG’s (Cont)** 

- Analog of RANDU for 16-bit microprocessors: 



   - This generator shares all known problems  of RANDU 

   - Period = only a few thousand numbers 

      - ⇒ not suitable for any serious simulation study 

- University of Sheffield Pascal system for Prime Computers: 



- 16807 ≠ 8i § 3 ⇒ Does not have the maximum possible period of  2<sup>31</sup> -2. 

- Used with a shuffle technique in the subroutine UNIFORM of the SAS statistical package 

©2010 Raj Jain www.rajjain.com 

26-48 

**Survey of RNG’s (cont)** 口 SIMULA on UNIVAC uses the following generator: xn = 513xn�1 mod 235 

Has maximum possible period of 2<sup>33</sup> ,  Park and Miller (1988) claim that it does not have good randomness properties. 

> 口 The UNIX operating system: xn = (1103515245xn�1 + 12345) mod 232 Like all LCGs with _m_ =2<sup>_k_</sup> , the binary representation of _xn_ 's has a cyclic bit pattern 

©2010 Raj Jain www.rajjain.com 

26-49 



### **Seed Selection** 

- **Multi-stream simulations** : Need more than one random stream 

   - Single queue ⇒ Two streams 

      - = Random arrival and random  service times 

1. Do not use zero.  Fine for mixed LCGs. But multiplicative LCG or a Tausworthe LCG will stick at zero. 

2. Avoid even values. For  multiplicative LCG with modulus _m_ =2<sup>_k_</sup> , the seed should be odd.  Better to avoid generators that have too many conditions on seed values or whose performance (period and randomness)  depends upon the seed value. 

3. Do not subdivide one stream. 

©2010 Raj Jain www.rajjain.com 

26-50 



### **Seed Selection (Cont)** 

4. Do not generate successive seeds: _u_ 1 to generate inter-arrival times, _u_ 2 to generate service time ⇒ Strong correlation 

5. Use non-overlapping streams. Overlap ⇒ Correlation, e.g., Same seed ⇒ same stream 

6. Reuse seeds in successive replications. 

7. Do not use random seeds: Such as the time of day. Can't reproduce. Can't guaranteed non-overlap. 

8. Select {uo, u100,000, u200,000, .} c(an � 1) 

xn = a x0 + mod m a� 1 

©2010 Raj Jain www.rajjain.com 

26-51 



**Table of Seeds** xn = 75xn�1 mod (231 � 1) x100000i x100000(i+1) x100000(i+2) x100000(i+3) 1 46,831,694 1,841,581,359 1,193,163,244 727,633,698 933,588,178 804,159,733 1,671,059,989 1,061,288,424 1,961,692,154 1,227,283,347 1,171,034,773 276,090,261 1,066,728,069 209,208,115 554,590,007 721,958,466 1,371,272,478 675,466,456 1,095,462,486 1,808,217,256 2,095,021,727 1,769,349,045 904,914,315 373,135,028 717,419,739 881,155,353 1,489,529,863 1,521,138,112 298,370,230 1,140,279,430 1,335,826,707 706,178,559 110,356,601 884,434,366 962,338,209 1,341,315,363 709,314,158 591,449,447 431,918,286 851,767,375 606,179,079 1,500,869,201 1,434,868,289 263,032,577 753,643,799 202,794,285 715,851,524 

©2010 Raj Jain www.rajjain.com 

26-52 

### **Myths About Random-Number Generation** 



_1. A complex set of operations leads to random results_ .  It is better to use simple operations that can be analytically evaluated for randomness. 

_2. A single test, such as the chi-square test, is sufficient to test the goodness of a random-number generator._ The sequence 0,1,2,..., _m_ -1  will pass the chi-square test with a perfect score, but will fail the run test ⇒ Use as many tests as possible. 

_3. Random numbers are unpredictable_ .  Easy to compute the parameters, _a_ , _c_ , and _m_ from a few numbers ⇒ LCGs are unsuitable for cryptographic applications 

©2010 Raj Jain www.rajjain.com 

26-53 

### **Myths (Cont)** 

_4. Some seeds are better than others_ . May be true for some. xn = (9806xn�1 + 1) mod (217 � 1) 

Works correctly for all seeds except _x0_ = 37911 Stuck at _xn_ = 37911 forever 

A Such generators should be avoided. 

A Any _nonzero_ seed in the valid range should produce an equally good sequence. 

For some, the seed should be odd. 

Generators whose  period or randomness depends upon the seed should not be used, since an unsuspecting user may not remember to follow all the guidelines. 

©2010 Raj Jain www.rajjain.com 

26-54 

### **Myths (Cont)** 

5. _Accurate implementation is not important_ . 

RNGs must be implemented without any overflow or truncation For example, xn = 1103515245xn�1 + 12345 mod 231 In FORTRAN: 1(+ 1-x = x 

- Y The AND operation is used to clear the sign bit Straightforward multiplication above will produce overflow. 

- _6. Bits of successive words generated by a random-number generator are equally randomly distributed_ . 

   - A If an algorithm produces _l_ -bit wide random numbers, the randomness is guaranteed only when all _l_ bits are used to form successive random numbers. 

©2010 Raj Jain www.rajjain.com 

26-55 



**Example 26.7** xn = (25173xn�1 + 13849) mod 216 

n xn Notice that: Decimal Binary a) Bit 1 (the least 1 25,173 01100010 01010101 significant bit) is always 2 12,345 00110000 00111001 1. 3 54,509 11010100 11101101 4 27,825 01101100 10110001 b) Bit 2 is always 0. 5 55,493 11011000 11000101 c) Bit 3 alternates between 6 25,449 01100011 01101001 1 and 0, thus, it has a 7 13,277 00110011 11011101 cycle of length 2. 8 53,857 11010010 01100001 9 64,565 11111100 00110101 d) Bit 4 follows a cycle 10 1945 00000111 10011001 (0110) of length 4. 11 6093 00010111 11001101 e) Bit 5 follows a cycle 12 24,849 01100001 00010001 (11010010) of length 8. 13 48,293 10111100 10100101 

©2010 Raj Jain www.rajjain.com 

26-56 



### **Example 26.7 (Cont)** 

- The least significant bit is either always 0 or always 1. 

- The _l_ th bit has a period at most 2<sup>_l_</sup> . ( _l_ =1 is the least significant bit) 

- For all mixed LCGs with _m_ =2<sup>_k_</sup> : 

   - The _l_ th bit has a period at most 2<sup>_l_</sup> . 

   - In general, the high-order bits are more randomly distributed than the low-order bits. 

      - ⇒ Better to take the  high-order _l_ bits than the low-order _l_ bits. 

©2010 Raj Jain www.rajjain.com 

26-57 



### **Summary** 



- Pseudo-random numbers are used in simulation for repeatability, non-overlapping sequences, long cycle 

- It is important to implement PRNGs in integer arithmetic without overflow => Schrage’s method 

- For multi-stream simulations, it is important to select seeds that result in non-overlapping sequences 

- Two or more generators can be combined for longer cycles 

- Bits of random numbers may not be random 

©2010 Raj Jain www.rajjain.com 

26-58 



### **Homework** 

� Submit answer to Exercise 26.5. Submit code and report x20,000 

©2010 Raj Jain www.rajjain.com 

26-59 



### **Exercise 26.5** 

Implement the following LCG using Schrage's method to avoid overflow: xn = 40014xn�1 mod 2147483563 

Using a seed of _x_ 0=1, determine _x_ 10000. 

©2010 Raj Jain www.rajjain.com 

26-64 

