# Getting good work out of Qwen 4

Goal: Qwen 4 on a Mac building small frontends and dapps on demand.
ethevals is the test bed. This file lists what broke, why, and the fix.
Add to it every time something new shows up.

Setup: Qwen4-35B-A3B BF16, llama.cpp on an M3 Max (128 GB), OpenCode as the agent.

## What we know

### 1. Tools matter more than anything
Bare model: 63 of 88 graded on the old ethevals, building 6/25.
Same model inside OpenCode: 77/100, building 15/25.
It can't build without a shell and files. Always run it in an agent.

### 2. The agent must know the context size
OpenCode didn't know Qwen's limit, so it never compacted. Every long task
filled the 131k context and died (`"reason":"length"`). Three of three hard
tasks failed this way.
First try: `limit: {context: 131072, output: 16384}`. Not enough. OpenCode
then compacts at 115k (context minus output), and it only checks between
steps. One step went from 107k to 131k (24k of rambling output) and died
before any check.
Second try: `limit: {context: 131072, input: 100000, output: 32768}`.
With `input` set, OpenCode 1.18 compacts at input minus 20k = 80k, which
leaves 50k of room for one bad step. Confirmed 12-08: it compacted at 83k
and kept working.
Rule: leave room for the biggest single step, not the average one.

### 3. One job at a time
The server gives about 45 tokens a second in total. Four parallel slots
means four jobs at a quarter speed, and they time out.
Fix: concurrency 1.

### 4. Kill the whole agent on timeout
A timed-out OpenCode session kept generating in OpenCode's background
service and starved the next jobs.
Fix: `opencode run --standalone`, and kill the process group on timeout.

### 5. It thinks a long time
A low output cap gives an empty reply. 16k was too low for the bare model;
40k worked.

### 6. It rambles when stuck
On an unfamiliar contract it wrote pages of "Hmm, wait, hold on" guessing
what the contract was, instead of reading the code or searching. One hard
task used 1.9M input tokens over 34 steps and still failed.
No fix yet. See ideas below.

### 7. It did not search the web
In the three hard tasks it made zero web searches with search allowed.
Frontier models pass these same tasks. Not yet known if a nudge in the
prompt fixes it.

### 8. Web search needs a provider
OpenCode cancels searches unless a provider is picked.
Fix: `"websearch": {"provider": "exa"}` plus `permission.websearch: allow`.

### 9. `yarn install` can crash OpenCode
The file watcher fell over on node_modules ("Events were dropped by the kernel").
Fix: ignore `node_modules`, `.yarn`, `.next`, `cache`, `artifacts` in the
watcher config.

### 10. It is slow on hard tasks
Hard on-chain tasks: 30 to 45 minutes each. Frontier models: 2.5 to 17
minutes median. Easy concept questions: 4 to 6 minutes.

### 11. Where it is weak
Old ethevals with tools: concepts 24/25, transactions 21/25, security 17/25,
building 15/25. Building full dapps is the weakest area, and one build ran
out the 60 minute limit. That is the area we care about most.

### 12. More time does not fix a wrong approach
Same hard task (move an ENS name to a Safe), three runs: 36 min, 30 min, and
200 min with compaction. All failed the same way: the Safe never got the
name. In the long run it compacted 5+ times and kept circling (looking up
function selectors, retrying). Frontier models pass this in under 17 minutes.
Compaction keeps it alive but also lets it loop forever on tasks with no
time limit. Fix: a hard cap per task (`trial-cap.sh`, 60 minutes).
Lesson for dapps: cap the time, and if it hasn't landed by then, restart
with a narrower task instead of waiting.

## Local frontend tests

Goal: Qwen alone, fully local, builds a frontend on demand. A smart model
may prepare the kit ahead of time, never during a build.

### Test 1 (12-08): one page in a ready project. Passed in 2 min 39 s.
Setup: fresh `create-eth` (foundry), dependencies installed, local chain
running, YourContract deployed. Scaffold-ETH ships `AGENTS.md` and 8 skills.
Prompt: read AGENTS.md and follow it closely; add /greeting that shows the
greeting and counter, sets a new greeting, shows the connected address;
run the typecheck; don't install or start anything.
Result: one file, right hooks (`useScaffoldReadContract`,
`useScaffoldWriteContract`), typecheck clean, page loads, and the button
changed the greeting on chain (checked in a browser and with `cast`).
27 tool calls. Not yet known which part helped most (ready project,
AGENTS.md, or the small task); test each on and off.

### Test 2 (12-08): the Instant Wallet apps, graded. Bench: `clawdbotatg/ephemeral-frontends`
Qwen writes one file on a fixed kit; the app is opened in a test wallet on a
fork and graded step by step. Full write-up: that repo's `FINDINGS.md`.

What Qwen needs, in order of how much it mattered:

1. **Facts it can search.** With facts in the prompt: 8 of 8 apps pass. With
   only read/abi tools: 2 of 8. With a searchable notes library (`lookup`):
   6 of 8, and nobody has to know the app ahead of time.
2. **A way to try a transaction** (`simulate`): shows what the wallet ends up
   with. Fixed Stake (it got stETH, wanted wstETH).
3. **A clean chat for writing** (split): research with tools into notes, then
   write the app in a new chat with only the notes. Borrow: 5/7, timeout,
   1/7 in one chat; 7/7 split. A Uniswap swap with no notes at all: 6/6 in
   4.9 min.
4. **A look at its own page**: the page's text beside what the wallet holds.
   Catches wrong decimals (`formatUnits(v, 4)` showed 5 ETH as 5e14).
5. **A tool budget**: given 40 calls it uses 40, then writes a tool call as
   text. 30 before the first answer, 10 after each report, a warning at 5.
6. **Tools that answer plainly**: "not an address, 43 characters, do not
   retype"; "you asked this twice already"; "not a view function, use
   simulate". Vague errors make it loop.
7. **No false alarms.** One wrong hint from our checker (zero address = "no
   contract") cost two 20-minute runs.

Habits seen: mangles 40-digit addresses when retyping; imports `useQuery`
from wagmi; writes endless zeros when asked for long hex (server answers 500).

Scaffold-ETH 2 vs a small Vite kit (same facts, one run each): about even on
Send, Wrap, Stake. SE2 builds take a minute instead of seconds, and it
invented one hook. Not yet compared on apps that need a batch.

## Ideas to try (not tested)

- Pre-installed project templates, so no time or context goes to `yarn install`.
- Small scoped tasks: one page or one contract per run, not a whole dapp.
- Hand it the ABIs and addresses up front so it doesn't guess.
- A skills file (ethskills) with the standard patterns. It helped Haiku.
- A prompt line: "if you don't recognize something, read the source or search".
- Cap thinking per step to stop the rambling.
- Prune old tool output earlier than full compaction.
- Compare a bigger context (262k) against compaction at 131k.

## Files

- `serve.sh` starts the server. `run-harbor.sh` runs the ethevals.com board.
- Run logs: `harbor.log`, `harbor-run.log`.
- Board results: `projects/ethevals-buidlguidl/results/qwen4/`.

## Test 3 (12-09): pass rates, and what was eating the time

Nine apps, no cheat sheet. Before: 4 apps passed 3/3, ENS and earn 0/3. After the fixes below: 8 apps 2/2,
ENS 1/2 (6/7 and 7/7). Full table: `ephemeral-frontends/FINDINGS.md`.

- **Cap its thinking.** One reply thought 14 minutes and answered nothing. Send `thinking_budget_tokens: 4000`
  with each request (llama-server). `reasoning_budget` in the request does nothing.
- **Let it fix with small edits.** Rewriting a 16 KB file costs 2–4 minutes per fix. SEARCH/REPLACE blocks: under
  a minute. Its blocks matched every time. Put the whole new file back in the chat after applying them.
- **Do not fight type errors.** After two rounds, build without the type check and let the running app be judged.
- **Never keep a broken tool call in the chat.** llama-server refuses every later request (500). Replace the
  arguments with `{}`.
- **Give the writer the source notes, not only its own summary.** Its research notes drop steps.
- **Never leave a value to be worked out.** It turned `BigInt("0x" + "1".repeat(64))` into `2n ** 64n - 1n`,
  twice. Name the constant, say what it is and what it is not.
- **Let it try flows with a wait.** A clock option in the simulator; it used it unprompted.
