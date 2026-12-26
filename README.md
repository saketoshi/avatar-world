# Avatar World

Controlled environments, games, experiences and social simulations for AI agents.

**Status: planning / research charter only.** No implementation or validation is claimed.

## Development approach

P2: research in simulated environments, after Genome's baseline experiment.

- [Research and development plan](IMPLEMENTATION_PLAN.md)
- [W0: comparison and measurement of existing environments](docs/research/W0_ENVIRONMENT_COMPARISON.md)
- [ADR 0001: build a small deterministic environment](docs/adr/0001-small-deterministic-world.md) (proposed)
- [W1: design draft for the environment and events](docs/design/W1_ENVIRONMENT.md), [design draft for the choice experiment](docs/design/W1_EXPERIMENT.md) (draft-0, not implemented)
- [Long-term vision for 2040](https://github.com/saketoshi/avatar-forge/blob/main/VISION_2040.md)
- [Overall roadmap and repository responsibilities](https://github.com/saketoshi/avatar-forge/blob/main/PORTFOLIO_ROADMAP.md)

Implementers follow the plan: survey existing research and open-source software, and record the grounds for adopting or rejecting each option as an ADR. Technology choices, schedule and budget are not fixed. Only synthetic data is used in this public repository; personal conversations and secrets are never stored here.

The example items in `fixtures/` keep their Japanese titles and descriptions, because they are part of the data that the example hashes cover.

This project is part of the Agent-native Business research portfolio. Human-inspired behavior does not establish consciousness, legal personhood, or independent authorization.

## License

Original code, documentation and synthetic fixtures: [MIT](LICENSE). The environments compared here are not included and remain under their own licenses, listed in the [comparison](docs/research/W0_ENVIRONMENT_COMPARISON.md).
