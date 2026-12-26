# W0 measurements

Measures only the time handling and reproducibility of existing environments, without calling an LLM. The results are in `results/`. For the versions covered, see the [comparison table](../../../docs/research/W0_ENVIRONMENT_COMPARISON.md).

```bash
# AI Town: in the cloned folder, after npm ci --ignore-scripts
node_modules/.bin/esbuild <here>/ai_town_bench.ts --bundle --platform=node --format=esm \
  --alias:@town=$PWD --outfile=/tmp/town.mjs && node /tmp/town.mjs

# OASIS: Python 3.11
printf "torch; sys_platform == 'never'\nsentence-transformers; sys_platform == 'never'\nunstructured; sys_platform == 'never'\n" > ov.txt
uv pip install --override ov.txt camel-oasis==0.2.6 tqdm requests
python oasis_bench.py scale 100 5    # Logs are mixed into standard output. Lines starting with { are results
python oasis_bench.py repeat

# generative_agents: Python 3.11 and numpy
python generative_agents_bench.py <clone>/reverie/backend_server base_the_ville_isabella_maria_klaus 3600
```

- In the AI Town measurement, instead of the database and the LLM, simulated input returns the result of choosing a destination and an activity. No conversations take place.
- OASIS uses only the reddit form, and unused machine-learning components were replaced with empty ones. The measurement with 1,000 agents is 1 step only.
- `generative_agents_bench.py` looks at behavior with invalid replies; it is not a measurement of normal operation.
- The counts from the bundled record (changes of action, conversations, storage) were made by reading `July1_the_ville_isabella_maria_klaus-step-3-20` once. The program for that was not kept.
- Every value is a single measurement; variation was not examined.
