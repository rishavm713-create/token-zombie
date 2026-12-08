# TOKEN ZOMBIE benchmark: offline hook feature matrix

**This is a deterministic, offline hook-behaviour benchmark. It does not measure provider tokens, model quality, or real-world token savings.**

## Result

The five-trial matrix run dated November 25, 2026, using Python 3.15.2, reports:

| Configuration | Gross characters removed | Injected characters | Net characters | False positives | False negatives |
|---|---:|---:|---:|---:|---:|
| All features | 54,852 | 1,880 | **52,972** | 0 | 0 |
| Current baseline (`tz20`) | 47,724 | 549 | 47,175 | 1 | 1 |
| v0.4.0 reference | 35,455 | 549 | 34,906 | 1 | 5 |

These are measured character counts within the scripted scenarios, not Claude/API token counts. The benchmark harness invokes hook code in isolated subprocesses with a fake HOME. The scenarios include large output, repeated reads, idle/cache advice, safety labels, repeated MCP calls and stuck-command advice.

## What this establishes

In this particular offline scenario set, the all-features configuration produced 52,972 net characters removed after injected text was subtracted, and the report records zero false positives and zero false negatives. The result is reproducible as a software-behaviour comparison under the published harness.

## What it does not establish

- It is **not** a no-TOKEN-ZOMBIE control: the `off` arm still performs some trimming and duplicate-read behaviour.
- The repeated-read and MCP scenarios include scripted-agent assumptions about what an agent would re-read or reuse.
- Some reported savings depend on those assumptions; the large-output case accounts for 47,724 of the 54,852 gross characters removed.
- Provider token counts, task completion quality, real model behaviour, end-to-end Claude sessions and typical savings were not measured.
- Five trials on these synthetic scenarios do not demonstrate general performance across projects or workloads.

## Reproduce

From the repository root:

```bash
python3 bin/tz bench matrix --trials 5 --v040 --out /tmp/tz-matrix.md
```

Compare the generated report with the committed [raw matrix report](bench/matrix-2026-11-25.md) and [JSON results](bench/matrix-2026-11-25.md.json). The original command and methodology are documented in [Benchmark method](BENCHMARK-METHOD.md).

## Related evidence

- [Benchmark method and limitations](BENCHMARK-METHOD.md)
- [Raw five-trial matrix report](bench/matrix-2026-11-25.md)
- [Machine-readable matrix output](bench/matrix-2026-11-25.md.json)

**Publication note:** This is a software-level offline benchmark only. TOKEN ZOMBIE makes no claim here about percentage token savings, money saved, or model-quality improvements.
