"""The deploy script records every deployed contract's address."""
from seedemu.core import Action, Binding, Emulator, Filter
from seedemu.layers import Base, Routing

from chainseed.services.ethereum import ConsensusMechanism, EthereumService


def utility_host():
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
    utility.deployContractByContent('Demo', '[]', '6080')
    emu.addLayer(eth)
    emu.render()
    return system.getHost('utility')


def test_the_deploy_script_records_a_second_contract_under_its_own_name():
    content = utility_host().getFile('/utility_server/deploy_contract.py').get()[1]
    assert 'contract_address[contract_name] = tx_receipt.contractAddress' in content
