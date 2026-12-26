"""Runs OASIS 0.2.6 without an LLM (ManualAction only, reddit recommendation).
The torch family is not installed; only the parts that reddit recommendation does not use are stubbed."""
import asyncio, hashlib, json, os, random, sqlite3, sys, time, types, tempfile
from unittest.mock import MagicMock
for m in ("torch", "torch.nn", "torch.nn.functional", "sentence_transformers", "transformers",
          "sklearn", "sklearn.feature_extraction", "sklearn.feature_extraction.text",
          "sklearn.metrics", "sklearn.metrics.pairwise"):
    try:
        __import__(m)
    except Exception:
        sys.modules[m] = MagicMock()
os.chdir(tempfile.mkdtemp())
import oasis
from oasis import ActionType, AgentGraph, ManualAction, SocialAgent, UserInfo
from camel.models import StubModel
from camel.types import ModelType

def digest(db, with_time):
    c = sqlite3.connect(db); rows = []
    for t in ("user", "post", "comment", "follow", "trace"):
        cols = [r[1] for r in c.execute(f"pragma table_info({t})")]
        keep = [x for x in cols if with_time or x not in ("created_at", "info")]  # info holds a copy of the post time
        rows.append(c.execute(f"select {','.join(keep)} from {t}").fetchall())
    n = c.execute("select count(*) from trace").fetchone()[0]
    span = c.execute("select min(created_at), max(created_at) from trace").fetchone()
    return hashlib.sha256(json.dumps(rows, default=str).encode()).hexdigest()[:12], n, span

async def run(n, steps, seed=0):
    random.seed(seed); rng = random.Random(seed)
    db = os.path.abspath(f"r{n}_{time.time_ns()}.db")
    g = AgentGraph(); model = StubModel(ModelType.STUB)
    t = time.perf_counter()
    for i in range(n):
        g.add_agent(SocialAgent(agent_id=i, agent_graph=g, model=model,
            user_info=UserInfo(user_name=f"u{i}", name=f"n{i}", description="synthetic", profile=None, recsys_type="reddit"),
            available_actions=[ActionType.DO_NOTHING]))
    build = time.perf_counter() - t
    env = oasis.make(agent_graph=g, platform=oasis.DefaultPlatformType.REDDIT, database_path=db)
    t = time.perf_counter(); await env.reset(); reset = time.perf_counter() - t
    times = []; posts = 0
    for s in range(steps):
        acts = {}
        for i in range(n):
            a = g.get_agent(i); r = rng.random()
            if s == 0 and i < 20:
                acts[a] = ManualAction(ActionType.CREATE_POST, {"content": f"synthetic {i}"}); posts += 1
            elif r < .4 and posts:
                acts[a] = ManualAction(ActionType.LIKE_POST, {"post_id": rng.randint(1, posts)})
            elif r < .5:
                acts[a] = ManualAction(ActionType.REFRESH, {})
            else:
                acts[a] = ManualAction(ActionType.DO_NOTHING, {})
        t = time.perf_counter(); await env.step(acts); times.append(time.perf_counter() - t)
    await env.close()
    ht, k, span = digest(db, True); hn, _, _ = digest(db, False)
    return dict(agents=n, steps=steps, build_s=round(build, 2), signup_s=round(reset, 2),
                step_ms=[round(x * 1000, 1) for x in times], ms_per_agent_action=round(sum(times) * 1000 / steps / n, 3),
                trace_rows=k, trace_time_span=span, hash_with_time=ht, hash_without_time=hn)

async def main():
    """Arguments: scale <agents> <steps> | repeat"""
    if sys.argv[1] == "scale":
        n, k = int(sys.argv[2]), int(sys.argv[3])
        print(json.dumps({"test": "scale", **await run(n, k)}), file=OUT)
    else:
        a, b = await run(30, 3), await run(30, 3)
        print(json.dumps({"test": "repeat_same_seed", "agents": 30, "steps": 3,
                          "with_time_equal": a["hash_with_time"] == b["hash_with_time"],
                          "without_time_equal": a["hash_without_time"] == b["hash_without_time"]}), file=OUT)
OUT = sys.stdout; sys.stdout = sys.stderr
asyncio.run(main())
