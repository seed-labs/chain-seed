# ChainSeed and SeedEmu compatibility

| ChainSeed | SeedEmu dependency | SeedEmu verified on PyPI | Python |
| --- | --- | --- | --- |
| 1.0.0 | `>=2.0.1,<3` | `2.0.1` | 3.10 |

SeedEmu 2.0.1 is the first PyPI release with the service image and container
bundle APIs used by ChainSeed. The dependency range governs installation.
The verified column lists exact versions checked with installed ChainSeed
distributions.

For each new ChainSeed release, add a row and keep the previous rows. Update
the package metadata in [pyproject.toml](../pyproject.toml) and the extension
descriptor in [extension.py](../chainseed/extension.py) together. The
[package validation workflow](../.github/workflows/package-validation.yaml)
installs the declared minimum SeedEmu version from PyPI and validates the
wheel and source distribution.
The [PyPI publishing workflow](../.github/workflows/publish-pypi.yaml) runs
after a PR is merged into `main` and uploads new versions after validation.
