# Test Ownership

Checks and pytest fixtures in this directory run in
[ChainSeed CI](../.github/workflows/on-pull-request.yaml).

ChainSeed uses the same manifest-driven lifecycle as SeedEmu. Canonical tests
live beside their examples as `example.yaml` and `test_runtime.py`; the
runner handles compilation, build, startup, readiness, probes, functional tests,
and cleanup.

Run these commands from the repository root in the test environment.

```bash
export PYTHONPATH="$PWD"
python -m chainseed.testing.cli compile examples/ethereum/E01_ethereum_pos/example.yaml
python -m chainseed.testing.cli all examples/ethereum/E01_ethereum_pos/example.yaml
```

When using an HTTP proxy, include `localhost,127.0.0.1,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16`
in `NO_PROXY` and `no_proxy` so host-side API checks reach the emulated nodes
directly. Use CIDR ranges for Python requests rather than wildcards such as `10.*`.

`conftest.py` isolates SeedEmu's currently class-level container-bundle list
between pytest tests. Production multi-compiler isolation needs an upstream fix.

`test_public_imports.py` is a lightweight package/API check. Runtime coverage
belongs in example manifests and runtime programs, shared by local runs and
GitHub Actions.

ChainSeed CI installs SeedEmu and the other dependencies declared in
`pyproject.toml` from PyPI, then runs ChainSeed from the checkout. The
[package validation workflow](../.github/workflows/package-validation.yaml) verifies the installed
wheel and source distribution against the minimum supported SeedEmu release.

`test_package_integration.py` compiles Ethereum PoA/PoW/PoS, Explorer, Monero,
Solana and Chainlink configurations, including a custom Geth binary. Explorer
is registered as a ContainerBundle; its native-Docker compilation, endpoint
selection and API prerequisites are checked by `test_ethereum_runtime_config.py`.
SeedEmu CI does not install or import ChainSeed.

`test_ethereum_runtime_config.py` checks independent Server tuning through generated
scripts, compiled Docker files and process arguments, plus genesis/VC key ranges.

`test_ethereum_static_peers.py` checks logical Geth peers, client identity files,
cross-AS enodes, dump reuse, legacy/PoS commands and invalid peer declarations.

`test_case_studies.py` checks attack evidence, failed queries, sampled head
observations and case-study deployment capacity without starting Docker.

`test_example_network.py` checks mini/hybrid networks and `.bin` reuse.
`test_lookingglass_server.py` checks the global inventory, defaults, native Docker
port publication, runtime files, optional observations and E10 mount compatibility.
`test_e03_lookingglass.py` checks E03 defaults and verifies that its runtime test
rejects stale, missing and configured-only observations. Run the Docker checks
manually with `chainseed-test all examples/ethereum/E03_lookingglass/example.yaml`.
`check_repository_boundaries.py` checks the installed SeedEmu package and the
ChainSeed checkout for dependency boundaries and Python syntax. Use
`--seedemu ../seed-emulator` to inspect a local SeedEmu checkout. CI compiles
the examples by default. Use `run-full-lifecycle` to run Docker checks.

Build output is streamed to `logs/build.log` when `--artifact-dir` is provided.
Use `tail -f` to inspect progress from another terminal. Command timeouts return
exit code 124 and retain partial output; `all` still attempts cleanup.
`test_runner_commands.py` covers timeout diagnostics and lifecycle cleanup.

Before Compose cleanup, the ChainSEED runner saves `logs/runtime-ps.log` and
`logs/runtime-logs.log` (the last 200 lines per service). For interactive
diagnosis, run `up` and `probe` separately; a probe failure then leaves the
containers running until an explicit `down`.
