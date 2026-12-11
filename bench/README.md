# TZ public benchmark (local, free, reproducible)

Same inputs with and without TOKEN ZOMBIE. No network, no model calls, no account. About 4 minutes on an Apple M3. Results and method: [docs/BENCHMARK.md](../docs/BENCHMARK.md).

```bash
python3 bench/run.py --out bench/results/mine          # run everything
python3 bench/run.py --compare bench/results/run1 bench/results/mine   # does it reproduce? (also compares without the machine-dependent real_* logs)
python3 bench/misses.py                                 # which error lines each path hides
python3 bench/logc_gate.py                              # tzlogc keyword-gate perf check (see below)
```

- Corpus: `bench/make_corpus.py`, deterministic: 400 seeded build/test logs, 2 long dense logs, 2 long sparse logs,
  1 unicode edge case, 4 outputs of fixed commands, 4 source files from pinned commit 96a509f (Read path).
  407 of the 409 logs are byte-identical to the 410-log set used for the `tzlogc` speed work (branch exp/rust-b2);
  `sparse_1201` and `sparse_10000` are new here. The 4 `real_*` logs depend on the local git and Python, so on another
  machine `--compare` may differ for them even when TZ behaves the same.
  `--corpus DIR` runs your own `*.txt` logs instead.
- Without TZ: the tool output as is. With TZ: the output after the real hook command from `hooks/hooks.json`
  (`sh bin/tzpy bin/tz-guard.py`), or after `tz logc`. Each call is a new process, as in Claude Code.
- Hooks run with `HOME` set to a fresh temp folder: your own `~/.claude` is never read or changed.
- Tokens are an ESTIMATE: ceil(chars / 4), not the Claude tokenizer.
- Error lines: an independent regex oracle (`ERR` in `run.py`), not tzlogc's own `is_error`. Lines containing the compiler
  flag `-Wno-error=` are excluded (a false positive). `err_occ` / `err_occ_kept` count every occurrence: a line that
  appears k times in the input and j times in the output counts min(k, j) kept. This is the headline number.
  `err_lines` / `err_kept` count distinct lines per input; they overstate retention when a repeated line is hidden in
  the middle but a copy survives in the head or tail.
- Percentiles: nearest rank, `sorted(xs)[round(p * (n - 1))]` with Python's round-half-to-even. With n = 100, P50 is the
  51st smallest value (index 50) and P95 the 95th (index 94). Latency depends on machine load: `machine.json` records the load average at start and end.
- Output: `per_input.csv` (one row per input and path), `latency_samples.csv` (every hook call, 100 rounds by default, `--rounds N`), `summary.json`,
  `deterministic.json` (everything except timings; must be identical between runs), `machine.json`, `commands.txt`.
- Not measured here (needs real model calls): savings on a real agent session, and task success.
  Marked UNVERIFIED — PAID TEST REQUIRED.

### Keyword-gate perf check (`bench/logc_gate.py`)

The `tzlogc.is_error()` keyword gate (a line with no `_ERR_KEYS` word that does not start with `e`/`E`
skips the slow `_PASS`/`_ERR` regexes) must be faster AND must never change a classification. This check
proves both with a deterministic seeded corpus (mostly short no-key lines like real logs, plus long noisy
lines, trigger lines and real failure lines):

- classifications from the gated and reference paths are compared first; any mismatch fails the run
  before timing is measured (the reference is the ungated implementation, same as `tests/v21/test_logc_gate.py`);
- warm-up passes, then `--trials` timed passes per path; median, min, max and P90 are printed per path
  plus the median speedup;
- local only: no network, no model calls, no external services;
- scope: this measures `is_error()` line classification on this corpus, not the whole product.
  `bench/run.py` is the product-level benchmark.
