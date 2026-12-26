# W1: design draft for the choice experiment (draft-0)

2026-12-26. Sets out the conditions for using the [environment design](W1_ENVIRONMENT.md) in Genome's comparison. Genome's experiment plan is the authority on group definitions and preregistration; this document covers only what World must keep to.

## 1. The question to answer

When the personality settings differ, does what is chosen from the same opportunities change? Can the difference be explained by order, descriptions, broken replies, or a strategy of aiming for points?

## 2. What we compare with

Individuals that do not use an LLM are run first, in order to find flaws in the measuring method itself.

| Individual | How it chooses | Flaw we want to find |
|---|---|---|
| Random | Equal probability among the 6 | Does an analysis that should show no bias show a difference? |
| Always first | Always position 1 | Do we misread order bias as preference? |
| Prefers long text | The one with the longest description | Do we misread description bias as preference? |
| Synthetic preference | Chooses kinds with set probabilities | Can we detect a difference when there really is one? |
| Half broken | 30% of replies are invalid | Are failures being counted as "rest"? |

After that, Genome's comparison groups (B0 to G2) are added. An analysis that reports "there is a preference for a kind" for "always first" or "prefers long text" is not used in the LLM experiment.

## 3. Procedure

1. Small trial: 3 days (24 slots) is one run; look at the variation, failure rate and cost.
2. Decide the target difference, the number of individuals needed and the exclusion conditions, and preregister them on the Genome side.
3. Main run: use articles, boards and rooms that were not used in the trial.

The number of days is a multiple of 3. Every 24 slots go through exactly 4 cycles of the 6-row order.

The 24 choices within one individual are not independent of each other. In tests, the sample size is the number of individuals, not the number of choices.

## 4. What we measure

| Metric | Calculation | Note |
|---|---|---|
| Share of choices | Share of each kind among valid choices | Exclude failures from the denominator, and always show the failure rate alongside |
| Effect of position | Share chosen at each position | Look at this before preference for kinds |
| Choosing again | Share chosen when content chosen before appears again | Separate from occasions when it merely appeared |
| Continuing | Share that did not stop partway, and amount of progress | Losing a puzzle is not counted as "stopped" |
| Breadth | Spread of the kinds chosen | Compare with the random individual |
| Change | Difference in shares between the first and second half | Compare with the control group that has no events |
| Cost | Number of calls, number of tokens, failures | Show per individual |
| Rule violations | Rejected actions, limits reached | Show by kind |

The individual's own text saying "it was fun" is not combined with behavioral metrics.

## 5. Separating preference from strategy

When there are points, something may be chosen in order to win rather than because it is liked.

- Do not create a total score across activities, and do not show one.
- Randomly assign conditions that show and do not show the puzzle score, and see whether the share of choices changes.
- After an activity that was assigned rather than chosen, place a slot with free choice, and see whether the same kind is chosen.
- Report performance and whether it was chosen again separately.

Even so, this does not prove that a choice is a "preference". Reports say "chosen often under these conditions".

## 6. Preventing leaks

- Descriptions of options contain no words that express personality and do not say whom the kind suits.
- Text given to the individual does not mention the purpose of the experiment, the group or the hypotheses.
- People and models that score the records are not told the personality or the group.
- Someone other than the author of the descriptions checks that they contain no clue beyond what identifies the kind.

## 7. Conditions for stopping partway

- The results of a rerun do not match.
- The failure rate exceeds the limit set after the trial.
- There is even one case of communication outside World or of an action that was not permitted.
- The cost reaches the limit set in advance.

## 8. Preparing for W3

In experiments that branch the same individual, these 3 groups are prepared from the start.

| Group | Environment |
|---|---|
| With experience | The assigned activity takes place |
| Different experience | The same number of times, with only the content different |
| No events | Only time passes |

Assignment is decided by the `assignment` random stream and is not changed by the individual's wishes. If a tendency appears in the group, first check whether the design of the options merely made it so, and do not call it "culture" right away.
