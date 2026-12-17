# analysis/simulation_runner.py

import math
import os
import random
import pandas as pd

from attacker.attacker import NetworkAttacker
from network.node import Node

RESULTS_DIR = "analysis/results"
CSV_PATH = os.path.join(RESULTS_DIR, "simulation_results.csv")


def nakamoto_probability(q, z):
    """Attacker success probability from Nakamoto (2008), section 11."""
    p = 1 - q
    if q >= p:
        return 1.0
    lam = z * q / p
    s = 1.0
    for k in range(z + 1):
        poisson = math.exp(-lam) * lam ** k / math.factorial(k)
        s -= poisson * (1 - (q / p) ** (z - k))
    return s


def run_one_attack(power, confirmations, difficulty, rng):
    node = Node("HONEST", difficulty=difficulty, genesis_balances={"EVE": 10})
    attacker = NetworkAttacker("EVE", "MERCHANT", node, hash_power_ratio=power,
                               confirmations=confirmations, rng=rng)
    return attacker.simulate_attack()


def run_simulation(hash_powers=(0.1, 0.25, 0.5, 0.75, 1.0, 1.5),
                   confirmations_list=(1, 2, 4, 6),
                   rounds=100, difficulty=1, seed=42, save=True):
    """For every (hash power, confirmations) pair, repeat the attack `rounds` times."""
    rng = random.Random(seed)
    rows = []
    for z in confirmations_list:
        for power in hash_powers:
            wins = sum(run_one_attack(power, z, difficulty, rng) for _ in range(rounds))
            q = power / (1 + power)
            rows.append({
                "hash_power_ratio": power,
                "attacker_share": round(q, 3),
                "confirmations": z,
                "success_rate": wins / rounds,
                "theory_nakamoto": round(nakamoto_probability(q, z + 1), 3),
            })
            print(f"  z={z}  ratio={power:<5} share={q:.2f}  success={wins / rounds:.2f}")
    df = pd.DataFrame(rows)
    if save:
        os.makedirs(RESULTS_DIR, exist_ok=True)
        df.to_csv(CSV_PATH, index=False)
        print(f"\n[ok] results saved to {CSV_PATH}")
    return df


if __name__ == "__main__":
    run_simulation()
