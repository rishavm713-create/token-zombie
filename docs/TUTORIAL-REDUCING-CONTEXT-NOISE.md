# How TOKEN ZOMBIE reduces noisy context in Claude Code

Claude Code tools can return long test logs, build output and file contents. When that material remains in the conversation, later steps may need to carry more context than the task requires.

TOKEN ZOMBIE is a local-first Claude Code plugin. In supported paths it shortens noisy output, keeps the original available for recall, provides context and cache warnings, and records handoffs for continuing work.

## 1. Install

In Claude Code, run:

```text
/plugin marketplace add rishavm713-create/token-zombie
/plugin install token-zombie@token-zombie
```

Requirements and alternate installation instructions are in the [README](../README.md#install).

## 2. Verify the installation

Run:

```text
/token-zombie:tz status
```

Check the [command reference](COMMANDS.md) for the available diagnostics and commands.

## 3. Observe output trimming and recall

Use a workflow you already run, such as a test command that emits a long log. In supported paths, TOKEN ZOMBIE keeps a shorter representation in the conversation and stores the full output locally. When the original detail is needed, use the documented recall workflow:

```text
tz recall
```

Review the command reference for the exact recall arguments and behaviour in your installed version. Do not assume every tool output or integration is eligible for trimming.

## 4. Keep the evidence honest

The committed [offline feature matrix](bench/matrix-2026-11-25.md) measures scripted hook behaviour in characters. It is not an end-to-end model benchmark and does not establish provider-token or cost savings. Your result depends on your workload, host, and which output paths are supported.

## 5. Share a reproducible report

When reporting a problem, include your Claude Code version, operating system, install method, exact workflow, expected result and actual result. Remove API keys, tokens, private transcripts and personal file paths.

Open an issue at the [repository issue tracker](https://github.com/rishavm713-create/token-zombie/issues), or join the [compatibility discussion](https://github.com/rishavm713-create/token-zombie/discussions).

## Further reading

- [Install and features](../README.md)
- [Compatibility status](COMPAT.md)
- [Benchmark methodology](BENCHMARK-METHOD.md)
- [Offline benchmark report](bench/matrix-2026-11-25.md)
