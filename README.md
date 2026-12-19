# BuildDetective

**Explain differences between archives, directories and build outputs.**

[Quickstart](#quickstart) · [Measured results](benchmark.json) · [Skill](plugin/skills/build-detective/SKILL.md) · [Source](plugin/engine.py) · [MIT](LICENSE)

## Quickstart

From this folder on macOS or Linux, run the bundled example.

```sh
./run benchmark
```

Four ZIP comparisons distinguished timestamp changes, modified bytes, member reordering and a byte-identical control. A separate test covers TAR ownership. The [fixture](plugin/checks.py) uses synthetic inputs. These checks exercise deterministic logic. They do not measure live model quality.

## Use your own data

```sh
./run first.zip second.zip
```

Supports ZIP, TAR, directories and plain files. Archive members are streamed without extraction. Directory checks cover file content, permissions and symlink targets. Container headers and compression details may remain unexplained. Use trusted artifacts of reasonable size.

## Codex skill and MCP server

```sh
codex plugin marketplace add "$PWD"
codex plugin add build-detective@build-detective-tools
```

Start a new session and ask the agent to use `$build-detective`. For another MCP client use the absolute path to `run` as the command and `["serve"]` as arguments. The MCP interface accepts structured data. File handling and local execution belong to the CLI. Your host model supplies the reasoning.

Use compare_manifests with left and right maps keyed by member name. Include sha256, time, mode and ownership when available.

Compare artifacts built from the same revision. Separate file content, member order and metadata. Trace each change to a build step. For timestamp differences suggest a fixed build epoch when supported. Rebuild twice and compare raw bytes before claiming reproducibility.

## Development

Use Python 3 with venv and pip or an existing uv installation. On first launch the script installs uv locally if needed. uv resolves a compatible Python runtime and installs the locked packages. Initial setup needs network access. No model key is required for the CLI.

```sh
./run test
./run benchmark
```

The tests exercise the benchmark, edge cases and a real client connected to the server over stdio. CI runs the suite on Linux and compares benchmark output with the committed report.
