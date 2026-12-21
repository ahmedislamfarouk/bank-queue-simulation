# Bank Queuing Simulation: speaker script

Timing at 130 words per minute, from the speaker notes of Bank_Simulation.pptx.

## Farah: slides 1–8, the paper and its data (about 3.0 min)

**1. Modeling and Simulation of a Bank Queuing System**

Good morning. Our mini-project is the paper Modeling and Simulation of a Bank Queuing System. We rebuilt its simulation in Python, checked it, and analysed the results with graphs and hypothesis tests. I am Farah and I present the paper. Abdallah shows our simulator, and Ahmed presents the results.

**2. Outline of the talk**

We have six parts: the paper's problem, the model and its data, our simulator, how we checked it, and then the results, first as graphs and then as hypothesis tests.

**3. 1  Motivation: customers wait forty minutes**

The paper studies one bank branch in Malaysia. This is its Table 2: customers wait 39.47 minutes on average for a counter, and both counters are busy about eighty percent of the time. The manager wanted a shorter wait at a low cost. So which change helps most?

**4. 1  Motivation: what the authors did**

The authors observed the bank for one day, fitted distributions, and built the model in the commercial package WITNESS, shown here. It gave 129 customers against 134 real ones. Then they tested four changes with five runs each and chose alternative four.

**5. 1  Motivation: what the paper leaves open**

This is the paper's result, the mean wait of each alternative. Each value comes from only five runs, with no interval and no test, so we cannot tell if 9.07 and 9.89 minutes really differ. The new counter's speed and the cost are not given either. So we rebuilt the model, ran a hundred days per alternative, and tested the results.

**6. 2  The model: customers, lines and counters**

This is the bank. Customers take a ticket until half past four. Type one is deposits and transfers, type two is prime-account customers, who are called first. Both wait in Q2 for counter 2 or counter 3.

Type three customers want information and go to the table until 12:15, then join Q2. Counter 2 closes at five and breaks down about every three hours; counter 3 stays until the bank is empty.

**7. 2  The model: input data**

These are the inputs measured in that one day: exponential gaps for types one and three, a uniform gap for type two, exponential service at the counters, and about ten minutes at the table.

**8. 2  Input data: the chi-squared test**

Are the arrivals really exponential? The bars compare the paper's observed counts with the counts an exponential distribution expects. The chi-squared statistic is 10.96, the same as the paper's, and below the critical value 12.59 for six degrees of freedom. So we keep the null hypothesis: the arrivals are exponential. Now Abdallah will show our simulator.

## Abdallah: slides 9–18, our simulator, its code and how we checked it (about 5.1 min)

**9. 3  Our simulator: the event loop**

Thank you Farah. Our simulator is a discrete-event simulation in plain Python. Future events wait in a list sorted by time; we take the earliest and the clock jumps to it.

An arrival joins a line, a departure frees a counter, a breakdown or repair switches counter 2, and a closing time shuts something. After each event every free counter calls the next customer, type two first. We repeat until the bank is empty.

**10. 3  Code: the event list and the clock**

This is the heart of the code, shortened, with its real line numbers.

One. push books an event on a heap, so the earliest is always on top.

Two. The loop pops the earliest event and the clock jumps to its time.

Three. An arrival joins its line: the table line, the priority line, or Q2.

Four. It books the next arrival of its type, but only before 16:30.

Five. Then every free counter calls the next customer.

**11. 3  Code: who is called next**

This function decides who is served next.

One. A counter that broke down during a service goes down now that it is free, for twelve minutes.

Two. Prime-account customers are taken first, otherwise the first in Q2, and the wait from the ticket to this call is recorded. It is the number the whole study is about.

Three. The service time is drawn and the departure is booked.

Four. Free counters call in random order, as in a real branch.

**12. 3  Example: one morning, event by event**

Here is the loop on one real day, day 59, from 10:20 to 10:45. Each row is one event and the bank right after it.

At 10:20 counter 2 breaks down and goes down at once; counter 3 serves alone, including a prime-account customer.

Twelve minutes after the breakdown counter 2 is repaired and both counters serve again.

A type three customer goes to the table, counter 2 breaks down again, and the line Q2 starts to form.

**13. 3  Code: same customers, many days**

Two more pieces turn one day into a statistical study.

One. Each day has one random stream for arrivals and one for services, so every alternative sees the same customers. These are common random numbers.

Two. ci gives the mean and the half-width of its 95 percent interval with Student's t.

Three. replicate runs a hundred days and reports every output this way.

**14. 4  Verification: the M/M/m special case**

Does the code do what the model says? With shifts, priority, breakdowns and the table switched off, the bank is a plain M/M/m queue with an exact formula, Erlang-C. In all five test cases the formula falls inside our 95 percent interval, on the dashed line.

**15. 4  Code: the same bank again in SimPy**

To check the full bank, we built it a second time with the SimPy library, where every teller is a process. It shares no code with our simulator and uses other random numbers.

One. A teller waits for a customer, a breakdown alarm, or its closing time, whichever comes first.

Two. It records the customer's wait.

Three. It serves and loops back.

**16. 4  Our model against SimPy: two-sample t-test**

Do the two implementations agree? Each bar is a mean with its 95 percent interval, a hundred days each. The samples are independent, so we use the two-sample t-test with the null hypothesis that the means are equal. Every p-value is above five percent, the smallest 0.07, so we keep it for all six setups. A coding mistake would have to be made twice to survive this.

**17. 4  Validation: one-sample t-test against the paper**

Does our model reproduce the paper? The dots are our means with 95 percent intervals, the diamonds the paper's values. The null hypothesis is that our true mean equals the paper's. The current bank matches, p 0.59, and so does training. Every setup with a third counter is rejected: our waits are about half of the paper's.

**18. 4  Why the three-counter results differ**

Why half? The paper never gives the new counter's speed; we assumed 6.92 minutes, the mean of the other two. With a slower new teller the wait grows, and at twelve minutes per customer we get 9.1 minutes, right at the paper's 9.07. The ranking does not change. Now Ahmed presents the results.

## Ahmed: slides 19–31, the results in graphs and hypothesis tests (about 4.7 min)

**19. 5  Scatter diagrams: what is one observation**

Thank you Abdallah. First, what counts as one observation? A scatter diagram plots each value against the next. Customers one after another lie on a line: r one is 0.83. They wait together, so they are not independent.

Days one after another are scattered: r one is 0.06, inside the bound 0.20. Days are independent, so every interval and test from here uses the hundred daily means.

**20. 5  Histogram of 100 days and the mean**

The hundred daily means of the current bank, in ten bins. Days range from 6 to 140 minutes and are skewed. By the central limit theorem their mean is still close to normal, so the interval holds: 40.9 plus or minus 5.1 minutes, the bracket at the top.

**21. 5  Time series plot: the line over the day**

The length of Q2 through the day, averaged over a hundred days. Today the line grows all day, because two counters are 99 percent busy, and only shrinks after the tickets stop at 16:30. Training slows it, III.b helps only until one o'clock, and with three counters all day the line stays near two people.

**22. 5  Histograms of every wait**

Every customer's wait, 13,403 customers for the current bank. Both histograms are skewed: today the mean is 42 minutes but the median only 27, and 62 percent wait over fifteen minutes. With alternative four, 82 percent wait under ten minutes and only 11 percent over fifteen.

**23. 5  Box plots: six alternatives, 100 days each**

Each box is the hundred daily means of one alternative: lowest, quartiles, median and highest. The grey diamond is the paper's five-run mean. The current bank and III.b vary a lot. The three setups with a third counter all day are low and stable, and their boxes overlap, so we need a test to rank them.

**24. 6  Paired t-test: which changes matter**

Which changes really matter? Day i has the same customers in every alternative, so we test the daily differences with the paired t-test. An interval that crosses zero means no significant difference. Training saves 15 minutes and the third counter another 21, both p below 0.001. Keeping counter one all afternoon saves 15 more. But removing the table changes nothing, p 0.053, and III.a and IV are identical every day. So II and IV wait the same, and cost decides.

**25. 6  How many days are enough**

The paper used five runs. With five of our days the interval is plus or minus 17 minutes; with a hundred it is plus or minus 5. With five days even the paired test cannot tell II from III.a, p 0.76. So the paper could not rank its close alternatives.

**26. 6  More customers**

What if the bank gets busier? With ten and twenty percent more customers the current bank goes from 41 to 86 minutes, while alternative four only goes to 12. The recommendation holds.

**27. 6  Staff time and waiting**

Since II and IV wait the same, cost decides. Today the bank pays 20 staff hours a day and customers wait 91 hours. Alternative four adds 3 staff hours and removes 79 hours of waiting. II waits the same but pays more for the table. So we agree with the paper: alternative four.

**28. Live demo: try it yourself**

We also built a version that runs in any browser. You pick an alternative, change the tellers, the table or the number of customers, play one day, or run a hundred days. Let me show it. If the network fails, the same demo is in the repository as a video.

**29. Summary**

To conclude. The input data pass the chi-squared test, our simulator matches the exact formula, SimPy and the paper's current bank. One day is one observation. A third counter cuts the wait from about forty to five minutes, II and IV cannot be told apart, so the cheaper IV wins. And five runs are too few to rank close alternatives. Thank you.

**30. References**

These are our sources.

**31. Thank you Questions**

Thank you. We are happy to take questions.

Total: 1661 words, about 12.8 minutes.