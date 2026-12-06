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

## Publishing to PyPI

Before the first release, add a [pending trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
in your PyPI account's **Publishing** settings.

| PyPI field | Value |
| --- | --- |
| PyPI project name | `chainseed` |
| GitHub owner | `seed-labs` |
| Repository name | `chain-seed` |
| Workflow name | `publish-pypi.yaml` |
| Environment name | `pypi` |

GitHub creates the `pypi` environment when the publish job first runs if the
environment has not been configured in the repository.

Open a release PR into `main` and wait for **Validate ChainSeed packages**
to pass. Merge the PR when the release is ready.
The [PyPI publishing workflow](../.github/workflows/publish-pypi.yaml) runs
on the merged revision. It validates the distributions and uploads them when
the version is new to PyPI.
