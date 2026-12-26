# ADR 0001: Build a small deterministic environment

- Date: 2026-12-26
- Status: proposed. Implementation comes after Genome's baseline experiment
- Grounds: [W0 comparison](../research/W0_ENVIRONMENT_COMPARISON.md)

## Decision

The W1 environment is newly written as a small state transition, without modifying an existing simulator.

```
step(state, action) -> (state', events[])
```

- It runs in one process and has no screen, database or resident server.
- It does not read real time or random numbers directly. All numbers are integers.
- Code decides the outcomes. LLM text is kept only as the fact that "it wrote this".
- The first candidate language is Python with its standard library; this is settled once the languages of Genome and Runtime are decided.

## Reasons

1. What we want to measure in W1 is differences in choice; maps, movement and delivery of posts are not needed.
2. To compare branched individuals, every condition other than the individual must be exactly the same. In W0, two runs did not match in either AI Town or OASIS as they are.
3. Even if modification could fix this, AI Town would bring in Convex, and OASIS camel-ai and many dependencies.

## Options not chosen

| Option | Why not chosen | When to reconsider |
|---|---|---|
| Modify AI Town | Activities have no outcome and choices are random. Depends on Convex | When we reach the stage of showing it on a screen |
| Use OASIS | Specialized in reproducing social networks. No place for articles or puzzles | When studying a social network with many participants |
| Modify generative_agents | Not updated since 2023, and assumes models that have been retired | None |
| Use Concordia | As a rule, an LLM game master decides the outcomes | Social situations in W2 |
| Use AgentSociety 2 | Too large for W1. Operation not checked | When the scale of W2 is no longer enough |

## Consequences

- The environment we build may be too narrow for results to generalize. Before W3, check in one other environment whether the same tendency appears.
- Comparison with existing environments becomes impossible. Add a conversion layer in PettingZoo form if needed.
