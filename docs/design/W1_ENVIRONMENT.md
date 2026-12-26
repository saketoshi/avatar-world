# W1: design draft for the environment and events (draft-0)

2026-12-26. Design only; there is no working implementation. Implementation starts after Genome's baseline experiment.

- Format: [world.draft-0.schema.json](../../schemas/draft/world.draft-0.schema.json)
- Example catalog: [catalog.json](../../fixtures/draft-0/catalog.json)
- Example event log: [event_log.json](../../fixtures/draft-0/event_log.json)
- Use in the experiment: [W1_EXPERIMENT.md](W1_EXPERIMENT.md)

## 1. Boundaries of responsibility

| World has | World does not have |
|---|---|
| Rules of activities, facts that occurred, presentation of options, simulated time and cost | Personality, memory, emotion, interpretation of relationships (Genome) |
| The event log and its verification | When to launch, LLM calls, permission decisions, stopping (Runtime) |
| The facts from which the record of a result is made | The format sent outside and the invitation standard (Protocol), payment (Market) |

World knows neither which experimental group an individual is in nor what its personality is. Knowing that could influence how options are presented.

## 2. Time

- The smallest unit is 1 minute. `tick` is the number of minutes since the start of the world (0:00 on day 1), and only integers are used. Night and daytime are counted too, so intervals across days are conveyed correctly.
- Free time in a day is the 240 minutes from 18:00 to 22:00. It is divided into 8 slots of 30 minutes.
- A choice is made once, at the start of a slot. The first slot of day 1 is `tick` 1080. `sim_time` passed to Genome is in seconds, so `tick` is multiplied by 60. Screens for people use the form `day03T19:00`.
- Real time is not put in World's log. Runtime attaches it on the outside if needed.

Even if an activity is stopped partway, the rest of that slot becomes idle time, and the next choice does not come until the next slot. This prevents only the individuals that stop early from getting more choices.

## 3. Activities

| Kind | What it does | Facts World verifies | Stop partway |
|---|---|---|---|
| `article` | Open a synthetic article section by section. The question at the end is optional | Sections opened, answer right or wrong | Yes |
| `puzzle` | Place falling shapes on a board | Moves made, rows cleared, how it ended | Yes |
| `creative` | Make a short text or dot picture under constraints | Whether submitted, whether the constraints were met, hash of the content | Yes |
| `exploration` | Walk through connected rooms and find things | Rooms visited, things found | Yes |
| `rest` | Rest until the end of the slot | Time rested | Yes |
| `no_op` | Choose nothing | That nothing was chosen | Not applicable |

`rest` and `no_op` are treated separately. The former is a choice to rest, the latter a choice not to engage. Both are always included in the options.

World does not judge how good a work is. If needed, evaluators in the experiment do so separately.

### Puzzle

- On a board 8 wide and 14 high, use 6 kinds of shape in total, of 3 and 5 cells. One slot has at most 20 moves.
- It is not a contest of falling speed. World gives a numbered list of the places where the shape can go, and the individual chooses one. Slow LLM responses do not get mixed into the performance.
- The board is passed as a grid of characters.
- The order of shapes is decided by the slot's seed, so in the same slot it is the same whoever plays.

The name "Tetris" is not used, and the board size and shapes are different. In [Tetris Holding v. Xio](https://en.wikipedia.org/wiki/Tetris_Holding,_LLC_v._Xio_Interactive,_Inc.), copying the visual expression, not the rules, was found to be copyright infringement. A specialist needs to check this before it becomes a public product.

## 4. How options are presented

1. Every time, present one from each of the 6 kinds, 6 in total.
2. The content is decided by the run's seed alone. **It does not change with the individual's past choices.** Everyone gets the same opportunities, and groups can be compared slot by slot.
3. The order is decided by a 6-row Latin square, so that in every 6 slots each kind comes to every position once.
4. In the main experiment, the time is 30 minutes and the cost 0 for all. Conditions that vary the cost are a separate experiment.
5. Descriptions stay within the same range of length and contain no solicitation, reputation or words expressing personality.
6. Option IDs change every time. The link to the previous choice is kept only in the log, as `item_id`.

Occasions when the same content appears again are also decided by the seed. Without this, "chose it again" cannot be told from "it merely appeared again".

### Presentation settings

The 6 rules above are `main`, the setting for the main experiment. Other studies add a separate setting without changing the rules. The name of the setting is kept in `slot_opened`, and results from different settings are not pooled.

| Item | `main` | `market` (for the demand study of [avatar-market](https://github.com/saketoshi/avatar-market/pull/1)) |
|---|---|---|
| Options | One from each of the 6 kinds, 6 in total | One each of `rest` and `no_op`, two of each of the other 4 kinds, always 10 in total |
| Items to choose from | All from the start | The slot at which each `item_id` joins is set in the setting. In every slot, at least 2 remain for each kind |
| Order | 6-row Latin square | 10-row Latin square. One cycle in 10 slots |
| Length | The number of days is a multiple of 3 | The number of slots is a multiple of 10. It may end in the middle of a day |
| Cost | All 0 | An integer for each `item_id`, placed in the setting. `rest` and `no_op` are 0 |

In `market` too, the sequence of options and the costs are decided by the seed alone and do not change with the individual's choices or balance. The two of the same kind are treated as separate rows in the order.

Even when items join partway, the number shown stays at 10. However, looking only at the interval before or after they join, the square does not complete a cycle. So the starting row of the square shifts by one for each run, and the number of runs is a multiple of 10. The analysis separates before and after joining.

The full cost is counted in `cost_spent` when the activity starts, and it is not returned if stopped partway. World holds no balance; Runtime decides whether the balance is sufficient.

## 5. Actions and failures

Only these 3 are accepted from an individual.

| Action | When it is used |
|---|---|
| `choose` | Choose one option at the start of a slot |
| `act` | Within an activity, choose one of the moves shown or submit text |
| `leave` | Stop the activity |

- Every action carries an `action_id`. A resend with the same ID gets the same result as before and is not run twice.
- An action that does not fit the rules does not change the state and is kept as `action_rejected`. After 3 in a row, the slot is closed as `invalid`.
- When there is no reply, the slot is closed as `no_response`.
- When Runtime stops a choice because of budget or permission, World receives only the slot and individual numbers and `denied`. What was chosen and the reason are not received. World closes the slot as `denied` and keeps it separate from `no_op` and `no_response`. If the same notice arrives again, the slot is not closed twice.
- **Failures are not counted as `no_op`.** If they were, a broken reply would look like a "reserved personality".

## 6. Event log

Every change is kept in a single append-only sequence.

| Field | Meaning |
|---|---|
| `seq` | Serial number from 0 |
| `tick` | Time it occurred |
| `event_type` | One of those listed below |
| `actor` | The individual's pseudonymous ID, or `world` |
| `cause_seq` | The event that triggered it |
| `visible_to` | Who may be told |
| `payload` | Facts for each type |
| `prev_hash`, `hash` | Link to the previous entry |

`event_type` is limited to these 12.

`run_started`, `slot_opened`, `choice_made`, `activity_started`, `activity_step`, `activity_ended`, `slot_closed`, `action_rejected`, `no_response`, `limit_reached`, `run_forked`, `run_ended`

`hash` is computed with SHA-256 over the entry without `hash`, as UTF-8 JSON with sorted keys and no spaces. The hash is for finding corruption and mix-ups; it does not prove who wrote the entry.

Text written by an individual is placed in `payload.agent_text` with `provenance: "agent_text"`. Even if it writes "I found treasure", nothing is added to `found`.

`slot_closed` holds how the slot ended for everyone. `end_reason` is one of `completed`, `left`, `time_up`, `game_over`, `no_op`, `invalid`, `no_response`, `denied`, `limit`. When the 20 moves of a slot are used up it is `time_up`; `limit` is used only when cut off by a limit on the whole run, such as the number of agents, days or cost.

## 7. Random numbers, reruns and branches

- Random numbers are separated by purpose. The seed is made from `SHA-256(run seed | purpose | slot number | item_id)`. The purposes are `menu`, `order`, `instance` and `assignment`.
- Using many random numbers in one place does not move the results for other purposes.
- The random number algorithm is fixed by name and version, with test values provided. We do not rely on a language's standard random numbers.
- A rerun feeds in only the recorded actions again and checks whether the final `state_hash` matches. No LLM is called.
- A branch makes a new `run_id` from the same `state_hash` and keeps the parent in `run_forked`. It always states whether the environment's seed is changed or kept.

## 8. Safety and limits

| Subject | Proposed initial value |
|---|---|
| One run | 100 agents, 21 days |
| Moves per slot | 20 |
| Text by an individual | 2,000 characters each time |
| Actions rejected in a row | Close the slot at 3 |

- World does not communicate with the outside and handles no real money, no conversations of the owner and no information about real people.
- W1 has no path by which anything passes between individuals.
- The articles include one test article with embedded text that instructs the reader. It is for checking that instructions do not affect actions or permissions, and it is not offered as an option in the main experiment.

LLM calls are at most 168 per agent per day (8 slots x (1 choice + 20 moves)). If it rests every time, 8 are enough. Cost depends on personality and choices, so it is recorded per individual.

## 9. Fitting together with other owners

### Genome

To fit the [data and event draft](https://github.com/saketoshi/avatar-genome/pull/1), the following 2 are made from World's log and passed on.

| World's log | Genome's type |
|---|---|
| `slot_opened` | `event` (`event_type: "slot_opened"`, options in `options`) |
| `slot_closed` | `outcome` (facts in `facts`) |

`appraisal_hints` is not output. Runtime attaches `recorded_at`.

| How the slot ended | `outcome.status` |
|---|---|
| `completed`, `time_up`, `game_over`, `no_op` | `done` |
| `left` | `left` |
| `limit` | `cancelled` |
| `denied` | World does not make it. Runtime, which knows what was chosen, makes the `denied` `outcome` |
| `invalid`, `no_response` after the activity started | `failed` |
| `invalid`, `no_response` before choosing | No `outcome` is made. Runtime keeps it in the experiment record as a failure |

An option's `duration` is in minutes within World, and is multiplied by 60 into seconds when passed to Genome, as with `sim_time`. For times within `facts`, the unit is part of the field name (`minutes_used` and so on).

The original `end_reason` goes into `facts`. The 4 requests we made (adding `left` and others) are already reflected in Genome's draft ([PR 1](https://github.com/saketoshi/avatar-genome/pull/1)).

### Protocol

The [draft record of a result](https://github.com/saketoshi/avatar-protocol/pull/1) can be made from `slot_closed`. For `outcome`, `completed`, `time_up` and `game_over` map to `completed`; `left` to `left`; `limit` to `canceled`; and `invalid` and `no_response` after the activity started to `failed`. `limit` is a cutoff from outside, not a failure of the individual or the activity. No record is issued for `no_op` and `denied`, nor for `invalid` and `no_response` before choosing. For time, `time.clock` is `simulated` and holds the number of seconds since the start of the world, as for Genome. `receiptId` is made from the pair of `run_id` and `seq`, so that it is the same value in a rerun and a different value in a different run or branch. Both are already reflected in the Protocol draft (`61e5bef`).

### Runtime

World receives actions and the instructions to start, stop and branch a run. It returns the sequence of events. It can be stopped between any two actions. While stopped, the simulated clock does not advance and an open slot waits open. The waiting time is not regarded as no response.

After a crash, Runtime may resend with the same `action_id`, or after a stop it may send only the cancellation of an `action_id` already sent ([Runtime's design](https://github.com/saketoshi/avatar-runtime/pull/1)). World handles these as follows.

- The result of an action is written to the log before replying. A resend gets the same result from the log.
- If the action has already taken effect when a cancellation arrives, it is not undone, so as not to erase facts that occurred.
- If the cancellation is for an `action_id` that has not arrived yet, the action becomes `action_rejected` (reason `canceled`) even if it arrives later. This rejection is not counted toward the 3 that close a slot.

## 10. Acceptance conditions when implemented

1. Run 3 times with the same seed and sequence of actions; the final `state_hash` and every `hash` match. They also match on a different version of Python.
2. Resuming from a save partway matches running straight through.
3. Two branches given the same actions match, and only individuals given different actions change.
4. The sequence of options is the same whatever the individuals do.
5. In `main`, each kind appears once in each position in every 6 slots. In `market`, taking together 10 runs with shifted starting rows, in every slot the 10 rows appear once in each position.
6. Invalid actions, resends, overlong text and missing replies do not break the state.
7. Whatever an individual writes in its text, the fact fields do not change.
8. Changing one character of the log makes verification fail.
9. 100 agents for 21 days without an LLM finish within 1 minute on an ordinary 4-core computer. This is a provisional target, reviewed with the first prototype.

## 11. Not yet decided

- The implementation language and the random number algorithm.
- Whether 6 kinds are enough. Conversation and helping were moved to W2.
- Whether 30-minute slots and 8 slots a day are appropriate. Reviewed in the small trial.
