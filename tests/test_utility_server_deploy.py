"""Verify the utility server's constructor arguments and deployer account through rendered files."""
import json

from eth_account import Account
from seedemu.core import Action, Binding, Emulator, Filter
from seedemu.layers import Base, Routing

from chainseed.services.ethereum import ConsensusMechanism, EthereumService


KEY = '0x' + '11' * 32


def utility_host(constructor_args=None, deployer_key=None):
    emu = Emulator()
    base = Base()
    system = base.createAutonomousSystem(150)
    system.createNetwork('net0')
    system.createRouter('router0').joinNetwork('net0')
    for name in ('b0', 'faucet', 'utility'):
        system.createHost(name).joinNetwork('net0')
        emu.addBinding(Binding(name, action=Action.FIRST,
                               filter=Filter(asn=150, nodeName=f'^{name}$')))
    emu.addLayer(base)
    emu.addLayer(Routing())
    eth = EthereumService()
    chain = eth.createBlockchain('poa', ConsensusMechanism.POA)
    chain.createNode('b0').enableGethHttp().setBootNode(True)
    chain.createFaucetServer(vnode='faucet', port=80, linked_eth_node='b0')
    utility = chain.createEthUtilityServer(vnode='utility', port=5000,
                                           linked_eth_node='b0', linked_faucet_node='faucet')
    utility.deployContractByContent('Demo', '[]', '6080', constructor_args=constructor_args)
    if deployer_key:
        utility.setDeployerAccountFromKey(deployer_key)
    emu.addLayer(eth)
    emu.render()
    return system.getHost('utility')


def files(host):
    return {item.get()[0]: item.get()[1] for item in host.getFiles()}


def test_constructor_args_reach_the_deploy_script():
    script = files(utility_host(constructor_args=[3000000000000000000]))['/utility_server/deploy_contract.py']
    assert "CONSTRUCTOR_ARGS = {'Demo': (3000000000000000000,)}" in script
    assert 'contract.constructor(*constructor_args)' in script


def test_without_constructor_args_the_deploy_script_deploys_plain():
    script = files(utility_host())['/utility_server/deploy_contract.py']
    assert 'CONSTRUCTOR_ARGS = {}' in script
    assert 'CONSTRUCTOR_ARGS.get(contract_name, ())' in script


def test_a_supplied_deployer_account_is_placed_for_reuse():
    placed = files(utility_host(deployer_key=KEY))
    account = json.loads(placed['/utility_server/account.json'])
    assert account['address'] == Account.from_key(KEY).address
    assert account['private_key'] == KEY
    script = placed['/utility_server/fund_account.py']
    assert 'return createAccount()' in script and 'loadAccount()' in script


def test_without_a_supplied_account_the_server_creates_one_on_boot():
    assert '/utility_server/account.json' not in files(utility_host())
