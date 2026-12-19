![BuildDetective — Reproducible build diagnostics](docs/banner.svg)

[![Checks](https://github.com/sale7205/BuildDetective/actions/workflows/test.yml/badge.svg)](https://github.com/sale7205/BuildDetective/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.12--3.14-376998)
[![MCP](https://img.shields.io/badge/MCP-stdio-246b64)](#codex-and-mcp)
[![MIT](https://img.shields.io/badge/license-MIT-56647a)](LICENSE)

Compare archive members, directory trees and file bytes. BuildDetective separates content changes from timestamps, permissions and member ordering without extracting archives.

[Quickstart](#quickstart) · [Benchmark](#benchmark) · [CLI](#cli) · [Codex and MCP](#codex-and-mcp) · [Source](plugin/engine.py)

## Quickstart

Run the self-contained example on macOS or Linux with Git and either uv or Python 3 with pip and venv.

```sh
git clone https://github.com/sale7205/BuildDetective.git
cd BuildDetective
./run benchmark
```

The first run downloads locked dependencies and sets up a local environment. The launcher installs uv locally if needed. The CLI works without a model or API key.

## Benchmark

### Why do two builds have different hashes?

Four generated ZIPs are compared with one baseline. Each test changes a single aspect of the build or repeats it unchanged.

| Variant | Observation | What to investigate |
| --- | --- | --- |
| Timestamp | Same member bytes, different dates | Build epoch |
| Content | Member SHA-256 differs | Generated files and inputs |
| Order | Same entries in another sequence | File enumeration |
| Control | Identical archive bytes | No action |

A separate TAR test changes owner IDs. If member checks agree but file bytes differ, the report can flag an unexplained difference. Rebuild and compare raw bytes to confirm a fix.

[Raw JSON](benchmark.json) · [Reproduce the fixture](plugin/checks.py)

The benchmark uses synthetic inputs to test deterministic behavior. It does not measure model accuracy.

## CLI

```sh
./run first.zip second.zip
```

Supports ZIP, TAR, directories and plain files. Archive members are streamed without extraction. Directory checks cover file content, permissions and symlink targets. Container headers and compression details may remain unexplained. Use trusted artifacts of reasonable size.

## Codex and MCP

From the repository root, install the [Codex skill](plugin/skills/build-detective/SKILL.md) and its local MCP server together.

```sh
codex plugin marketplace add "$PWD"
codex plugin add build-detective@build-detective-tools
```

In a new session, try this prompt.

> Use `$build-detective` to compare these two build artifacts, separate content changes from metadata and suggest a controlled rebuild.

Use `compare_manifests` with left and right maps keyed by member name. Include sha256, time, mode and ownership when available.

Other MCP clients can start the server over stdio with this configuration. Replace the path with the absolute location of your checkout.

```json
{
  "mcpServers": {
    "build-detective": {
      "command": "/absolute/path/to/BuildDetective/run",
      "args": [
        "serve"
      ]
    }
  }
}
```

The MCP tools process structured inputs. Use the CLI for local files and the host model for interpretation.

## Development

```sh
./run test
./run benchmark > result.json
diff -u benchmark.json result.json
```

The [test suite](plugin/test_plugin.py) connects a real MCP client over stdio. [CI](.github/workflows/test.yml) also checks that the generated results match the committed benchmark on Linux.
