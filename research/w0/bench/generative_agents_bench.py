"""Runs generative_agents unmodified, with the external LLM replaced by a fake that only counts calls.
The reply is always an invalid string, so the call count is the structural value "including retries on failure", not that of normal operation.
Usage: python generative_agents_bench.py <path to reverie/backend_server> <base name> <number of steps>"""
import collections, contextlib, io, json, os, random, sys, time, types
root, base, steps = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3])
calls = collections.Counter(); chars = collections.Counter()
class Comp:
    @staticmethod
    def create(**k):
        calls[k.get("model") or k.get("engine")] += 1
        chars["prompt"] += len(k.get("prompt") or k["messages"][0]["content"])
        r = {"choices": [{"message": {"content": "invalid"}, "text": "invalid"}]}
        return types.SimpleNamespace(choices=[types.SimpleNamespace(text="invalid")], __getitem__=None) if "prompt" in k else r
class Emb:
    @staticmethod
    def create(input, model):
        calls["embedding"] += 1
        r = random.Random(input[0]); return {"data": [{"embedding": [r.random() for _ in range(64)]}]}
sys.modules["openai"] = types.SimpleNamespace(ChatCompletion=Comp, Completion=Comp, Embedding=Emb, api_key="")
sys.modules["selenium"] = types.SimpleNamespace(webdriver=None)
A = root + "/../../environment/frontend_server/static_dirs/assets"
sys.modules["utils"] = u = types.ModuleType("utils")
u.__dict__.update(openai_api_key="", key_owner="", maze_assets_loc=A, env_matrix=f"{A}/the_ville/matrix",
    env_visuals=f"{A}/the_ville/visuals", fs_storage=root + "/../../environment/frontend_server/storage",
    fs_temp_storage="/tmp", collision_block_id="32125", debug=False)
os.chdir(root); sys.path.insert(0, root); time.sleep = lambda *_: None
import datetime
from maze import Maze
from persona.persona import Persona
t = time.perf_counter(); maze = Maze("the_ville"); load = time.perf_counter() - t
from path_finder import path_finder
walk = [(x, y) for y, r in enumerate(maze.collision_maze) for x, v in enumerate(r) if v == "0"]
rng = random.Random(0); pt = []
for _ in range(20):
    a, b = rng.sample(walk, 2); t = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()): path_finder(maze.collision_maze, a, b, "32125")
    pt.append(time.perf_counter() - t)
S = f"{u.fs_storage}/{base}"; meta = json.load(open(S + "/reverie/meta.json")); env = json.load(open(S + "/environment/0.json"))
ps = {n: Persona(n, f"{S}/personas/{n}") for n in meta["persona_names"]}
tile = {n: (env[n]["x"], env[n]["y"]) for n in ps}
now = datetime.datetime.strptime(meta["curr_time"], "%B %d, %Y, %H:%M:%S")
t0 = time.perf_counter(); err = None; done = 0; marks = []
for s in range(steps):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for n, p in ps.items():
                tile[n] = tuple(p.move(maze, ps, tile[n], now)[0])
    except Exception as e:
        err = f"{type(e).__name__}: {str(e)[:150]}"; break
    now += datetime.timedelta(seconds=10); done += 1
    if done % 360 == 0: marks.append((done, round(time.perf_counter() - t0, 1), sum(calls.values())))
    if time.perf_counter() - t0 > 60: err = "cut off at 60 seconds"; break
print(json.dumps(dict(base=base, personas=len(ps), maze_load_s=round(load, 2), tiles=[maze.maze_width, maze.maze_height], path_find_ms_median=round(sorted(pt)[10] * 1000, 1), path_find_ms_max=round(max(pt) * 1000, 1), steps=done, sim_end=str(now),
    wall_s=round(time.perf_counter() - t0, 2), calls=calls, prompt_chars=chars["prompt"], hourly_marks=marks, stopped=err), ensure_ascii=False))
