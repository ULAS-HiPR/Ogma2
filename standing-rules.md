# Standing rules

**Since 25 Nov 2026 (D-25Nov.1) Burrito's board is edited by hand.** The rules on scripted copper and routing trials (D-21Nov.21; D-24Nov.11, rules 2 and 3; D-24Nov.13; D-24Nov.15; D-24Nov.16, rule 1) governed Burrito up to tag `burrito-scripted-final` and the hand-off commit after it; they don't bind Seán's edits.

Seán's standing rules for all Ogma2 work, in his words. Read this file before starting any session. Each rule
carries the date he gave it and its number in [decisions.md](decisions.md); entries run in the order he gave them.

How this file works (D-23Nov.24), in his words: "Every standing rule I give goes in it, in my words, with the date and
its D- number." "When Burrito closes, we fold this file into the skill in one go and start Churro from there." "But it
should change, or rather new ideas be appended to it over time that can supersede"

So entries are only appended. When a new rule supersedes an older one, the older entry stays and is marked with the
rule that replaced it; where two rules differ, the later one holds. Seán's global contract and the hipr-avionics
skill apply as well, and [AGENTS.md](AGENTS.md) holds the repository's other working rules.

Since D-24Nov.3, learnings drawn out in a reasoning review also go in once he approves them: in Claude's words as he
approved them, with his go-ahead quoted.

## D-23Nov.19 (20 and 21 Nov 2026): commits, posting and checkpoints

> "I will be pushing to main from now on re Ogma2" (20 Nov)
>
> "Rules: commit to main as before; don't post or send anything (Discord, Notion, email) without asking me.
> Checkpoint often; I want to spend a lot of usage today and tomorrow, so go deep. Watch for sunk cost and "we've
> come this far" in both of us, and for a requirement loosened to fit a design." (21 Nov)

*Supersedes 19 Nov: "Yeah, continue to wait on my go before you commit anything."*

## D-21Nov.2 (21 Nov 2026): one and done

> "We need to have charging on revision A of churro. We're not going to waste our time making a second revision.
> We're just going to get it one and done."

## D-21Nov.21 (21 Nov 2026): the board is the output of scripts

> "The board is the output of scripts in the repo. Everything you do to the .kicad_pcb (outline, stackup, rules,
> placement, routing, pours, silkscreen) is done by a script that can be rerun from a clean state. No one-off manual
> edits I can't replay."

*Ended for Burrito's board by D-25Nov.1 (25 Nov): Seán edits it by hand from the hand-off on.*

## D-23Nov.20 (21 Nov 2026): ground rules for layout

> "I want you to do as much of it as possible, and to do it through code, not by looking at screenshots and
> clicking."
>
> "The requirements we defined together, the schematics and the decided board outline are the source of truth. Read
> them in the repo before anything else. If something you need is missing or contradicts itself, ask me; don't fill
> the gap with a guess."
>
> "Use JLC's current capabilities for the stackup, minimum track/space, via sizes, impedance-controlled stackups and
> assembly rules. Look them up; don't work from memory. Cite where each number came from."
>
> "Keep what you've checked (DRC result, a measured value), what you've assumed and what you don't know separate.
> Never report a check as passed that you didn't run."
>
> "Mark every point as either fixed by our requirements or your engineering judgement, so I can challenge the
> judgement calls."
>
> "At each stop, give me: the DRC/ERC output, the unrouted count, renders of each layer (kicad-cli export) so I can
> check it visually, and a short list of the decisions you made and the ones you're unsure about. Use renders and
> screenshots to check the result, not to drive the work."
>
> "When a script can't do something well, say so and propose the smallest manual step for me, rather than forcing
> it."

## D-21Nov.24 (night of 21 Nov 2026): connectors at the edge, facing out

> "receptacles and plugs ... go at edge of board facing out"

*Restated for every connector by D-4Dec.5 (2 Dec).*

## D-23Nov.21 (22 Nov 2026): no test point is deleted

> "We are not deleting any test points so don’t worry about renumbering…."

*Superseded by D-1Dec.12 (1 Dec 2026): test points are renumbered once the islands are placed, and D-27Nov.2,
D-1Dec.9 and D-1Dec.10 take test points out with their circuits.*

## D-22Nov.25 (22 Nov 2026): pin swaps

> "yes you may swap any pin you want so long as it’s justified and verified and documented"

*Widened by D-23Nov.16.*

## D-23Nov.7 (23 Nov 2026): parts move wherever the layout needs

> "And note for all future work I permit you to move things however you like. We have to make this work."

*Extended by D-23Nov.11 to the edge connectors, the holes and J102.*

## D-23Nov.22 (23 Nov 2026): learn from every stop

> "We should view our work as this iterative loop where every time we stop and go back to reasoning, we need to look
> at what's working, what's not, where are we going, and is there anything that we can fundamentally change going
> forward and not have to repeat the same mistake. And then we can take these principles and reapply them to every
> PCB that we build, and even Churro, like that's the next one that I'm going to be building with you. Let us learn
> maximally so that we can stop making the same mistakes. But we must accept that there has to be a bit of slog in
> the middle. But a lot of this slog is like figuring out how to break down and approach the problem in a way that
> is tractable. And all of this is transferable."

## D-23Nov.11 (23 Nov 2026): the edge connectors, holes and J102 may move, on two conditions

> "D, yup. Assuming the edge connectors remain at edges and the holes remain lying on a rectangle"

## D-23Nov.16 (23 Nov 2026): pin functions

> "Do not feel like you can't change pin functions. If you check and it can work, do it."
>
> "Anav isn't writing firmware and we'll most likely generate it later, so the firmware interface is not a
> constraint."
>
> "For fire pins the check includes reset: no debug or boot pins, since they have pulls or toggle at reset. Every
> fire pin stays low through reset and boot."

## D-23Nov.17 (23 Nov 2026): JLC's capabilities are the rule set

> "JLC's published capabilities are our rule set, not our own margins."
>
> "We need to operate at JLC's capacity and go by its rules. We don't add some sort of weird safety margin."
>
> "The fire copper's 1.0 mm width and 0.5 mm gaps are current and safety decisions, not fab margin, so they stay."

## D-23Nov.18 (23 Nov 2026): levers

> "Standing rule: if a lever sits inside the standing rules, pick it yourself and keep going. Only stop for me if it
> loosens a fire or safety rule, or at a stage boundary, and then bring everything batched."

## D-23Nov.23 (23 Nov 2026): one sub-circuit at a time

> "Surely the standing rules will also encompass our entire philosophy of one sub circuit at a time. The latest
> direction we’ve settled on."
>
> "You have to take it subsystem by subsystem, and the components of a certain subsystem are probably going to be
> grouped together anyways, and they are. So you do them one at a time, and I'm happy that we've converged on that
> now with our more recent work."
>
> "You look at every subcircuit, you look at what wiring has to stay within its locality, and you get that done
> first, and you get it done as tightly as possible. And then you branch out and you look at like things that
> connect to one another. Like you look at subcircuits, then you look at power distribution, if anything. And then
> you look at connections between adjacent and further away subcircuits. Of course, you need to like bake in the
> hard copper as well."

Earlier forms of the same idea, in his words: "I'm happy that we're going to go into subsystem by subsystem next."
(19 Nov); "One sheet at a time, ERC clean, I review each before the next." (schematics, 21 Nov); "one board at a
time, Burrito first" (layout, 21 Nov). *Extended to placement by D-4Dec.4 (2 Dec).* The method as it runs now is
[the midpoint review](docs/briefs/burrito-midpoint-review.md), which he accepted on 23 Nov: "I agree to all above.
Read them."

## D-24Nov.1 (24 Nov 2026): every passive at its chip, by name and pin

Given after the re-check Fable asked for found most of Burrito's chip capacitors far from their chips, with nothing
checking them. Dictated, so "pastors are closed" means "passives are close".

> "The above probably need some sort of it needs to be an operating rule like make sure that all the pastors are
> closed will actually look at them make a rule for each of them like an acceptable distance and then fix it"
>
> "That's every passive that serves a chip, not only the capacitors: resistors, inductors and ferrites too."
>
> "Each rule names the part and the pin it serves, so no other part can satisfy it. Where a part can't get inside
> its distance, say why and what it would take, and batch those for me."
>
> "The whole point is that you look at every single passive and you figure out how far does it actually need to be.
> Or another way of putting it is like, how close can it be whilst still doing its job?"
>
> "I want you to make it a standing rule so that we don't ever forget this."

How it runs: every passive that serves a chip gets its own row in the layout spec, naming the part, the chip and the
pin, with the distance its job needs; the build checks every row. A rule that any part on a net can satisfy is not
one of these.

## D-24Nov.3 (24 Nov 2026): the meta rule, learnings from a reasoning turn become rules once approved

> "And can you update the contract here somehow; perhaps in the rule file, that when we switch back to fable and have
> such an introspective moment you add them to adjust how we operate going on once I approve? The meta rule ;)"

How it runs: when the work goes back to the reasoning model (Fable) and a review draws out learnings, Claude writes
them up as candidate rules. Once Seán approves, Claude appends them here as approved, with his go-ahead quoted and a
D- number, and they hold from then on. Nothing is added before he approves.

## D-24Nov.4 (24 Nov 2026): eight operating rules from the review of the passives batch

Asked for and approved by Seán; written by Claude (Fable) and logged as written. "Today" below is 24 November 2026.

> "So what learnings can we transfer into things we can log in the operating rule file for this work?"
>
> "Log the above as you’ve written them also"

Six learnings would have changed today, and all carry to Churro:

1. **A block is done when all of it is done.** Inside a block the order is the chip, its own parts at their pins,
   then its copper. Lock it only when every rule in it passes.
   - **Today:** power parts 1 to 3 were logged done on their copper alone. U101, U1101 and U1401 never had their
     small parts placed, and U101's own 6 A copper then boxed in its pins.
   - **Extends:** one sub-circuit at a time.
2. **Every check says how many things it measured, and is proven on a planted miss.** Zero misses out of zero
   measured is a failure.
   - **Today:** the old capacitor rule let any capacitor on a net answer, so it passed with 82 of 118 far away. A
     supply rule did the same before 23 November: it measured nothing. We already plant a violation for every DRC
     rule; the placement rules never got that.
   - **Extends:** never report a check you didn't run.
3. **A miss has three suspects: the tool, the rule and the board. Clear them in that order.**
   - **Tool:** pick one spot that looks free and make the tool say why it refuses it.
   - **Rule:** work the distance from the part's job and write the working down. Any re-rule that turns a miss into
     a pass comes to you.
   - **Today:** Opus treated all 24 as the board's fault, and nine were the rule's. Before that, four faults in the
     mover had it reporting no room beside open board. Probing one refused spot at a time exposed them.
4. **What leaves a high-energy rail leaves through its resistor, and the resistor sits at the rail.** That covers
   divider tops and sense and monitor lines. A divider's bottom and any filter cap sit at the pin.
   - **Today:** five parts were placed this way and ruled the other way, and one proposed fix would have run unfused
     battery across the board.
5. **Scarce room goes by consequence.** Rank a chip's parts by what an upset costs, and place in that order.
   - **Today:** the one strip under U101 went to whichever part the mover reached first, and ILIM was left out.
6. **Read the chip maker's layout section before placing a chip's parts, and cite it in the rule.**
   - **Today:** every distance came from general reasoning or my memory of TI's text. Nobody opened a datasheet.
   - **Extends:** "Look them up; don't work from memory", which so far names only JLC's numbers.

Two smaller ones:

- **Long jobs save as they go.** A 32-minute run was lost to a 30-minute limit. It belongs under "checkpoint often".
- **A reader who didn't do the work closes each block.** Today's two biggest finds came that way. It costs Fable
  usage, so whether it becomes a rule is your call. He logged it with the rest.

## D-24Nov.6 (24 Nov 2026): a written exception counts as a miss until approved, with its mitigation in place

Proposed by Claude (Fable) after the review of D-24Nov.5; approved by Seán and logged as written.

> "On the candidate rule I agree."

- A written exception counts as a miss until you approve it, and its mitigation is drawn or checked, not only
  written.
  - **Today:** exceptions went from the two you agreed to nine in one pass, and two rest on routing nobody has drawn.

How it runs: each exception in spec.NEAR_EXCEPTIONS carries who approved it (a D- number) and, where its reason leans
on something, a check the build runs on the board: the node drawn on L3 and touching every pad, another part's rule
holding, or a part within reach of a pin. A missing approval or a failed check keeps the miss a miss, saying which.


## D-24Nov.11 (24 Nov 2026): three rules from Fable's review of step 5

Proposed by Claude (Fable) after step 5's routing trial; approved by Seán and logged in Claude's words.

> "Ok agreed on all fronts."

1. **A cause goes in the record only once the router's log or a measurement shows it.** Until then it is written as
   unknown, or as a guess and labelled one.
   - **Today:** three causes went into decisions.md and the log before anyone read the router's log: the crystal
     guard pour, USB D+ across SWDIO's lane, and D+'s join closing USB_VBUS's way. The next trial disproved the
     first, a measurement the second, and the third is still unknown.
2. **Scripted copper leaves a fine-pitch pin square to its row and stays out of other pins' lanes.** A pin's lane is
   the strip straight out from its end, as wide as its pad and 1.5 mm long. The build counts the lanes that other
   nets' scripted copper crosses, proven on a planted crossing, and the L1 router treats the lanes as obstacles.
   - **Today:** FLIGHT_LSE_IN ran along U201's pin row across the lanes of pins 4 to 7, through the 0.54 mm between
     pin 6 and C207, its own capacitor. A one-second count catches what took a nine-minute trial to show.
3. **One block, one trial, alone on the machine, watched by one monitor.** Nothing is reported or committed until it
   finishes, and a result that beats an approved call is a proposal until then.
   - **Today:** one trial was killed by a build run beside it, another was stopped early and its partial count
     reported, and "no via pair needed" for USB went into the record before its trial finished, which then withdrew
     it.

## D-24Nov.13 (24 Nov 2026): two rules from Fable's second review of step 5

Proposed by Claude (Fable) after the second trial of step 5; approved by Seán and logged in Claude's words.

> "I approve all Fables calls above, including the 2 candidate rules, and the hand to opus in order plan. GO"

1. **Judge a routing trial by its nets.** A net open two trials running, with the router's reason for it, is a
   finding to act on. The open count is read only against the gate of 25; the rails stay at none open. A stop line
   set inside the trial's own run-to-run spread steers by noise.
   - **Today:** the count went 1, 9, 6 with different nets each time. Only four nets were open twice running:
     FLIGHT_NRST, GNSS_TX, COMMS_SWDIO and USB_VBUS.
2. **A check passes at zero.** Anything a check lists that nobody will fix gets an approved exception or leaves the
   check's scope, so a non-zero result always means something new.
   - **Today:** the lane count listed 10 crossings, 7 of them from older blocks' copper, and some harmless: a pin
     whose own net is already drawn whole needs no lane.

## D-24Nov.15 (24 Nov 2026): two rules from Fable's third review of step 5

Proposed by Claude (Fable) after step 5's last three trials; approved by Seán and logged in Claude's words.

> "I approve all above. GO."

1. **Before a router's route is frozen, count what it closes.** That is the plane-pad vias it takes, the in-pad via
   sites of its neighbours' pins it covers, and the nets left open beside it in the trial it came from. A route that
   lies beside a net that failed in that trial isn't frozen as it is.
   - **Today:** FLIGHT_NRST's route was frozen from a trial in which ADC_PYRO1_CONTINUITY failed at U201.18. Its L6
     leg covers the in-pad via sites of U201's pins 15 and 16 and passes 0.07 mm from pin 17's, the router has named
     it as a blocker for pin 18 in both trials since, and U2301.2 lost its GND via beside it.
2. **A trial's result includes the plane pads.** A plane pad with no via and no drawn join to one is open, and "the
   rails stay at none open" covers it.
   - **Today:** the fan-out's misses went from 55 to 56 when the three nets were frozen (U2301.2, the reset
     supervisor's GND pin), and no count the trial reported showed it.

## D-24Nov.16 (24 Nov 2026): two rules from Fable's review of the open plane pads

Proposed by Claude (Fable) after the trial first counted plane pads; approved by Seán and logged in Claude's words.

> "I approve all above. Go"

1. **A trial counts every kind of connection the board needs.** Nets, rails, plane pads, and whatever else the
   board must join. A kind it doesn't count yet is named as uncounted in every result, so a clean count can't be
   read as a clean board.
   - **Today:** the trials reported nets and rails for days while 53 plane pads had no via and no drawn join, and
     nothing in any result said plane pads went uncounted.
2. **A proposal that goes ahead by default is written as steps in the plan when it's made, each with the block that
   draws it.** "Going ahead unless Seán says no" is a decision with work attached, and work nobody has placed in the
   order doesn't get done.
   - **Today:** stage C step 3's Open row ("the decoupling fanout is pin to capacitor on L1 ... going ahead unless
     Seán says no", told 23 Nov) was never turned into a step, so the supply pins it covers stayed unjoined.

## D-25Nov.1 (25 Nov 2026): the hand-off

> "I want it such that after the next opus turn I should be able to open the kicad files for burrito and do the final
> cleaning of everything up myself. I do not care if the version that Opus saves after this next turn does not have
> all nets closed. Thats why we have this human in the loop. I will close it." "I the human am taking over from here
> on out."

*Supersedes D-21Nov.21 for Burrito's board.*

*Superseded in part by D-4Dec.7 (3 Dec): Opus places vias and each subcircuit's copper again, nothing global; on
4 Dec Seán handed over the open nets too.*

## D-1Dec.12 (1 Dec 2026): test points are renumbered once the islands are placed

> "Renumber the test points once the islands are placed." (1 Dec, in his brief for Fable's review)
>
> "I’ve read through all of fables architecture calls here and I agree with each. I have no notes." (1 Dec)

*Supersedes D-23Nov.21.*

## D-4Dec.4 (2 Dec 2026): placement subsystem by subsystem, then tessellate

> "i want you to solve the placement of each electrical subsystem. in each band. one at a time. and then tesselate
> them. no routing… lets attack this properly"

*Extends D-23Nov.23 to placement.*

## D-4Dec.5 (2 Dec 2026): every connector at the edge

> "i dislike having any connector not at the edge of the board"

*Restates D-21Nov.24 for every connector.*

## D-4Dec.6 (2 Dec 2026): no free space

> "pack them tighter. there is a lot of unused space"
>
> "why do we have that free space. just make the board less long please"

## D-4Dec.7 (3 and 4 Dec 2026): Opus places vias and subcircuit copper, nothing global

*Superseded in part by D-15Dec.1 (15 Dec): Claude routes between blocks too.*

> "it may place the vias" (3 Dec)
>
> "opus may place the copper traces for individual subcircuits / use an autorouter to solve each individual one. but
> nothing global. i will attack that" (3 Dec 00:04)
>
> "Do one subcircuit at a time, and I want you to visibly look at each subcircuit as you're solving them" (3 Dec
> 14:51)
>
> "I want you to solve the 7 open." (4 Dec)

*Supersedes D-25Nov.1 in part.*

## D-4Dec.8 (3 Dec 2026): packing like a human board

> Parts "literally edge to edge" beside others at 0.5–2 mm "just feels kind of incoherent"; human boards are
> "tessellated the shit together tightly… the courtyards are basically like super close"; no passives jutting out of
> their group; "I liked how you like duplicated the setup across each of them"; check each subsystem for parts
> "weirdly out of whack with all of the others" before I open it

## D-4Dec.9 (3 Dec 2026): no jerky traces

> "you see how those intense blue and green traces are jerky and wrapping, please dont make traces that look like
> that"

## D-4Dec.10 (3 Dec 2026): silk text

> "1mm text min is good rule to have. but dont want silly names"

## D-4Dec.11 (3 Dec 2026): LED labels by their LEDs

> "the silkscreen for the indicating led was by the corresponding led"

## Candidates waiting for Seán's approval (D-24Nov.3), 4 Dec 2026

Not rules yet. Each goes in with a D- number once he approves it, or out if he doesn't.

From Seán, 3 Dec 22:00:

- Trace width step-downs, and branches to several pads, that "look strange". Today `necks.py` steps a wide track
  down to the pad's width on its last stretch into a smaller pad, so the step sits at the pad, and `junctions.py`
  lists any width change or branch away from a pad or via. Whether that is the rule he means is his call.

Built into the solver and checks since 1 December and written nowhere else (scripts in `hardware/burrito/tools/pcb/`),
in Claude's words:

1. No via within 0.2 mm of an LGA sensor's courtyard, or within 0.32 mm of a Tag-Connect's via keep-out
   (`groute.py`). A hand-placed via breaks the first on purpose: in the U3104 re-place in hand on 4 Dec, the GND via for pins 2/3
   sits 0.03 mm outside the package body, inside the 0.2 mm.
2. Outer-layer signal copper, courtyards and silk keep out of a 4 mm circle round each mounting hole's centre, the
   washer (`groute.py`, `compact.py`, `silkplace.py`, `fuse_spot.py`).
3. Copper stays 0.3 mm from the board edge; silk 0.3 mm (`silkcheck.py`), and the silk placer keeps a 0.4 mm band.
4. A route longer than 1.6 × its pad clusters' spanning tree + 2.5 mm is refused (`rr.py`); single hard nets have run
   with 3 or 4 × on 4 Dec.
5. Rip-up, tidy and cleanup change only trial copper (not in the placement-stage BASE, commit `e8ee75b`); fire-class
   nets lose only islands and copper their own net fully covers.
6. No pass may lose a net: a net joined before a pass and open after it gets its old copper back (`fixloss.py`,
   `rr.py --keepfail`, `netrevert.py`).
7. Routed copper is pulled taut between anchors: straight, or one 45° bend and a straight (`tidy.py`, for D-4Dec.9).
8. Passives pack by cost: distance from each pad to its net's partner, a pull toward the group's fixed parts, and
   credit for courtyard contact; courtyards may touch, never overlap; the pyro channels move as one (`compact.py`).
9. Silk text clears pads and other text by 0.15 mm and vias by 0.1 mm; LED labels are 1.0 mm text with a 0.15 mm line
   (`silkcheck.py`, `labels.py`).
10. An LGA keep-out covers the rectangle between the pad rows, not the whole body (`lgazones.py`); GND leaves each LGA
    pad outward by a stub the same as its neighbour's (`gndtrace.py`, by hand on U3104 pins 2/3).
11. TN0018's 2 mm from a screw hole is counted from the hole's 6.4 mm pad, not the drill. D-3Dec.3 counted from the
    drill (≥ 2.9 mm); the U3104 re-place in hand on 4 Dec moves it 0.55 mm right, 2.1 mm clear of H3's pad.
12. A pin boxed in by its neighbours may escape through a via between a 0402's two pads, partly in one pad, under the
    resistor's body (R3108's `ST_MOSI` in the same re-place; filled and capped vias, D-22Nov.29).
13. Two vias of one net whose drills sit closer than 0.25 mm edge to edge lose one (`dupfix.py`, `dupvia.py`).
14. A hand edit is checked against the router's clearances before routing goes on (`chk.py`).

## D-4Dec.13 (4 Dec 2026): fifteen rules from the solver and checks, approved

The candidates listed above on 4 Dec, approved by Seán and logged in Claude's words.

> "14 candidate solver rules, plus your width step-down candidate (D-24Nov.3). Add them."

1. **No odd width steps or branches.** No trace width step-downs, and no branches to several pads, that look strange.
   Where a wide track meets a smaller pad, the step sits at the pad (`necks.py`); a width change or branch away from a
   pad or via is listed (`junctions.py`). His candidate, 3 Dec 22:00.
2. **No via within 0.2 mm of an LGA sensor's courtyard, or within 0.32 mm of a Tag-Connect's via keep-out.** A hand via
   may break the first on purpose, outside the package body (U3104's GND via, 4 Dec).
3. **A 4 mm washer circle round each mounting hole's centre** keeps out outer-layer signal copper, courtyards and silk.
4. **Copper stays 0.3 mm from the board edge, silk 0.3 mm**; the silk placer keeps a 0.4 mm band.
5. **A route longer than 1.6 × its pad clusters' spanning tree + 2.5 mm is refused**, raised to 3 or 4 × for a single
   hard net, never as a default.
6. **Rip-up, tidy and cleanup change only trial copper** (not in the placement-stage BASE, commit `e8ee75b`); fire-class
   nets lose only islands and copper their own net fully covers.
7. **No pass may lose a net.** A net joined before a pass and open after it gets its old copper back.
8. **Routed copper is pulled taut between anchors:** straight, or one 45° bend and a straight (D-4Dec.9).
9. **Passives pack by cost:** distance from each pad to its net's partner, a pull toward the group's fixed parts and
   credit for courtyard contact; courtyards may touch, never overlap; the pyro channels move as one.
10. **Silk text clears pads and other text by 0.15 mm and vias by 0.1 mm; LED labels are 1.0 mm text with a 0.15 mm
    line.**
    *Amended by D-16Dec.1 (16 Dec): a board's back art may cross its filled, capped vias.*
11. **An LGA keep-out covers the rectangle between the pad rows; GND leaves each LGA pad outward by a stub the same as
    its neighbour's.**
12. **TN0018's 2 mm from a screw hole is counted from the hole's 6.4 mm pad, not the drill.**
13. **A pin boxed in by its neighbours may escape through a via between a 0402's two pads, partly in one pad, under the
    resistor's body** (filled and capped vias, D-22Nov.29).
14. **Two vias of one net whose drills sit closer than 0.25 mm edge to edge lose one.**
15. **A hand edit is checked against the router's clearances before routing goes on** (`chk.py`).


## D-7Dec.1 to D-7Dec.5 (7 Dec 2026): five layout rules from what Seán caught by eye, approved

Proposed by Claude on 7 Dec after the weird-trace pass, approved by Seán and logged in Claude's words as he approved
them (D-24Nov.3). His catches, in his words:

> "sometimes when you try and step down a trace to like a different thickness or… branch it to a couple of different
> pads, it… looks strange" (Thu 3 Dec, 21:15)
>
> "I spy… a 90 degree bend on the can trace connector side" (Fri 4 Dec, 23:14)
>
> "we also need to make sure that those things i caught become operating rules, can lines are routed as pair etc"
> (Mon 7 Dec, 16:48)
>
> "I approve the rules" (Mon 7 Dec)

They add to D-4Dec.13's rules 1 (no odd width steps or branches), 8 (taut traces), 11 (the LGA keep-out) and 12
(TN0018's 2 mm from the hole's pad), which already covered the flight IMU's keep-out and the screw-hole distance.

1. **D-7Dec.1 Pairs coupled.** Every +/− pair (CAN, CAN2, USB_D, USB_CONN_D) runs coupled at its .dru width and gap
   from pad to pad. It uncouples only in the pad fan-out, with both legs mirrored. `dpcheck.py` passes before a commit.
2. **D-7Dec.2 No 90°.** Every corner is 45° (an arc is allowed on RF), with no V dips or peaks, and a trace enters a pad
   straight. `weird.py` (tools/pcb) runs after every copper pass, with no new hits allowed.
3. **D-7Dec.3 How widths step and branch.**
   - (a) One width ladder: 0.15, 0.2, 0.25, 0.3, 0.4, 0.6, 0.8, 1.0, 1.5 and 2.0 mm, plus the impedance widths
     (0.151 mm RF, 0.154 mm USB).
   - (b) One width between two anchors (pads or vias); a step happens only at a pad or via.
   - (c) A neck is one straight segment, no wider than the pad and no longer than 1 mm.
   - (d) No stacked segments of different widths.
   - (e) A branch is a T at a pad or via, or a pour; never mid-run.
   - (f) Repeated channels (pyro 1–3, CAN 1–2) get identical copper.
4. **D-7Dec.4 Pad rows join straight.** Same-net pads in a row are joined by one bar along the row, or a pour. Never
   crossing diagonals.
5. **D-7Dec.5 No off-angle stubs or tiny jogs.** Segments run at 0/45/90° only (except into a rotated part's pad); no jog
   under 0.25 mm.


## D-7Dec.9 (7 Dec 2026): what D-7Dec.3 (e) covers

D-7Dec.3 (e) as written ("A branch is a T at a pad or via, or a pour; never mid-run") caught 79 ordinary T joins on
signal nets as well. Asked what it should cover, Seán picked option (c) of three, in Claude's words as he approved it
(D-24Nov.3):

> "3c" (Mon 7 Dec)

1. **D-7Dec.9 (e)'s scope.** A T join off a pad or via is moved onto the pad (or a via) when either leg is 0.4 mm or
   wider, or when a same-net pad lies within 1 mm of the join. Other T joins on thin signal traces stay where the
   router put them. `tools/pcb/wtrace/tees.py` lists the joins in scope; none are added after a copper pass, and any
   one kept is written down with what holds it.


## D-10Dec.5 (10 Dec 2026): pre-order protocol

> "It's all going through one basket anyways. I work with you to select what needs changes and give to him for
> approval then we order." (Thu 10 Dec)

1. **D-10Dec.5 One basket, drop-ins approved by the owner.** Every board in an order goes in one JLC basket. Before
   ordering, Seán and Claude check each board's BOM against JLC stock and pick drop-ins (same footprint, same function)
   for the parts that need them; the board's owner approves the swaps; then the order goes.

## D-14Dec.15 (14 Dec 2026): a power passive's rule names the loop

Proposed by Claude (Fable) in its review of Churro's layout plan; approved by Seán and logged in Claude's words
(D-24Nov.3).

> "5  j'approuve"

1. **A power passive's rule names the pins of both its pads, not one distance.** A capacitor in a switching loop is
   measured pad by pad: one pad to the power pin it serves, the other to the ground pin that closes the loop.
   - **Today:** Churro's first plan gave the BQ25886's SYS capacitors one 1.5 mm distance to the SYS pins. In a boost
     the loop that switches is SYS to GND, and the SW pins sit between them, so a single distance could pass with
     the loop wide open.

## D-14Dec.16 (14 Dec 2026): no part names on the silkscreen by default

Asked for by Seán when he saw Churro's first charger block; the wording is Claude's (Fable), approved by Seán.

> "aussi pourquoi est que les noms sérigraphie visible? les supprimer comme defaut, et cre une regle"
>
> "1.oui"

1. **Every footprint's reference text is hidden on the silkscreen when a board is built.** A name goes back only where
   someone at the bench needs it, and each one is a choice written in the board's spec: connector and test-point names,
   LED labels beside their LEDs (D-4Dec.11), the board's name. Pin-1 and polarity marks are footprint graphics, not
   names, and stay. D-4Dec.10 still sets the size of any text that is shown.
   - **Today:** Churro's block placer printed every passive's name inside the 13 × 12 mm charger block. Burrito
     already worked this way: only its 33 test points are named on the silkscreen; the chips' names are on the
     fabrication layer, which isn't printed.

## D-14Dec.17 (14 Dec 2026): a part may sit at 45° to close a power loop

Proposed by Claude (Fable) in its review of Churro's first charger block; approved by Seán and logged in Claude's
words (D-24Nov.3).

> "3.oui, le mis dans les regleges"

1. **A passive whose rule names both its pads (D-14Dec.15) may be placed at 45° when that closes its loop shortest.**
   Every other part stays at 0°, 90°, 180° or 270°. The placer tries 45° steps only for those parts.
   - **Today:** on the BQ25886 the SYS pins and the GND pins sit on two sides of one corner, with SW between them.
     At 90° steps the first SYS capacitor missed its 1.5 mm by less than 0.05 mm; the rule wasn't widened, and the
     tool was suspected first (D-24Nov.4 rule 3). With 45° allowed the SYS capacitors stayed square: the corner went
     to the PMID capacitor and the inductor, and the miss was 52 nm, its courtyard touching the chip's. The bootstrap
     capacitor took 45°: its BTST pad sits 0.9 mm from its pin, against 1.4 mm square.

## D-15Dec.1 (15 Dec 2026): Claude routes between blocks too

> "2. Toi. Je ne route pas entre les blocs."

The answer to whether Seán or Claude routes Churro's connections between blocks (STAT and PG to the TCA9535, TS to
the pack connector and the ADS1115, then the Kelvin lines, I²C and LEDs). *Supersedes D-4Dec.7 in part* ("nothing
global. i will attack that"): the rest of that rule holds, one subcircuit or connection at a time, each looked at as
it is solved.

## D-16Dec.1 (16 Dec 2026): a board's back art may cross its capped vias

Asked by Claude (Opus) when Churro's back art found no room under D-4Dec.13 rule 10; Seán's answer. The wording is
Claude's.

> "1. L'art du dos passe-t-il sur les vias bouchés, comme sur Burrito ? [...] Défaut : oui."
>
> "1: oui"

1. **The back's art (the board's name and texts on the back, its drawings, logo and waves) may cross filled, capped
   and tented vias.** D-4Dec.13 rule 10's 0.1 mm from vias still holds for every other silk text and mark, on both
   sides; pads and exposed copper stay clear as before.
   - **Today:** under rule 10 Churro's back had no room for its name, test point legend, parts list or churro: its
     211 vias are spread over the back. Burrito's back already crosses about 480 of its 1,088 vias. Churro's back art
     comes within 0.1 mm of 119 vias; KiCad's DRC doesn't flag silk over tented vias. `silkcheck.py` skips the via
     test for the board's back silk only.
