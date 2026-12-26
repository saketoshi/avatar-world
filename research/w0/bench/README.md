# W0の測定

LLMを呼ばずに、既存環境の時間処理と再現性だけを測る。結果は`results/`にある。対象の版は[比較表](../../../docs/research/W0_ENVIRONMENT_COMPARISON.md)を参照。

```bash
# AI Town: 複製した場所で npm ci --ignore-scripts のあと
node_modules/.bin/esbuild <ここ>/ai_town_bench.ts --bundle --platform=node --format=esm \
  --alias:@town=$PWD --outfile=/tmp/town.mjs && node /tmp/town.mjs

# OASIS: Python 3.11
printf "torch; sys_platform == 'never'\nsentence-transformers; sys_platform == 'never'\nunstructured; sys_platform == 'never'\n" > ov.txt
uv pip install --override ov.txt camel-oasis==0.2.6 tqdm requests
python oasis_bench.py scale 100 5    # 記録は標準出力にも混ざる。{で始まる行が結果
python oasis_bench.py repeat

# generative_agents: Python 3.11とnumpy
python generative_agents_bench.py <複製先>/reverie/backend_server base_the_ville_isabella_maria_klaus 3600
```

- AI Townの測定では、データベースとLLMの代わりに、行き先と活動を選んだ結果を模擬の入力で返す。会話は起きない。
- OASISはreddit形式だけを使い、使わない機械学習の部品を空の部品で置き換えた。1,000体の測定は1ステップだけ。
- `generative_agents_bench.py`は、無効な返答での挙動を見るもので、通常の運転の測定ではない。
- 同梱の記録の集計（行動の変化、会話、保存量）は、`July1_the_ville_isabella_maria_klaus-step-3-20`を1回だけ読んで数えた。そのプログラムは残していない。
- どの値も1回の測定で、ばらつきは調べていない。
