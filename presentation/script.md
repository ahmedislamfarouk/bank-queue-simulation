# Bank Queuing Simulation: speaker script

Timing at 130 words per minute, from the speaker notes of Bank_Simulation.pptx.

## Farah: slides 1–7, the paper and its data (about 3.7 min)

**1. Bank Queuing Simulation**

Good morning. Our mini-project is about a paper that simulates the queue in a bank. We rebuilt the paper's simulation ourselves in Python, we checked it, and then we used it to test the paper's suggestions with proper statistics. I am Farah and I will present the paper and its data. Abdallah will show how our simulation works and how we checked it, and Ahmed will present the results.

**2. Outline**

We have six parts. The paper. The bank and the data the authors collected. How our simulation works. How we checked it. The results. And a short conclusion.

**3. The Paper**

The paper is from the 2013 IEEE conference on computational intelligence, modelling and simulation. The authors studied one bank branch in Johor Bahru, Malaysia. Customers waited about forty minutes for a counter, and the manager wanted that reduced. The authors observed the bank for one day, built a model in the WITNESS simulation package, checked that it gives about the same number of customers as the real bank, and then tested four changes with five runs each. They chose the fourth change.

**4. The Bank**

This is the bank. Customers take a ticket at the machine, which stops at half past four. Deposits, Western Union and account openings are type one. Prime-account customers are type two, and they are called before everyone else. Both wait in Q2 for one of the two counters.

Type three customers want information. They go to the service table, which only works until 12:15. After that they join the counter line. Counter 2 closes at five and breaks down for twelve minutes about every three hours. Counter 3 stays open until the last customer leaves.

**5. Input Data**

These are the inputs the authors measured in one day. Types one and three arrive at random, with exponential gaps of 3.89 and 29.62 minutes. Type two arrives every 34 minutes, plus or minus five. The counters take 6.7 and 7.14 minutes per customer on average, exponential again. The table takes ten minutes, almost fixed.

**6. Chi-Squared Test**

How do we know the arrivals are exponential? The authors used a chi-squared goodness-of-fit test, and they printed the observed counts, so we could redo it. We split the 110 gaps into eight classes. The expected count of each class is n times its probability under an exponential with mean 3.89. Summing the squared differences gives 10.957, the same as the paper's 10.958. That is below the critical value 12.592 for six degrees of freedom, so the exponential model is accepted.

**7. Our Goal**

The paper leaves some things open. Every alternative was run only five times, and no confidence intervals are given. The speed of the new counter is not stated. Cost is a criterion, but no numbers are given. So our goal was to rebuild the model ourselves, check it, run every alternative for a hundred days with intervals, and test what the paper did not. Now Abdallah will show how our simulation works.

## Abdallah: slides 8–15, our simulation and how we checked it (about 4.9 min)

**8. Tools**

Thank you Farah. We wrote the simulation in Python 3 with only the standard library: random for the random numbers, heapq for the event list, and statistics for the intervals. It runs in a Jupyter notebook, matplotlib draws the plots, and the report is written in LaTeX. A hundred days of all six systems take about ten seconds.

**9. Simulation Loop**

Our simulation is a discrete-event loop. All future events sit in a list sorted by time. We take the next one, and the clock jumps straight to it.

There are four kinds of event. An arrival joins Q2 or Q3 and books the next arrival of its type. A departure frees a server. A breakdown or repair switches counter 2 off or on. And a closing time shuts the ticket machine, the table or counter 2.

After every event, each free counter calls the next customer, type two first, and the table calls the next one in Q3. Then we repeat until the bank is empty.

**10. Rules We Added**

The paper does not say everything, so we had to choose a few rules. The new counter serves at 6.92 minutes, the mean of the two existing counters. Breakdowns come on average every 180 minutes. A busy counter finishes its customer before it breaks, because the paper says service is never interrupted. At 12:15 the table's line moves to the counters. And every alternative sees exactly the same customers, by using separate random streams for arrivals and services. This is called common random numbers, so differences between alternatives are real and not luck.

**11. Many Simulated Days**

One simulated day gives one number, and days are very different. Each dot here is one day of the current bank. Some days customers wait 6 minutes on average, others 140. So we run 100 days with different seeds and report the mean with a 95 percent interval: 40.9 plus or minus 5.1 minutes. The bank starts and ends every day empty, so there is no warm-up to delete.

**12. Verification**

First we check the code. If we switch off the shifts, the priority, the breakdowns and the table, the bank is a plain M/M/m queue, and the Erlang-C formula gives its mean wait exactly. We ran five cases, with one, two and three servers. All five formula values are inside our 95 percent intervals, so the event loop is correct.

**13. Second Implementation**

A formula can only check the plain queue. To check the full bank, with shifts, priority, breakdowns and the table, we built the same bank a second time, with the SimPy library. There, every teller and every customer stream is its own process, and the line is a priority store. It shares no code with our simulator and uses other random numbers. For all six setups the two give the same mean wait within the 95 percent intervals, here over 100 days. Over 3000 days the gap stays under half a minute, for example +0.5 plus or minus 1.3 minutes for the current bank. A mistake would have to be made twice, in two different styles, to survive this.

**14. Validation**

Second, we compare the current bank with the paper. Our mean wait is 40.9 plus or minus 5.1 minutes, and the paper's 39.47 is inside that interval. The queue length matches too. We get 140 customers a day, which is exactly what the paper's arrival rates give. The real bank had 134. Our counters are busier than the paper reports, because we have more customers.

**15. Why the Line Grows**

Why is the wait so long? Types one and two alone bring 0.286 customers a minute, and each takes about seven minutes. So two counters are 99 percent busy before any type three customer or breakdown. The line grows all day, to about twenty people when the ticket machine stops, and only then does it shrink. Now Ahmed will show why a formula is not enough, and then the results.

## Ahmed: slides 16–25, formula or simulation, then the results (about 4.3 min)

**16. Formula or Simulation**

Thank you Abdallah. Could we skip the simulation and use the M/M/m formula? With two counters at rho 0.99, the steady-state formula says 389 minutes. The simulation says 41. The formula assumes the bank runs forever, but the real bank closes every evening, long before it could reach steady state. With three counters the two agree much better. That is why a one-day simulation is needed.

**17. Four Alternatives**

These are the four changes from the paper. One, train the tellers so they serve faster. Two, open a third counter. Three, open a third counter and remove the information table, with the new counter open all day or only to one o'clock. Four, the same but every counter on one shift to five o'clock. We ran each one for the same 100 days.

**18. Mean Wait**

These are the mean waits, grey for the paper and blue for us with the 95 percent interval. For the current bank and for training we match the paper. With a third counter our waits are about five minutes, half of the paper's. If the new teller needed about twelve minutes per customer, we would get the paper's 9.07, so the paper probably used a slower new teller. We also found that III.a and IV give exactly the same waits: the bank is empty by five anyway, so the shift change only changes the paid hours.

**19. The Line Over the Day**

Here is the line over the day for four of the systems. Training slows the growth but does not stop it. Alternative III.b helps in the morning, but the line grows again once counter one leaves at one o'clock. With three counters all day, alternative IV, the line stays near two people.

**20. Long Waits**

The mean hides the long waits that customers remember. Today 61 percent of customers wait more than fifteen minutes and 46 percent more than thirty. With alternative IV only 11 percent wait more than fifteen minutes.

**21. How Many Days**

The paper used five runs. How precise is that? We took the first R of our days for the current bank. With five days the 95 percent interval is plus or minus 17 minutes, so two alternatives one minute apart cannot be ranked. With a hundred days it is plus or minus 5. The interval shrinks like one over root R.

**22. More Customers**

The paper does not ask what happens if the bank gets busier. We raised every arrival rate by ten and twenty percent. The current bank goes from 41 to 86 minutes. Alternative IV only goes to 12, so the recommendation holds.

**23. Staff Time and Waiting**

Finally cost. The paper gives no prices, but we can count hours. Today the bank pays 20 staff hours a day, and its customers wait 91 hours in total. Alternative IV adds about 3 staff hours and removes about 79 customer hours of waiting. Alternative II pays more for almost no further gain, because it keeps the table.

**24. Conclusion**

To conclude. Our Python simulation matches the exact formula, agrees with a second model built in SimPy, and reproduces the paper's current bank. Two counters run at 99 percent, which is why the line grows all day. A third counter cuts the wait to about five minutes. Five runs are too few to rank close alternatives. And we agree with the paper: alternative IV is the best choice. Thank you, we are happy to take questions.

**25. References**

These are our sources.

Total: 1676 words, about 12.9 minutes.