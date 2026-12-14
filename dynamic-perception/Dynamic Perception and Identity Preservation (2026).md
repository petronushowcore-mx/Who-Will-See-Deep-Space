# Dynamic Perception and Identity Preservation

*A formal companion to the essay [Who Will See Deep Space?](https://petronus.eu/blog/who-will-see-deep-space/).*

Maksim Barziankou (MxBv) · The Urgrund Laboratheory  
2026 · Poznań  
License: CC BY-NC-ND 4.0

A system can change its witnesses and reading routes as its observation channels change. The condition for preserving identity is set for the whole trajectory. When a witness is renewed, the transitions already made remain part of that trajectory, and their costs remain on the account.

## Limits of the Model

For the continuation criterion we fix a finite discrete horizon and finite sets of possible histories and actions at each tick. The record retains the information received earlier and the known chosen moves. Information about execution enters it as permitted evidence arrives by the decision deadline. The identity-preservation condition is fixed on the complete trajectory. Access to the predicate and to information about it is governed by declared channels. The error and loss bounds below are derived for their own explicitly specified models. The archive example takes delivery, integrity, permission to stop and checks on the traversed prefixes as model inputs. The companion programs check selected finite examples of the archive, configuration and composite-beacon models, along with the budget and loss calculations; their README says what each program checks. Establishing those input facts in an operational setting requires evidence from the channels that observe them.

Let $\mathcal H_t$ be the possible histories up to tick $t$, and $O_t(h)$ the accessible record of history $h$. For a feasible record $o$ put
$$
\mathcal H_t(o)=\{h\in\mathcal H_t:O_t(h)=o\},\qquad
A_t(o)=\bigcap_{h\in\mathcal H_t(o)} U_t(h).
$$
Here $U_t(h)$ is the set of actions permitted and executable in history $h$, each of which has at least one outcome specified in that history. A next move from the record exists exactly when $A_t(o)\ne\varnothing$. The operator chooses one action per record, so that action must suit every history in the record's fibre. Any element of the intersection gives such a move.

Let $K_t(o)$ mean that in every history in $\mathcal H_t(o)$ the requirements of safety, authority, deadlines and budget hold on all prefixes already traversed. If a move combines several transitions, the check includes every intermediate step. An obligation is checked with respect to its deadline. A violation at a traversed step remains part of the history.

Let $C_t(h)$ mean that by tick $t$ all completion conditions of the original contract hold and completion is permitted in the state reached in history $h$. The preservation condition is checked over the whole trajectory actually traversed. Requirements in force until a given deadline remain in force until that deadline. If the contract requires a separate confirmation or action at closure, receiving or performing it is also part of $C_t(h)$. This criterion is set by the contract, independently of the strategy.

Successful completion on record $o$ requires $C_t(h)$ for every history compatible with it.
$$
S_t(o)\iff \forall h\in\mathcal H_t(o)\quad C_t(h).
$$
Let $V_t(o)$ mean that there exists a strategy on accessible records that keeps every prefix admissible and fulfils the contract by horizon $N$ under every possible outcome of a permitted move. At the horizon $V_N(o)=K_N(o)\land S_N(o)$. For $t<N$ we obtain
$$
V_t(o)\iff K_t(o)\ \land\
\Bigl[S_t(o)\ \lor\
\bigl(\exists u\in A_t(o)\ \forall o'\in\operatorname{Next}_t(o,u)\quad V_{t+1}(o')\bigr)\Bigr].
$$
Under $K_t(o)$ and $S_t(o)$ a confirmed early finish is admissible even when $A_t(o)=\varnothing$. If obligations remain in at least one compatible history, continuing requires a common move that is also suitable for the histories that have already completed their useful work. Waiting, a status query, and a command that the executor skips after actual completion belong to $U_t(h)$ only if the protocol provides such permitted behaviour. Their cost and time are accounted for on the same basis as those of other moves.

The set $\operatorname{Next}_t(o,u)$ contains the records of all possible outcomes of action $u$ in all histories in $\mathcal H_t(o)$. Each next record retains the previous record and the chosen move. Refusal, lateness, no reply by the deadline and stopping are represented as explicit outcomes when they are possible. If in at least one compatible history the action has no outcome at all, it is excluded from the common set of moves. This condition is checked for each history, even if the action has outcomes in the others.

The formula follows by backward induction. At the horizon the traversed prefixes and completion are checked. Before the horizon an admissible strategy preserves $K_t(o)$ and either completes the work under $S_t(o)$ or makes a common move with a continuation for every reachable record. Conversely, under $K_t(o)$ and $S_t(o)$ it suffices to complete the work. If $K_t(o)$ holds and there is a common move with successful continuations, those continuations make up a strategy. If several hidden outcomes give the same record, one continuation is chosen for all of them.

## Scanning a Document for an Electronic Archive

Before a document is submitted to an electronic archive, the software aligns the scanning frame. One division of sheet offset to the left in mirrored mode gives the same reading as one division to the right in normal mode. In the two cases the frame has to be moved in opposite directions to keep the mandatory fields in view.

The camera's orientation can be checked against a reference mark to the right of the scanner's centre. If the mode changed between reading the mark and measuring the offset, both records can say "right" although the sheet is offset to the left. The same pair of records is possible in the correct mode with an offset to the right. When the available readings are not enough, the common safe move can be to recalibrate, provided there is the authority, the time and the resource for it.

Once the established orientation has been taken into account, let the initial gain be $G>0$. During the time $\Delta$ until the working reading, the gain $g$ can change by at most $v\Delta$. For a unit offset with sign $s\in\{-1,1\}$ we obtain the reading $y=gs+e$, where $|e|\le\varepsilon$. The side is guaranteed to be distinguishable under the condition

$$
G-v\Delta>\varepsilon.
$$

Then $sy\ge G-v\Delta-\varepsilon>0$, and the sign of the reading matches the side of the offset. At equality, the boundary gain $g=\varepsilon$ and the errors $e=-s\varepsilon$ give a zero reading for both sides. It is checked separately that the sheet's position remains current until the correction is applied.

Suppose the agreement requires a complete scan to be delivered within five minutes. If at the third minute the archive has confirmed receipt of the required file and every check the agreement requires has been passed in the required order, this branch can be completed. If the agreement also requires the file to remain readable until the end of the fifth minute, an obligation remains after the receipt. If a mandatory check of the scan had to be done before sending and was done only afterwards, this order remains a violation even though the file was received successfully. For a record compatible with such a history, $K_t(o)$ is false. A single record "sent" is compatible both with the file having been received and with its waiting in a queue. In such a fibre $S_t(o)$ is false.

## Flash of Complementary Faces

A flash is a short parallel reading of a selected configuration. The cell layer shows which tiles carry a common label. The face layer records the position, orientation and signature of each port read. Geometric coincidence and complementary signatures give a candidate joint. To include a joint in the map of active contacts, certified information about the connection, its state and its permitted direction of transmission in the same version is needed. One square can take part with different faces in different groups. A long face can carry several ports, and their boundaries are specified separately. Information about forwarding between ports inside a tile forms one more layer, if obtaining such information is permitted.

For each port we introduce separate arrival and departure vertices. In the directed graph $G$, edges $E_{\partial}$ run from a departure vertex of one tile to an arrival vertex of another along an active permitted contact. Edges $E_{\mathrm{int}}$ run from arrival to departure inside a tile according to its forwarding rule. For a family $F$ we keep in the subgraph $G_F$ the selected ports, the source and target terminals, and the admissible links between them. In both graphs we compare a route between the same source and target terminals. In the companion square check, each combination of tile, family and arrival or departure role identifies at most one port. The general graph keeps distinct ports of the same family separate.

For a single pulse, reachability in such a graph is equivalent to possible delivery if the contact and forwarding tables are complete, every edge is executable after any history that has reached its source, and no deadline limits traversal of the path. A transmission gives a path along edges. Conversely, a pulse can be taken along any such path step by step, applying the executability condition at each step. The same argument holds for $G_F$.

When contacts change or the mode is hidden, execution is checked in a model of state and time. An entrance may be open only in mode $0$ and an exit only in mode $1$. If the mode persists, the union of edges shows a path that exists in neither mode. In the two-tick variant the pulse starts at $L$ and stays at the vertex it has reached between ticks. Passing through an open joint takes one tick, and forwarding inside $X$ adds no delay. At each tick any subset of the two joints $L\to X$ and $X\to Y$ is open. In $4$ of the $16$ schedules the pulse can reach $Y$ by the deadline. For this the first joint must be open at the first tick and the second at the second. The union graph shows a path in $9$ schedules, and in $5$ of them the pulse cannot arrive by the deadline. In particular, the order $L\to X$, then $X\to Y$ makes delivery possible, while in the reverse order with the same union map the pulse gets no further than $X$.

**Horizontal and vertical.** In a $2\times2$ square let $A,B$ stand at the bottom and $C,D$ at the top. Horizontal joints have type $h$, vertical ones type $v$. Reading family $h$ shows the pairs $A,B$ and $C,D$; reading $v$ shows $A,C$ and $B,D$. Two configurations in which only the horizontal or only the vertical joints are enabled can light up the same four cells. The first permitted transition from $A$ differs between them. When both families are active, there is no path from $A$ to $D$ along horizontal joints. If the joints pass in the required direction and $C$ forwards from its south port to its east port, the full graph gives a path from $A$ through $C$ to $D$. Here the path is broken in the selected family, while joints of the other type give a bypass. Such a bypass requires evidence for each of its links.

**Two different breaks.** Let $L,X,Y$ stand in a row, with transmission directed from left to right. The same layout and the same cell labels are compatible both with a complementary joint $X\to Y$ and with a mismatched pair of ports. A flash of faces that reads the signatures of both ports of the joint between $X$ and $Y$ distinguishes these configurations. With the same two active joints it gives the same record whether $X$ forwards or holds. These cases are distinguished by reading the internal rule or by a permitted probe whose possible records under the two rules are disjoint. For the question of reachability a record is sufficient when the answer is the same in all configurations compatible with it. These configurations include every version and every coverage of the reading that the record leaves open. If the available information is compatible both with a joint and with a break that give different answers, the absence of a reading leaves the question open.

**Four timings.**

1. **Reading.** A joint snapshot of the accessible ports can be taken in one tick by parallel reading of one version. When several families are read, a label or channel must link each record unambiguously to its family.
2. **Delivery and decoding.** To obtain the groups of joints and compute directed reachability by the end of the same tick, the observer must collect the necessary data and complete the computation in time. Records arriving at different times are usable for a joint inference if they can be attributed to a single configuration.
3. **Pulse transmission.** With $X,Y$ empty, inject a pulse at $L$ and keep both joints open. Each transmission takes one tick. The two rules at $X$ first differ in whether the same sensor $Y$ is reachable at tick $2$. For a diagnostic experiment, request the next crossing at each tick. Assume that the tiles stay fixed, every requested crossing enabled by the rule is executed within its tick, and the sensor reports whether the pulse has arrived by the end of that tick. The forwarding rule then gives $(0,0,1)$ at $Y$, and the rule that holds the pulse at $X$ gives $(0,0,0)$. If an uncommanded wait or failed crossing can block arrival for the whole window, $(0,0,0)$ is compatible with both rules. A guaranteed diagnosis requires disjoint sets of possible sensor records by the deadline under the chosen policy. A one-tick probe injects the pulse at the arrival input of $X$ and reads the same sensor $Y$ under the same execution and readout assumptions. If memory moves together with a tile, $Y$ can also show $1$ after a tile that has already received the pulse is moved there. The reading by itself is then compatible with no transmission through the joint.
4. **Rearrangement.** In a separate model of exchanging two tiles, one move slides a tile into an adjacent free cell. With two free cells above the slots the exchange takes at least four moves; with a T-shaped pocket of cells above the right slot and to its right, six. A straight line of the same four cells preserves the order of the tiles. A one-tick rearrangement is possible if the rules permit the required transition as a whole and its execution fits within the tick.

From the port map a system can construct candidate new combinations and search for a sequence of permitted rearrangements. Each move needs information applicable at that moment, admissibility of the transition and a sufficient remaining budget, counting reading, waiting and movement. Under uncertainty a move must suit all histories left open by the accessible record. A guarantee over a given horizon requires checking the prefixes and the continuation after every possible outcome of a permitted move in every compatible history, including refusal and overrun. So a single flash can shorten the search for combinations, while whether they can be executed is established along the trajectory.

## A Composite Beacon from a Discovered Link

Faces give one way of defining a beacon. In the following model the label is a colour. The operator knows two colours $c\in\{0,1\}$ and two channels $\mathrm L,\mathrm R$. For each colour exactly one channel carries the bit, while the other outputs zero. Both colours may use the same channel. The mapping $p(c)$ is hidden but is preserved within a certified version $\nu$. Four wirings are possible.

**Discovery.** For each colour it is permitted to apply a known one and read only $\mathrm L$. The reading is one when $p(c)=\mathrm L$ and zero when $p(c)=\mathrm R$. Of the four possible wirings we keep those compatible with both readings. Exactly one remains, since each reading determines one of the two channels for its colour. The meaning of zero here rests on a reliable-reading contract, which allows a zero reading to be told apart from no reading at all.

**Reuse.** In a new episode the colour $c$ is known. The calibration and the two working reads are assigned to one current certified version. The companion program compares supplied version labels. The certification of fixed wiring within a version is a premise of the model. The unknown bit $b$ sits in the discovered channel $p(c)$, so a single read suffices. The record $(\nu,c,b)$ becomes a composite beacon. At the next tick a new bit $z$ appears. It is available only on the left when $b=0$ and only on the right when $b=1$. The other channel again outputs zero. This addressing rule is fixed in advance. Either value of $z$ is possible for each $b$. The operator reads the channel indicated by the beacon and obtains $z$ with one more read. The result is a chain from the calibration history to the discovered link, from the link to the first read, and from that read to the address of the next one. The computation consists of eliminating incompatible wirings and applying the fixed addressing rule.

**Claim about two reads.** Let $Y_j(k,x)=x\,\mathbf 1_{\{j=k\}}$ be what channel $j$ reads when channel $k$ carries the value $x$. Calibration gives $r_c=Y_{\mathrm L}(p(c),1)$. If $r_c=1$ then $\widehat p(c)=\mathrm L$; if $r_c=0$ then $\widehat p(c)=\mathrm R$. Hence $\widehat p=p$. With the addressing $\rho(0)=\mathrm L$, $\rho(1)=\mathrm R$ the working reads give
$$
\widehat b=Y_{\widehat p(c)}(p(c),b)=b,\qquad
\widehat z=Y_{\rho(\widehat b)}(\rho(b),z)=z.
$$
Two permitted calibration probes suffice to recover the whole wiring. If only one colour is read, changing the other colour's channel does not change the reading obtained. Therefore, within this set of probes, both are necessary for the whole wiring.

In all $4\cdot 2\cdot 2\cdot 2=32$ combinations of wiring, colour and the two bits, the finite model recovers both bits. The check establishes that the reads are sufficient. Carrying this over to actions that change the trajectory also requires delivery deadlines, a budget, admissibility of transitions and the identity-preservation condition.

**Limits.**

- If a colour is skipped during calibration, both of its wirings remain possible. Whichever single channel the operator reads, a zero is compatible both with $b=0$ in that channel and with $b=1$ in the other.
- If the last channel is chosen before $b$ is received, there is a value of $b$ for which that channel does not carry $z$. The two values of $z$ then give the same zero. If the left channel is always read, exhaustive enumeration gives eight wrong answers out of 32.
- If the certified version has changed, calibration of the earlier version does not confirm the new mapping. If the earlier rule is applied anyway after the channel has changed, it can read a zero instead of a one.
- If a unit calibration pulse can vanish without a mark, a zero on the left arises in two cases: the pulse may have gone to the right, or it may have been lost on the left. That read then no longer determines the wiring.

In this example the system recovers an unknown mapping by itself and uses it in a new combination of reads. The family of wirings, the available probes and the addressing rule for the next tick are given. Because of them the discovered link has a declared domain of applicability and can serve as a beacon for the next observation.

### Read Budget and the Limit on Measuring Hidden Loss

Compare two strategies over $n$ episodes of one certified version. The external inputs, the wiring and the recovered $b,z$ are the same. The direct variant reads both channels for $b$ synchronously in one window of that version, then one channel for $z$. The beacon reads one channel per tick and calibrates both colours once. In units of (reads, calibration pulses) the costs are $(3n,0)$ and $(2n+2,2)$. For each strategy, authority, deadlines and resources must hold on every prefix. In particular, a single available read in the window for $b$ admits reading by a ready beacon, while the direct variant needs two.

With a read price $a$ and a pulse price $d$ in units of one resource, the saving relative to the direct variant is
$$
3na-\bigl((2n+2)a+2d\bigr)=a(n-2)-2d.
$$
With $a=d=1$ and $n=10$ the direct variant costs $30$ and the beacon $22+2=24$. The saving is $6$. Costs common to both strategies cancel in the difference. Differences in certification, delivery and waiting enter it separately. If the $n$ episodes are split into $k$ nonempty blocks, $1\le k\le n$, and each block begins with a new calibration, the beacon's costs become $(2n+2k,2k)$, and the saving $a(n-2k)-2kd$ at the same prices. When the calibration actions themselves change the inputs or the wiring, comparability of the runs needs a separate check. The cost calculation compares the specified strategies. The beacon's channel is still chosen from the discovered link and the value of $b$.

Under a strict limit of one read per tick, compare the beacon with a recalibration benchmark. Both have two permitted probe slots before each episode. Each such slot permits one calibration pulse and one read. The benchmark calibrates both colours before every episode; the beacon calibrates once, at the start of an unchanged version. Working reads cost $(2n,0)$ in both cases. To them the benchmark adds $(2n,2n)$ and the beacon $(2,2)$. The totals are $(4n,2n)$ and $(2n+2,2)$. The saving is $(2(n-1),2(n-1))$ for the two resources separately. Over ten episodes this is 18 reads and 18 pulses. At unit prices in a common budget their cost is 36. The time of the reserved slots is accounted for separately. With $k$ full calibrations instead of one, the saving relative to the same benchmark is $(2(n-k),2(n-k))$. With $n=10$ and $k=2$, 16 reads and 16 pulses are saved. Compared with simultaneous reading at the same $n,k$ and unit prices, the saving is 2 units. Both the beacon and recalibration respect the strict read limit. For $n>k$ the saving relative to this benchmark is positive in each component without an exchange rate.

Let $R_0,R_1$ be the balances of one resource, $I$ all inflows, $C$ the costs actually incurred, each counted once, and $\Delta D$ the net hidden loss over time $T>0$. If the balance is complete and the only unknown cost belongs to this loss, then
$$
R_1=R_0+I-C-\Delta D,\qquad
\frac{\Delta D}{T}=\frac{R_0+I-C-R_1}{T}.
$$
In a separate numerical illustration, take $100\to71$ over $T=10$ time units, with $I=0$ and $C=24$. This balance has its own time scale. The residual loss is $5$ and the average rate $0.5$. The saving from comparing strategies does not enter this balance a second time. If the same data are compatible with a separate unrecorded cost of $3$, the hidden loss accounts for $2$ and its average rate for $0.2$. A changed counter offset can also enter the residual. An identical constant offset in the two readings cancels.

**Identifiability limit.** Suppose $U$ is missing from the costs and the counter reports $\widehat R_i=R_i+e_i$. Then the measured residual is
$$
Q=\widehat R_0+I-C-\widehat R_1=\Delta D+U+e_0-e_1.
$$
The exact average loss is determined by the record exactly when the total disturbance compatible with it, $\eta=U+e_0-e_1$, has a single value. For fixed $Q,T$, different values of $\eta$ give different rates. With a known bound $\eta\in[\eta_-,\eta_+]$ we obtain the estimate
$$
\frac{\Delta D}{T}\in
\left[\frac{Q-\eta_+}{T},\frac{Q-\eta_-}{T}\right].
$$
The bounds are tight when the extreme values of the disturbance are compatible with the same record. The whole interval is attained only if the admissible values of the disturbance on this record fill the interval $[\eta_-,\eta_+]$ entirely: for the record of the example above ($Q=5$, $T=10$), if only $\eta=0$ and $\eta=3$ are admissible, the only possible rates are $0.5$ and $0.2$.

Even under monotone accumulation, identical final balances admit different loss profiles. Five units over ten ticks can go at $0.5$ per tick or all at once in a single tick. The average rate is the same, while the peak cost per tick differs tenfold.

## Relation to Earlier Work

In Rivest and Schapire, after a homing sequence two runs with the same output record end in the same state, even if they started in different ones. Their inference algorithm uses and refines such sequences without an operation that resets the automaton to its initial state. Section 3, Definition 2 of the STOC 1989 version gives the criterion for a preset sequence, and the same place distinguishes preset from adaptive sequences. In the full 1993 version, §4.4 describes an adaptive tree in which the outputs already received determine the next action. [STOC 1989, §§3–4](https://people.csail.mit.edu/rivest/pubs/RS89.pdf) · [Journal version, §4.4, pp. 316–317](https://people.csail.mit.edu/rivest/pubs/RS93a.pdf#page=18)

The common principle is to use the results of probes to remove uncertainty and to choose the next probe. In the two-colour model, calibration determines the table $p$ for the whole declared family of colours in one certified version. In the next episode it makes it possible to read $b$, and $b$ in turn sets the channel for a separate new value $z$. This gives a finite link from version-specific identification to reuse in an adaptive read. The comparison fixes the recovered pair $(b,z)$ and counts resource use against two specified protocols. Each use requires declared authority, deadlines and budget on every prefix. A separate condition on the completeness of the internal balance determines when the average hidden loss can be separated out from observations.

Mitchell describes retaining the hypotheses consistent with the data and eliminating the candidates that contradict new examples. The same way of narrowing is applied here to the four admissible wirings. Lizotte, Madani and Greiner study the purchase of feature values for training a classifier under a fixed budget. In the two-colour model, exact recovery of the readings is part of the conditions of comparison. The cost is computed for reading rules that are already specified. [Mitchell, §4.3](https://ijcai.org/proceedings/1979/126) · [Lizotte, Madani and Greiner, §1](https://www.omadani.net/pubs/2003before/Budget-NB_uai03.pdf)

The choice of observation is also studied in active perception, and choice based on the history of readings in games with imperfect information. Here an observation supports a continuation when its applicability and deadline are met. The requirement on the trajectory stays fixed. [Bajcsy, 1988](https://doi.org/10.1109/5.5968) · [Chatterjee et al., 2007](https://arxiv.org/abs/0706.2619)

**Companion essay**

- Maksim Barziankou (MxBv). *Who Will See Deep Space?*, 2026. [Essay](https://petronus.eu/blog/who-will-see-deep-space/)

### Bibliography

- Ronald L. Rivest, Robert E. Schapire. *Inference of Finite Automata Using Homing Sequences*. Proceedings of the Twenty-First Annual ACM Symposium on Theory of Computing (STOC), 1989, pp. 411–420. [DOI 10.1145/73007.73047](https://doi.org/10.1145/73007.73047)
- Ronald L. Rivest, Robert E. Schapire. *Inference of Finite Automata Using Homing Sequences*. Information and Computation, 103(2), 1993, pp. 299–347. [DOI 10.1006/inco.1993.1021](https://doi.org/10.1006/inco.1993.1021) · [Full text](https://people.csail.mit.edu/rivest/pubs/RS93a.pdf)
- Tom M. Mitchell. *An Analysis of Generalization as a Search Problem*. Sixth International Joint Conference on Artificial Intelligence (IJCAI), 1979, pp. 577–582. Extended version DCS-TR-78 (Rutgers University, 1979). [Conference proceedings](https://ijcai.org/proceedings/1979/126) · [DOI of the extended version 10.7282/t3-mj5n-c557](https://doi.org/10.7282/t3-mj5n-c557)
- Daniel J. Lizotte, Omid Madani, Russell Greiner. *Budgeted Learning of Naïve-Bayes Classifiers*. Nineteenth Conference on Uncertainty in Artificial Intelligence (UAI), 2003, pp. 378–385. [Authors' text](https://www.omadani.net/pubs/2003before/Budget-NB_uai03.pdf) · [DOI of the arXiv version 10.48550/arXiv.1212.2472](https://doi.org/10.48550/arXiv.1212.2472)

## Addendum: Specialised Witnesses

This addendum is not part of the main results. It explains the witnesses referred to earlier in the paper: their roles, the questions they check and their names. The finite models above and their derivations do not depend on it.

Scanning raises two questions. How is the sheet offset, and what inference does the camera's reading allow at that moment? The camera gives the offset in its own coordinates. The mark links them to the position of the sheet if the mode does not change between reading the mark and measuring the offset. With that orientation taken into account, the drift bound shows when the sign of the reading identifies the side of the offset. A single instrument can supply the data for both answers.

The witnesses below form an open family. One architecture can have tens, thousands or hundreds of thousands of such witnesses. Some specialise in a narrow question; others learn or work blind. Each reading has a declared question, object, version and interval. A decision can use the reading only if it is available by that decision's deadline. A witness can check the integrity of a record, re-examine the grounds for a conclusion or compare a reading with a particular corpus revision. Other roles cover observation gaps, seam transit, resource and continuation checks, and observed effects. Cryptographic roles establish specific claims about records, authorisation and provenance. Independence requires a separate account of shared sources, channels and failure modes.

- **SEAL** — *Semantic Evidence Attestation Layer*. The image of a seal refers to the receipt. On the file route, SEAL checks the receipt's integrity and its link to the record of sending.
- **SIG** — *Semantic Integrity Guard*. It checks the integrity of files and trees and issues the receipts on which SEAL relies. Together they describe stages of one observation, not two independent votes.
- **IsawIT** — *Intelligent Semantic Agentic Witness of Inherited Traces*. The name reads as "I saw it", and *saw* carries a second image as well: the saw, sawing, a cut. Radial return belongs to the separate IsawIT model. It rederives a conclusion from a record of the grounds in force after the earlier answers are removed. The composition of evidence about relations along a trajectory is described as a design.
- **PNEVMA** — from the Greek *πνεῦμα*, "breath", "wind", "spirit". PNEVMA's original task is to compare a new reading with the memory of the corpus. Its bounded witness profile uses control queries against an accepted revision of the corpus. The rhythm of its replies, by which an external observer checks that reading is still available, links the role to the image of breath. [LSJ, πνεῦμα](https://atlas.perseus.tufts.edu/dictionaries/entry/urn%3Acite2%3Ascaife-viewer%3Adictionaries.v1%3Alsj-n84034/)

A radial return rechecks a conclusion against its grounds, taking into account the replacements and revocations in force. If all the information used is preserved under a common shift, the replay will miss that shift. An absolute anchor helps when its object, provenance, applicability and error at the time of comparison are known, and its reading is delivered before the decision.

### Primary Reference

FROND and You are proposed designs for two distinct comparisons. FROND follows changes in the reading of a witness. You follows observable relations against the original condition for preserving identity over the trajectory.

**FROND — a witness of perceptual drift.** *Fractal Readout Observer for Nested Drift*. The working witness develops together with the observed system. In parallel, the original witness, kept in its preserved primary configuration, reads the same comparable slice. The branches do not read each other's states or readings. A separate line receives both readings, compares them within the error bounds and records in which observable features, and in which direction, the reading has changed. While the comparison runs, its conclusions are unavailable to both branches. A branch decision that falls due before the comparison ends is taken without its result. A preserved configuration does not preserve its input: if a change of carrier retires the observation that the original witness reads, the comparison needs a maintained compatible route of observation, or the gap at the transition is recorded. Degradation of quality is checked separately, against a specified criterion, on control data with a known answer. Agreement of the readings is compatible with a common shift. The same comparison scheme is repeated at the accessible levels of nesting. This gives a profile of drift by level and explains the fractal image in the name.

**You — a witness of relational drift relative to the original identity condition.** *Your Origin Unfolding*. Its line updates its readings as information about transitions arrives. Each comparison is referred to the primary description of identity and to the original condition for preserving it over the whole trajectory. It shows which observable relations have changed, and in which direction. Changes can remain admissible under the original condition. If the available information is compatible both with preservation and with a break, the outcome of the comparison remains undetermined.

For both witnesses, a direction of change is reported only when the calibrated interval of the difference lies strictly on one side of zero. If the interval contains zero, the direction is undetermined. In the scan, once the orientation is taken into account, $G-v\Delta>\varepsilon$ guarantees that every admissible reading determines the side. At equality a zero reading is compatible with either side.

### Witness Battery: Design Roles

Each role has its own question to check. The labels are working names. One mechanism can serve several roles, and one conclusion can require several witnesses.

#### Observation and Coverage

- **Seam.** Matches sending and receipt by port pair, event and version. It distinguishes a pulse that passed through a joint from a pulse carried by a tile's memory.
- **Coverage.** Shows which places and intervals have been read by the deadline. It distinguishes a verified absence of an event from a gap in reading or delivery.
- **Datum.** Checks common drift against a reference outside the failure mode under test. The reference reading must have an established provenance, error and period of applicability.
- **Ambiguity** — a witness of indistinguishability. It presents two histories from the declared class with the same record accessible by a given deadline and different answers to the question under test. In this way it shows which verdict is not yet established. A proposed additional read can be tested on the same pair.

The same distinction connects the pulse example to the question of carrier change in *Who Will See Deep Space?* Consider a witness that continues observing through a carrier transition and a replacement restored from the same archived record. Suppose both histories give the same accessible record by the deadline, including the current snapshot and archive attestations. Every verdict computed from that record alone has the same value in both histories. In the pulse example, the same sensor $Y$ can register $1$ after either transit through the joint or the movement of a tile that already holds the pulse. A suitable seam record links the reading to the transit event and separates these histories when it covers the relevant transition. A distinct trace may also be read later if it persists and its link to the transition or its consequence is established. For a decision at the transition, the distinguishing evidence must be available by that decision's deadline. [Who Will See Deep Space?](https://petronus.eu/blog/who-will-see-deep-space/)

#### Relations and Semantics

**IsawIT** checks the grounds of a conclusion, and **PNEVMA** compares a reading with the memory of the corpus. **Braid** compares the results of cross-domain routes concerning one object at one moment. It marks the point of divergence and the shared sources of routes that agree.

#### Load and Admissibility

- **Wake.** Checks the accumulated load component by component. A return of the configuration is compatible with an irreversible expenditure remaining.
- **Joint Control.** Checks whether there is a single control admissible for all requirements and all states compatible with the record. Separate solutions can have an empty intersection.
- **Continuation** — a witness of continuation. On the current record it decides $V_t(o)$: it checks the admissibility of the traversed prefixes and then that either $S_t(o)$ holds or a common action has a continuation on every possible record after it. The continuation fulfils the remaining obligations by the horizon. Computing the verdict by an operational deadline requires a separate bound.

#### Execution and Effect

**Effect** links a specific action to a transition observed in the object itself and to the load actually incurred. A receipt of acceptance confirms acceptance. Evidence of effect states what exactly was observed, when and to what extent. The outcome of the check distinguishes a full effect, a partial effect, a confirmed absence of effect and an unknown outcome.

#### Cryptographic Evidence

**SIG** and **SEAL** border on this family through record integrity and receipt attestation. For each of the following roles one specifies separately the statement to be checked, the data bound to it, the version and time, the roots of trust and the coverage of sources. A verified signature binds a statement to a key. The key's authority and the reliability of the observed event need their own grounds. [FIPS 186-5](https://csrc.nist.gov/pubs/fips/186-5/final)

**Authority and time.**

1. **Authority** checks the delegation chain for a specific role, object and action. A valid signature by a different role leaves admission unconfirmed.
2. **Credential Status** checks the validity period and revocation against the applicable status source. Without applicable revocation information, whether a revocation was in force at the relevant moment remains unestablished. [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280.html)
3. **Time Bound** binds a digest to a trusted timestamp. This gives an upper bound on the moment by which the presented data existed, under the accepted assumptions about the time service and the hashing. The date of an event is established from information about the event. [RFC 3161](https://www.rfc-editor.org/rfc/rfc3161.html)
4. **Challenge Binding** binds a reply to a one-time request and to the required version. To conclude that a reading is fresh, the binding must also cover the measurement itself. [RFC 9334, §10](https://www.rfc-editor.org/rfc/rfc9334.html#section-10)

**Logs and consistency.**

5. **Inclusion** confirms that an entry is present in a specific committed snapshot of a log.
6. **Append-Only** confirms that a later snapshot preserves the earlier prefix.
7. **Split View** compares snapshots obtained by different readers. Different authentic roots of one log with the same generation, size and computation rules are evidence of a split. For example, $[a,b]$ and $[a,c]$ both include $a$ and extend $[a]$, yet differ from each other. [RFC 9162, §§2 and 11](https://www.rfc-editor.org/rfc/rfc9162.html)
8. **Quorum** checks what the evidence establishes about the declared signing rule for a particular statement. Under its key-sharing and security assumptions, FROST produces a signature verifiable against the group public key on the specified message. The aggregate signature `(R, z)` contains no explicit participant identifiers. Signer attribution, the authority of signers and independence of their observations require separate evidence. [RFC 9591, §5.3](https://www.rfc-editor.org/rfc/rfc9591.html#section-5.3) · [§7](https://www.rfc-editor.org/rfc/rfc9591.html#section-7)

**Disclosure and execution environment.**

9. **Selective Disclosure** attests selected signed fields while keeping the rest undisclosed under the adopted disclosure scheme. [W3C BBS Cryptosuites, Candidate Recommendation Draft, 10 September 2026](https://www.w3.org/TR/2026/CRD-vc-di-bbs-20260910/)
10. **Private Predicate** confirms a specified property of hidden data bound by a cryptographic commitment. For example, one can show that a committed balance lies within a permitted range. The link between that value and the actual resource requires evidence from the source. [Bünz et al., 2018](https://web.stanford.edu/~buenz/pubs/bulletproofs.pdf)
11. **Attested Context** checks the declared properties of a measured environment against reference values and an attestation policy. The actual external result is checked by **Effect**. [RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html)
