# W0: comparison of existing environments

Survey of 2026-12-26. It covers the 3 named in the plan and 2 found as further candidates. For adoption decisions see [ADR 0001](../adr/0001-small-deterministic-world.md).

## Conclusion

**None is adopted as the base.** What W1 needs is a small environment where "the same seed and the same actions always lead to the same events", and none of the 3 named ones meets this as it is. We borrow these 3 ideas.

- generative_agents: save the whole state of a run and branch from it
- AI Town: line up every change in a single queue as an "input", and let only the engine rewrite the state
- OASIS: close the kinds of action with an enumeration, and make "do nothing" a proper action

## Versions checked

| Subject | Version | Last updated | License of the code |
|---|---|---|---|
| [generative_agents](https://github.com/joonspk-research/generative_agents) | `fe05a71` | 2023-08-11 | Apache-2.0 |
| [AI Town](https://github.com/a16z-infra/ai-town) | `9a1bd4c` | 2026-12-08 | MIT |
| [OASIS](https://github.com/camel-ai/oasis) | `d893432`; measured with 0.2.6 from PyPI | 2026-12-21 | Apache-2.0 |
| [Concordia](https://github.com/google-deepmind/concordia) | 2.4.0 from PyPI | 2026-03-06 | Apache-2.0 |
| [AgentSociety 2](https://pypi.org/project/agentsociety2/) | 2.12.0 from PyPI | 2026-11-24 | Apache-2.0 |

For AI Town, the URL in the plan was the original repository, which is still being updated.

Rights to things other than code need a separate check.

- The maps and character art in generative_agents are works by 3 artists, and the README asks users to support them. It does not say that Apache-2.0 extends to the art.
- The images in AI Town are works by several outside authors, and the README gives only the sources. The individual terms are unchecked.
- OASIS bundles data that appears to derive from real posts (`data/twitter_dataset` and others). The README's license statement refers only to the "source code". This project uses only synthetic data, so we do not take it in.

## Comparison of designs

| Aspect | generative_agents | AI Town | OASIS |
|---|---|---|---|
| Clock | Fixed steps; 1 step is 10 seconds of game time | Tied to real time. Processes 16-millisecond ticks in batches about every second | reddit runs at 60 times real time, twitter uses the step number |
| State of the environment | Map of 140 x 100 tiles. The state of objects is text | Position, conversation, activity. Stored in one document | SQLite tables of posts, follows and so on |
| Who chooses the activity | The LLM writes the day's schedule as text | **Random numbers**. Chosen from 3: reading, daydreaming, gardening. A TODO to "let the LLM choose" remains in the code | The LLM chooses by tool calls |
| Who decides the outcome of an action | The LLM writes the state of objects as text | Rules for movement and conversation are code. Activities have no outcome | Code and the database |
| Doing nothing | No explicit option | No explicit option | Has `do_nothing` |
| Social events | Conversation with people nearby, spread of information through memory | Conversation between 2 people. Has invitation, acceptance and refusal | Posts, replies, follows, groups, reports, mutes |
| Random seed | No mechanism found for specifying it | Calls `Math.random` directly | Depends on `random` and real time |
| Branching | Possible by copying the save folder | No standard feature found | Copying the database. No standard feature found |

There are 2 cautions that concern W2.

- `mute` in OASIS is only recorded in a table and is not consulted in the processing that delivers posts (confirmed by searching 0.2.6 and the latest source). We need to build blocking ourselves, all the way to "not delivered", and test it.
- Invitations in AI Town are accepted with a probability of 80%, not by an LLM. The acceptance rate cannot be read as an expression of personality.

## Measurements

4 cores, 15 GB of memory, no GPU. No LLM is called. The measuring programs and raw results are in [research/w0/bench](../../research/w0/bench/).

### Reproducibility

| Subject | Condition | Result |
|---|---|---|
| AI Town | 25 agents, 60 seconds, run twice as is | Do not match |
| AI Town | Same conditions with only the random numbers replaced by seeded ones | Match |
| OASIS | 30 agents, 3 steps, run twice with the same seed | Do not match when times are included. Match when times are excluded |
| generative_agents | Default input | Did not get as far as a comparison, for the reason below |

AI Town's processing itself is written deterministically, and the difference arose only from how random numbers are called.

### Scale

| Agents in AI Town | Computation per second of game time | State stored |
|---|---|---|
| 5 | 4.5 ms | 2 KB |
| 25 | 34 ms | 12 KB |
| 100 | 204 ms | 41 KB |
| 300 | 562 ms | 106 KB |

These values exclude conversation and the database, so the actual limit is lower. The design document recommends keeping the state to a few tens of KB or less.

| Agents in OASIS | 1 step | Per action |
|---|---|---|
| 10 | 0.30 s | 30 ms |
| 100 | 2.1 s | 21 ms |
| 1,000 | 19.7 s | 20 ms |

Even with actions decided in advance, 1 action takes about 20 ms. The cause was not the database but processing that rebuilds the definitions of 29 tools for every action. The 1 million agents in the [paper](https://arxiv.org/html/2411.11581v4) is a figure of 18 hours per step using 27 A100s.

generative_agents:

- The bundled record (3 people, 1 day) is over 8,640 steps. Each step has a wait of 0.1 seconds, so even if the LLM answered instantly, 1 day takes 14 minutes or more.
- In that 1 day, the descriptions of the 3 people's actions changed 102, 82 and 71 times, and there were 8 separate conversations.
- Storage for 1 day of the record is 92 MB.
- When the LLM's replies were replaced with an invalid string, it made 77 calls and then **stopped with an exception before the first step finished**. The lesson is that a mechanism is needed to protect the state when a reply is broken.
- Pathfinding takes 67 ms per call (median).

### What we could not measure

- Normal operation with an LLM connected. Cost, latency and quality of choices are unknown.
- OASIS recommendation methods that use trained models.
- Latency when AI Town is run together with its database.
- Running Concordia and AgentSociety 2. What follows is based on documents and source only.

## Further candidates

- **Concordia**: a Game Master plays the environment and turns actions that participants state in natural language into outcomes. The Game Master is normally an LLM, which runs opposite to the plan's "do not decide facts by the LLM's narrative alone". We look at it again in W2 as a design example for social situations.
- **AgentSociety 2**: environments are written as components with tools, and it also keeps records for replay. It is actively updated and is a comparison target from W2 on. Its default path has an LLM write code to operate the environment, which is heavy for W1.
- **[PettingZoo](https://github.com/Farama-Foundation/PettingZoo/)** (MIT, 1.28.0): not an environment itself but a common way to call environments where several participants act in turn. A conversion layer can be added later, so we do not depend on it now.

## Prior work on how to measure choices

Both are preprints, and the models used are not the latest today. In W1 we measure again with our own models.

- LLM choices are affected by order, and the direction changes with the quality of the options and the model. Randomizing the order alone does not remove the effect ([Fragile Preferences](https://arxiv.org/html/2506.14092v2)).
- In simulated shopping, the bias toward the product seen first ranged from +88.8 points to -35.4 points depending on the model. Even a short promotional sentence moved many models by 10-60 points ([ABxLab](https://arxiv.org/html/2509.25609v2)).

Before reading something as "a preference due to personality", the effects of position and description must be separated.
