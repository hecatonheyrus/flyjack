# I Tried to Teach a Simulated Fly Brain to Play Blackjack. It Never Got to the Table.

![Cartoon of a nervous fly in a red bow tie at a blackjack table, holding a 5 and a 6 against the dealer's 10 and saying "Bzzz... HIT ME!"](figures/cartoon-fly-blackjack.png)

*What 166,700 simulated neurons taught me about the gap between a wiring diagram and a working brain*

Scientists have mapped the wiring of a fruit fly's nervous system, neuron by neuron. You can download it. You can also turn it into a simulation and show it pictures.

So I asked a slightly silly question: could that simulated brain learn a tiny piece of blackjack?

The short answer is that I never got to find out. The simulated brain failed the tests I had set before training, for three separate reasons. The most interesting one is that parts of it switch on and never switch off.

This is the story of that failure, and why I think it's worth sharing.

## The plan

The model is called doomfly. It has 166,700 simulated neurons and about 25.6 million connections, taken from MaleCNS, a public map of a male fruit fly's nervous system [6]. It was first built to connect a fly brain to the video game Doom. I connected it to blackjack instead.

Nobody expected a fly to count cards. The task was much simpler:

- If the hand is low (hard 4 to 11), show the fly a picture with the left half blue.
- If the hand is high (hard 17 to 20), show it a picture with the right half blue.
- Read two chosen neurons. If the first fires more, hit. If not, stand.
- After a lost hand, trigger the neurons that signal punishment, so the brain can adjust its connections.

With a low hand, hitting can't hurt you. With a high hand, you should stand. A brain that learned to treat the two pictures differently would have learned something real, if small.

## The rule I'm glad I made

It is easy to fool yourself with a system this complex. Run it long enough and *something* will change, and it's tempting to call that learning.

So before any training, I wrote down what the model had to show first:

1. **It can see the difference.** Each picture must activate a small, distinct group of memory cells, and the brain must calm down afterwards.
2. **It can learn a simple association** in a standard conditioning test.
3. **Its choice can be read out** from neurons that the learning can reach.
4. **Its learning rule can, in principle, solve the task.**

No pass, no training. The first and fourth failed in my tests. The second had already failed in doomfly's own tests of an earlier version, and I didn't rerun it. The third held up only on paper: the two neurons chosen to make the decision never fired in any of 16 test presentations.

## Problem 1: it couldn't see the cards

In a fly, memories of this kind form in cells called Kenyon cells. A useful picture should activate a small share of them. I had set the target at 0.5% to 15%.

![Bar chart of memory cells active for eight pictures. Seven pictures activate 0 to 4 cells; the picture for a high hand activates 1,464, far above the target range.](figures/fig1-memory-cells.png)
*Each picture activated either almost no memory cells or more than a third of them. None landed in the range I needed.*

The low-hand picture activated one cell out of 4,064. The high-hand picture activated 1,464.

At first glance, that second number looks like a strong response. Almost none of it was vision. When I blocked one small set of connections in a different part of the brain, the memory cells' response to that picture fell from 4,829 spikes to 6. The picture had set off something else.

## The 1989 paper that helped me repair part of the eye

The low-hand picture had the opposite problem: its signal died out early in the visual system. To understand why, I went back to a paper that is older than any wiring map of a whole fly brain: Simon Laughlin and Daniel Osorio's 1989 study of the blowfly eye [1].

They recorded from large monopolar cells, the first cells to receive signals from the eye's light detectors. These cells mostly report *change*. They give a brief response when the light comes on, and a brief opposite one when it goes off. My simulated versions didn't do that properly.

Here is what I took from the paper, and what I did with it:

- **The change signal is made mostly at the input.** The authors conclude that these cells mainly add up what the light detectors send them, and that the shaping happens before the signal arrives. I had already tried building the effect into the cells themselves, and it had failed. The paper told me to work on their input instead.
- **The light detectors keep signaling in the dark.** In my model they were silent in darkness, so their signal could never dip below its dark level when the light went off. I added a steady dark signal. A 1995 study of fly eyes [2] also reports it.
- **How big that dark signal might be.** The paper doesn't give this number directly. From its electrical measurements, partly combined with the 1995 study, I estimated roughly 5 to 13% of the peak signal. That gave me a starting value, and told me that the higher values I had planned were probably too strong.
- **It probably isn't fatigue.** I had tried letting the connections run low on transmitter, and was about to run another set of tests on that idea. The paper argues against that explanation, because the real cells respond reliably to rapidly repeated flashes. I dropped those tests.
- **Subtraction is a better candidate.** The authors favor, but don't prove, a mechanism that subtracts the steady background before the signal is passed on. I built a simple version of that.

It helped. In a plain light-on, light-off test, one of the three cell types I was checking, called L1, gave both brief responses in all 20 repeat runs, across four settings. In a later test with new random seeds, it did so in five runs out of five with the subtraction, and in none without it.

It wasn't enough. The other two types, L2 and L3, weren't reliable. Cells one step deeper, which I compared with fruit fly recordings from 2014 [3], responded correctly in four runs out of five, and I had required five. I also found later that some of these runs were caught up in the runaway described below, so the comparisons would need repeating. I never adopted the change, and never tested it on the card pictures.

So the paper didn't rescue the experiment. It gave me a reason for each change, and saved me from spending longer on an idea that recordings from real flies argue against. One caution: it studied blowflies, and my model is a fruit fly.

## Problem 2: the brain that wouldn't switch off

The strong response to the high-hand picture, the one that wasn't really vision, came from a runaway. After certain pictures, activity across the whole network jumped to almost three times its resting level and stayed there, long after the picture was gone.

I traced it to about 16,000 connections between neurons in the fly's smell center, just 0.06% of all the wiring. Once enough of these cells fire, they keep each other going. With those connections blocked, the runaway never appeared in my tests.

That didn't make blocking them a fix. Studies of real flies report that cells of this kind pass on much of their excitation through direct electrical contacts [4, 5], which my model doesn't have. That may be part of the problem, but I haven't tested it.

I had also tried to help the vision problem by adding a small constant current to four types of vision cells. That made things worse. With the current on, the network ran away in complete darkness.

![Line chart of whole-network activity in 20 dark runs. All ten runs with the added current jump to about 0.95 million spikes per second at different times; all ten without it stay flat near 0.27 million.](figures/fig2-dark-ignition.png)
*Twenty runs in total darkness. With the added current, all ten jumped to a much higher level, each at a different moment. Without it, none did.*

Blocking the smell-center connections stopped the jump, but it didn't bring back a quiet brain. A second, lower level of activity was still there. So I tried something simple: start that activity, then take away whatever had started it.

![Line chart. The driven vision cells fall to almost zero when the current stops at one second, while the central complex stays at about 24 thousand spikes per second until the end.](figures/fig3-outlasts-trigger.png)
*I switched off the added current after one second. The vision cells I had been driving went quiet almost at once. The central complex, a navigation hub in the fly brain, carried on as if nothing had happened.*

It stayed on in all eight runs, for the full two seconds I watched.

My next hope was to find the one faulty loop and understand it. There wasn't one. At least two circuits kept themselves going independently: the central complex, and a single pair of neurons that excite each other. Even with every candidate loop cut, the network narrowly missed the standard for "quiet" that I had set in advance: one run of three was 5.1% above the resting level, and my limit was 5%.

I could have called that close enough. But the point of setting a limit in advance is that you don't move it afterwards.

## Problem 3: it couldn't have learned this anyway

The last problem needed no brain simulation at all, just a careful look at the learning rule.

When the fly is punished, the rule weakens the connections from whichever memory cells were just active. It knows which *picture* was showing. It doesn't know which *action* was taken. So punishment can only push every picture toward the same choice.

I checked this with a simple simulation of 200,000 hands. Every kind of hand ended up with the same action: always hit, or always stand.

There was a trap here too. The "always stand" version lost only 15% of its bet per hand, against 30% for random play. If I had measured success by money, I could have announced that the fly had learned blackjack. It had learned nothing about the cards.

## What I took away from this

**A wiring diagram is not a brain.** The map says who connects to whom. It doesn't fully say how strong each connection is, or what makes a circuit calm down again. Real neurons tire, many of their connections weaken with heavy use, and inhibition is finely graded. My model has very little of that. I suspect this is why several circuits get stuck on, but I haven't tested it.

**Not every loop is a bug.** Part of the central complex works as the fly's compass, and it is thought to hold on to a heading even without fresh input. A circuit that keeps itself going may be doing its job. The trouble is a whole network with no reliable way back to rest.

**Decide what counts as success before you look.** Several of my predictions were wrong, and I know that only because I wrote them down first. In one of the last tests, a built-in check also caught a bug in my own code before it could save a wrong result.

**A negative result is still a result.** "The fly didn't learn blackjack" would be a dull headline and a misleading one. What I actually found is more specific: this model, as built, can't yet be used to ask the question.

## What this does not show

- It doesn't show that flies can't learn tasks like this. No fly was involved.
- It doesn't show that the wiring map is wrong.
- The tests were small: usually three to ten runs each, a few simulated seconds long, almost all on one computer. An earlier run on a different type of computer gave different results for some pictures, which is itself a sign of how close to the edge the model sits.
- I blocked connections to find out what they do. That isn't evidence that a real fly lacks them.

## What would bring me back

I set myself a stopping rule: if the last round of tests didn't point to a fix backed by real fly biology, I would stop and write it up. It didn't, so here we are.

To try again, I'd want a model that settles back to rest through one known biological mechanism, not a patch for each loop. It would have to respond differently to the two pictures, and its learning rule would have to know what the fly *did*, not just what it saw.

Until then, the fly keeps its chips.

**A reminder: you can still play.** The fly was a side experiment. My main blackjack project is a free game for humans: single deck, fair shuffle, play chips only, no real money (18+, free account). The fly never got to the table, but you can: **[play blackjack here](https://blackjack-sable-three.vercel.app/#play)**.

## References

1. Laughlin, S. B. & Osorio, D. (1989). [Mechanisms for neural signal enhancement in the blowfly compound eye](https://journals.biologists.com/jeb/article-abstract/144/1/113/5541/Mechanisms-for-Neural-Signal-Enhancement-in-the). *Journal of Experimental Biology* 144, 113–146. *The main source for my changes to the simulated eye. Read in full.*
2. Uusitalo, R. O., Juusola, M., Kouvalainen, E. & Weckström, M. (1995). [Tonic transmitter release in a graded potential synapse](https://doi.org/10.1152/jn.1995.74.1.470). *Journal of Neurophysiology* 74, 470–473. *Evidence that the light detectors signal in the dark. Abstract only.*
3. Behnia, R., Clark, D. A., Carter, A. G., Clandinin, T. R. & Desplan, C. (2014). [Processing properties of ON and OFF pathways for Drosophila motion detection](https://doi.org/10.1038/nature13427). *Nature* 512, 427–430. *The recordings I used to judge the deeper vision cells. Main text and methods read.*
4. Yaksi, E. & Wilson, R. I. (2010). [Electrical coupling between olfactory glomeruli](https://doi.org/10.1016/j.neuron.2010.08.041). *Neuron* 67, 1034–1047. *Electrical contacts in the smell center. Abstract only.*
5. Huang, J., Zhang, W., Qiao, W., Hu, A. & Wang, Z. (2010). [Functional connectivity and selective odor responses of excitatory local interneurons in Drosophila antennal lobe](https://doi.org/10.1016/j.neuron.2010.08.025). *Neuron* 67, 1021–1033. *Found both chemical and electrical connections there. Abstract only.*
6. Berg, S. et al. (2025). [Sexual dimorphism in the complete connectome of the Drosophila male central nervous system](https://doi.org/10.1101/2025.10.09.680999). *bioRxiv* preprint. *The MaleCNS wiring map. Cited as the source of the data.*

The other papers I consulted, with notes on how much of each I read, are in the project's [physiology notes](https://github.com/hecatonheyrus/flyjack/blob/main/docs/PHYSIOLOGY.md).

---

*About the project: the wiring comes from the MaleCNS v1.0 connectome (male-cns.janelia.org). The simulator is doomfly, created by nftechie and contributors; I used [my own modified copy](https://github.com/hecatonheyrus/doomfly). The blackjack experiment, the full results log and the technical report are in [flyjack](https://github.com/hecatonheyrus/flyjack). Many details of the model, including how strongly neurons affect each other, are approximations.*
