// Runs AI Town's Game without Convex and measures only the time handling.
// No LLM is called; simulated input returns the "choose destination" and "choose activity" results of agentDoSomething.
import { Game } from '@town/convex/aiTown/game';
import * as map from '@town/data/gentle';
import { createHash } from 'node:crypto';

console.log = () => {};
console.debug = () => {};
const out = (o: unknown) => process.stdout.write(JSON.stringify(o) + '\n');

function mulberry32(a: number) {
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function run(agents: number, simSeconds: number, seed: number | null) {
  const native = Math.random;
  if (seed !== null) Math.random = mulberry32(seed);
  const pick = Math.random;
  const engine: any = { _id: 'e', running: true, generationNumber: 0 };
  const game = new Game(engine, 'w' as any, {
    world: { nextId: 0, agents: [], conversations: [], players: [] },
    playerDescriptions: [], agentDescriptions: [],
    worldMap: {
      width: map.mapwidth, height: map.mapheight, tileSetUrl: '', tileSetDimX: 0, tileSetDimY: 0,
      tileDim: map.tiledim, bgTiles: map.bgtiles, objectTiles: map.objmap, animatedSprites: [],
    },
  } as any);
  let now = 1_000_000;
  let failedJoin = 0;
  for (let i = 0; i < agents; i++) {
    try { game.handleInput(now, 'createAgent', { descriptionIndex: i % 5 } as any); } catch { failedJoin++; }
  }
  const joined = game.world.agents.size;
  const t0 = performance.now();
  let ops = 0, stateBytes = 0;
  for (let s = 0; s < simSeconds; s++) {
    game.beginStep(now);
    for (let k = 0; k < 62; k++) { now += 16; game.tick(now); }
    const diff: any = game.takeDiff();
    stateBytes = JSON.stringify(diff.world, (_k, v) => (v instanceof ArrayBuffer ? v.byteLength : v)).length;
    for (const op of diff.agentOperations) {
      ops++;
      if (op.name !== 'agentDoSomething') continue;
      const wander = pick() < 0.5;
      try {
        game.handleInput(now, 'finishDoSomething', {
          operationId: op.args.operationId, agentId: op.args.agent.id,
          ...(wander
            ? { destination: { x: 1 + Math.floor(pick() * (map.mapwidth - 2)), y: 1 + Math.floor(pick() * (map.mapheight - 2)) } }
            : { activity: { description: 'reading', emoji: '', until: now + 60000 } }),
        } as any);
      } catch { /* for example, when the destination is blocked */ }
    }
  }
  const ms = performance.now() - t0;
  const hash = createHash('sha256').update(JSON.stringify(game.world.serialize())).digest('hex').slice(0, 12);
  Math.random = native;
  return { requested: agents, joined, failedJoin, simSeconds, wallMs: +ms.toFixed(1),
    msPerSimSecond: +(ms / simSeconds).toFixed(2), realtimeFactor: +((simSeconds * 1000) / ms).toFixed(1),
    agentOps: ops, worldDocBytes: stateBytes, hash };
}

for (const n of [5, 25, 100, 300]) out({ test: 'scale', ...run(n, 60, 1) });
out({ test: 'repeat_native_random', a: run(25, 60, null).hash, b: run(25, 60, null).hash });
out({ test: 'repeat_patched_seed', a: run(25, 60, 7).hash, b: run(25, 60, 7).hash });
