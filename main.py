# main.py

import argparse
from analysis.simulation_runner import run_simulation
from analysis.result_visualizer import plot_attack_success
from network.node import Node
from attacker.attacker import NetworkAttacker


def run_single_attack(power=1.5, confirmations=2):
    """One verbose attack, in memory, with the final ledgers printed."""
    node = Node("HONEST", difficulty=2, genesis_balances={"EVE": 10}, verbose=True)
    attacker = NetworkAttacker("EVE", "MERCHANT", node, hash_power_ratio=power,
                               confirmations=confirmations, verbose=True)
    print(f"Attacker hash-power ratio={power}, merchant waits {confirmations} confirmation(s)\n")
    success = attacker.simulate_attack()

    print("\n[Single Attack Result]")
    print("=======================")
    print("Attack SUCCEEDED - merchant was defrauded." if success else "Attack FAILED - merchant keeps the payment.")
    print("Final honest-chain length:", len(node.blockchain.chain))
    print("Chain valid:", node.blockchain.is_chain_valid())
    print("Balances on honest node:", node.blockchain.get_balances())


def main():
    parser = argparse.ArgumentParser(description="Blockchain Double-Spending Simulator")
    parser.add_argument("--single", action="store_true", help="run one verbose attack")
    parser.add_argument("--simulate", "--distributed", dest="simulate", action="store_true",
                        help="run the full sweep (hash power x confirmations), save CSV + plot")
    parser.add_argument("--plot", action="store_true", help="re-plot the last saved results")
    parser.add_argument("--rounds", type=int, default=100, help="attacks per scenario (default 100)")
    parser.add_argument("--power", type=float, default=1.5, help="hash-power ratio for --single")
    parser.add_argument("--confirmations", type=int, default=2, help="confirmations for --single")
    args = parser.parse_args()

    if args.single:
        run_single_attack(args.power, args.confirmations)
    elif args.simulate:
        run_simulation(rounds=args.rounds)
        plot_attack_success()
    elif args.plot:
        plot_attack_success()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
