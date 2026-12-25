# Bank Queuing Simulation: speaker script

Timing at 130 words per minute, from the speaker notes of Bank_Simulation.pptx.

## Farah: slides 1–10, the paper, what we did, the model and its data (about 4.2 min)

**1. Modeling and Simulation of a Bank Queuing System**

Good morning. Our mini-project is the paper Modeling and Simulation of a Bank Queuing System. We rebuilt its simulation in Python, checked it, and analysed the results with graphs and hypothesis tests. I am Farah and I present the paper. Abdallah explains our simulator, Moaaz shows how we checked it, and Ahmed presents the results.

**2. Outline of the talk**

We have six parts: the paper's problem, the model and its data, our simulator, how we checked it, and then the results, first as graphs and then as hypothesis tests.

**3. 1  Motivation: customers wait forty minutes**

The paper studies one bank branch in Malaysia. This is its Table 2: customers wait 39.47 minutes on average for a counter, and both counters are busy about eighty percent of the time. The manager wanted a shorter wait at a low cost. So which change helps most?

**4. 1  Motivation: what the authors did**

The authors observed the bank for one day, fitted distributions, and built the model in the commercial package WITNESS, shown here. It gave 129 customers against 134 real ones. Then they tested four changes with five runs each and chose alternative four.

**5. 1  Motivation: what the paper leaves open**

This is the paper's result, the mean wait after each change. Each value comes from only five runs, with no interval and no test, so we cannot tell if 9.07 and 9.89 minutes really differ. The new counter's speed and the cost are not given either.

**6. 1  What we did: the paper's study, step by step**

So this is our project. The top row is the paper, the bottom row is us, with the same six steps. We took their measured inputs and repeated the chi-squared test. Instead of WITNESS we wrote our own program in Python. We checked it with a formula, with a second program and against the paper. We ran a hundred days instead of five, and used graphs and t-tests. The result agrees with the paper: add a third counter and remove the table.

**7. 2  The model: customers, lines and counters**

This is the bank. Customers take a ticket until half past four. Type one is deposits and transfers, type two is prime-account customers, who are called first. Both wait in Q2 for counter 2 or counter 3.

Type three customers want information and go to the table until 12:15, then join Q2. Counter 2 closes at five and breaks down about every three hours; counter 3 stays until the bank is empty.

**8. 2  The four changes the paper tests**

These are the setups you will see in every result. A bar shows how long a counter is open, and red is what changes. One trains the tellers, so they are faster. Two opens a new counter, counter 1. Three also removes the service table: in III.a the new counter stays until five, in III.b only until one o'clock. Four has three counters, no table, and everybody stops at five.

**9. 2  The model: input data**

These are the inputs measured in that one day: exponential gaps for types one and three, a uniform gap for type two, exponential service at the counters, and about ten minutes at the table.

**10. 2  Input data: the chi-squared test**

Are the arrivals really exponential? The bars compare the paper's observed counts with the counts an exponential distribution expects. The chi-squared statistic is 10.96, the same as the paper's, and below the critical value 12.59 for six degrees of freedom. The p-value is 0.09. So we keep the null hypothesis: the data do not contradict exponential arrivals. Now Abdallah shows our simulator.

## Abdallah: slides 11–15, our simulator and the live page (about 2.9 min)

**11. 3  Our simulator: the event loop**

Thank you Farah. Our simulator is a discrete-event simulation in plain Python. Future events wait in a list sorted by time; we take the earliest and the clock jumps to it.

An arrival joins a line, a departure frees a counter, a breakdown or repair switches counter 2, and a closing time shuts something. After each event every free counter calls the next customer, type two first. We repeat until the bank is empty.

**12. 3  Example: one morning, event by event**

Here is the loop on one real day, day 59, from 10:20 to 10:45. Each row is one event and the bank right after it.

At 10:20 counter 2 breaks down and goes down at once; counter 3 serves alone, including a prime-account customer.

Twelve minutes after the breakdown counter 2 is repaired and both counters serve again.

A type three customer goes to the table, counter 2 breaks down again, and the line Q2 starts to form.

**13. 3  The system: what goes in**

We put the simulator behind a small app, so you can use it without seeing any code. On the left are the inputs, and they start with the paper's numbers. You pick today's bank or an alternative, set how fast each counter is and when it closes, open or close the table, and change the number of customers and the breakdowns.

**14. 3  The system running: the same day in two banks**

We press play. This is one day: today's bank on the left, alternative four on the right, and the same customers walk into both.

Each dot is a person waiting. Counter 2 breaks down before eleven and a line starts. At 12:15 the table closes and its customers join the line. Around four o'clock 32 people wait on the left and 6 on the right. At half past four the tickets stop and the lines empty. The last customer leaves today's bank at 18:25, and with three counters at 16:39. The mean wait is 42 minutes against 5.5. That is one day.

**15. 3  The system: what comes out**

Then we run a hundred days. The app gives every output as a mean with its 95 percent interval, next to today's bank with the same customers: the wait falls from 41 to 5 minutes. It also runs the paired t-test and gives the decision. Let me show it live. [live app] Now Moaaz shows how we checked it.

## Moaaz: slides 16–22, how we checked it, and today's bank (about 4.0 min)

**16. 4  Verification: the M/M/m special case**

Thank you Abdallah. Does the code do what the model says? We switch off shifts, priority, breakdowns and the table, and our own simulator becomes a plain M/M/m queue with an exact formula, Erlang-C. In all five test cases the formula falls inside our 95 percent interval, on the dashed line.

**17. 4  SimPy check: a second program agrees**

The formula only checks the plain queue. To check the full bank we built it a second time with the SimPy library, where every teller is a process. The two programs use different random numbers, so the samples are independent and we use the two-sample t-test. The null hypothesis is equal means. We keep it for all six setups; the smallest p is 0.09. A test that keeps H zero can simply lack data, so we also ran three thousand days: the largest gap is 0.4 minutes, inside its interval.

**18. 4  Little's law finds 141 customers in the paper**

Now the paper. It says its model had 129 customers a day; ours has 140. Who is right? Little's law can tell us. L equals lambda W, so the number of customers is L times the run length over W, and the paper prints L and W for every alternative. We add the eight customers of the table where it is open.

Five of the six tables give 141, the same as our simulation. For alternative four that works only if the run ended at 17:00. Alternative one is the odd one out, probably a misprint. So our customers match the paper's own results.

**19. 4  Validation: today's wait matches the paper**

Do the waits match? The paper's value is a mean of only five runs, so it is uncertain too, and the grey intervals show that. The t-test uses both uncertainties. The current bank agrees, p 0.92, and so does training. With a third counter our waits are about half of the paper's, and three of those four differ significantly. Next we look for the reason.

**20. 4  Is it a slow new teller?**

The paper never gives the new teller's speed; we assume 6.92 minutes. So we tried slower tellers. At eleven or twelve minutes our waits reach the paper's in two, three a and four. But three b only reaches 24 minutes against 32. So a slow teller can explain part of the gap, not all of it, and without the authors' model file we cannot prove it. Even with that teller, alternative four waits 11 minutes and not 41, so the advice stays.

**21. 5  Scatter diagrams: one day is one observation**

Before the results: what counts as one observation? A scatter diagram plots each value against the next. Customers one after another lie on a line: r one is 0.83. They wait together, so they are not independent.

Days one after another are scattered: r one is 0.05, inside the bound 0.20. Each day has its own random numbers, so days are independent, and every interval and test from here uses the hundred daily means.

**22. 5  Histogram: today's bank is slow and unpredictable**

The hundred daily means of the current bank, in ten bins. Days range from 5 to 140 minutes and are skewed. By the central limit theorem their mean is still close to normal, so the interval holds: 40.6 plus or minus 5.1 minutes, the bracket at the top. Now Ahmed compares the designs.

## Ahmed: slides 23–35, the designs compared in graphs and hypothesis tests (about 6.4 min)

**23. 5  Time series: with two counters the line grows all day**

The length of Q2 through the day, averaged over a hundred days. Today the line grows all day, because the customers bring 99 percent of the work two counters can do, and 111 percent once the table closes. It only shrinks after the tickets stop at 16:30. Training slows it, III.b helps only until one o'clock, and with three counters all day the line stays near two people.

**24. 5  Histograms: with IV most customers hardly wait**

Every customer's wait, 13,403 customers of all days together for the current bank. Both histograms are skewed: today the mean is 42 minutes but the median only 27, and 61 percent wait over fifteen minutes. With alternative four, 82 percent wait under ten minutes and only 12 percent over fifteen.

**25. 5  Statistics: six metrics for today's bank and IV**

The wait is not the only output. Here are six performance metrics, one value per day, a hundred days each: the mean with its 95 percent confidence interval, the standard deviation and the median. Today there are 9 people in line on average, the longest wait of the day is over two hours, and the last customer leaves at 18:40. With alternative four there is about one person in line and the bank is empty at 16:47. The standard deviations fall too, except for how busy the counters are.

**26. 5  Box plots: a third counter tames the bad days**

Each box is the hundred daily means of one alternative: lowest, quartiles, median and highest. The grey diamond is the paper's five-run mean. The current bank and III.b vary a lot. The three setups with a third counter all day are low and stable: the worst day with four is 34 minutes, against 140 today. Their boxes overlap, so we need a test to rank them.

**27. 5  Box plots: the other metrics tell the same story**

The same box plots for four more metrics. The line, the share of customers who wait over fifteen minutes and the closing time all look like the wait: high and spread out today and with three b, low with a third counter all day. On its worst day today's bank empties at 23:20. The third counter also brings the counters down from 91 to about 70 percent busy, and that free time is what absorbs a rush.

**28. 5  Confidence intervals: every metric, every setup**

The mean of each metric with its 95 percent confidence interval. The black intervals are today's bank and alternative four, and they are far apart in all six panels. The three setups with a third counter all day, two, three a and four, lie close together, so there we need the paired test.

**29. 6  Paired t-test: the third counter saves the most**

The headline first: today's bank against alternative four, 35 minutes less, p below 0.001. Day i has the same customers in every alternative, so we test the daily differences with the paired t-test. An interval that crosses zero means no significant difference. Training saves 15 minutes, and a third counter saves 22 more than training. Sending counter one home at 13:00 costs 14.

Removing the table is the close call: 0.8 minutes, p 0.018. With several tests that is not convincing, so we ran three thousand days: 0.73 plus or minus 0.12. It is real, but less than a minute. III.a and IV serve customers in the same way, so only the paid hours differ.

**30. 6  Paired t-tests: IV beats today on every metric**

The same paired t-test for all six metrics. The null hypothesis is always that both designs have the same mean. Against today's bank we reject it six times, with p below 0.001. Against alternative two, which keeps the table, alternative four is slightly worse, but for the longest wait and the closing time the test finds no difference, and the others differ by about 0.8 minutes or 2 percentage points. That is the price of closing the table.

**31. 6  Sample size: five days are not enough**

The paper used five runs. With five of our days the interval is plus or minus 17 minutes; with a hundred it is plus or minus 5. In our six hundred five-day experiments, alternative two beat III.a only 71 percent of the time, although it is truly better. So five runs cannot rank close alternatives.

**32. 6  Cost: 3 staff hours save 79 customer hours**

The paper names cost but gives no numbers, so we count hours. Today the bank pays 20 staff hours a day and customers wait 91 hours. Alternative four adds 3 staff hours and removes 79 hours of waiting.

II is less than a minute faster but needs 2.6 more staff hours for the table. III.a and IV are practically tied. And if the bank cannot pay any more hours, III.b halves the waiting with the staff hours of today. So we support the paper: a third counter and no table.

**33. Summary: a third counter and no table**

To conclude, here are all six setups. A third counter all day cuts the wait from about 41 to 5 minutes, and the paired tests confirm it. Keeping the table saves less than a minute more, so we support the paper's choice. Today's bank matches the paper; the three-counter waits are lower than the paper's, and a slow new teller explains only part of that. Two limits: all the data come from one observed day, and the new counter's speed is our assumption. Thank you.

**34. References**

These are our sources.

**35. Thank you Questions**

Thank you. We are happy to take questions.

Total: 2272 words, about 17.5 minutes.