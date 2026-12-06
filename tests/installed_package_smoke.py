"""Check installed distributions independently of the source checkout."""

import argparse
from importlib import metadata
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", type=Path)
    parser.add_argument("--expected-version")
    parser.add_argument("--expected-seedemu-version")
    args = parser.parse_args()

    import seedemu
    import chainseed
    from chainseed.extension import descriptor
    from chainseed.services.chainlink import ChainlinkService
    from chainseed.services.ethereum import EthereumService
    from chainseed.services.monero import MoneroService
    from chainseed.services.solana import SolanaService
    from chainseed.visualization import EthExplorer
    from seedemu.containerBundle import ContainerBundle

    assert issubclass(EthExplorer, ContainerBundle)

    assert "site-packages" in Path(seedemu.__file__).resolve().parts
    assert "site-packages" in Path(chainseed.__file__).resolve().parts
    assert metadata.metadata("chainseed")["Name"] == "chainseed"
    assert metadata.version("chainseed") == descriptor.version
    if args.expected_version:
        assert metadata.version("chainseed") == args.expected_version
    if args.expected_seedemu_version:
        assert metadata.version("seedemu") == args.expected_seedemu_version
        assert descriptor.seedemu_min_version == args.expected_seedemu_version
    assert all((ChainlinkService, EthereumService, MoneroService, SolanaService))
    entries = metadata.distribution("chainseed").entry_points
    assert any(entry.name == "chainseed-test" for entry in entries)
    print("Installed ChainSeed and all protocol imports work")

    if args.examples:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(args.examples.resolve(), root / "examples", ignore=shutil.ignore_patterns("output", "__pycache__"))
            programs = [
                [str(root / "examples/ethereum/E01_ethereum_pos/ethereum_pos.py"), "--no-eth-explorer", "--beacon-nodes", "1", "--validators-per-beacon", "1", "--output", str(root / "pos-output")],
                ["-c", "import runpy; m=runpy.run_path('examples/ethereum/E00_ethereum_poa/ethereum_poa.py'); m['run'](dumpfile='poa.bin', hosts_per_as=1, total_eth_nodes=7, total_accounts_per_node=1)"],
            ]
            for program in programs:
                result = subprocess.run([sys.executable, *program], cwd=root, capture_output=True, text=True, timeout=180)
                if result.returncode:
                    raise RuntimeError(result.stdout + result.stderr)
            assert (root / "pos-output/docker-compose.yml").is_file()
            assert (root / "poa.bin").is_file()
            print("Copied Ethereum examples work with installed ChainSeed and SeedEmu packages")
            for example in ("E01_ethereum_pos", "E02_eth_explorer", "E03_lookingglass", "E04_faucet", "E05_deploy_contract", "E06_oracle", "E07_validator"):
                manifest = root / "examples" / "ethereum" / example / "example.yaml"
                result = subprocess.run(
                    [sys.executable, "-m", "chainseed.testing.cli", "compile", str(manifest), "--artifact-dir", str(root / "artifacts" / example)],
                    cwd=root, capture_output=True, text=True, timeout=180,
                )
                if result.returncode:
                    raise RuntimeError(result.stdout + result.stderr)
                print(example + " installed-package compilation passed")


if __name__ == "__main__":
    main()
