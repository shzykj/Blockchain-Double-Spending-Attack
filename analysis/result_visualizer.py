# analysis/result_visualizer.py

import os
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

CSV_PATH = "analysis/results/simulation_results.csv"
PLOT_PATH = "analysis/results/success_rate_plot.png"


def plot_attack_success(csv_file=CSV_PATH, out_file=PLOT_PATH, show=False):
    """Success rate vs attacker share, one line per confirmation depth (dashed = theory)."""
    df = pd.read_csv(csv_file)
    plt.figure(figsize=(8, 5))
    for z, g in df.groupby("confirmations"):
        line, = plt.plot(g["attacker_share"], g["success_rate"], marker="o",
                         label=f"simulated, z={z}")
        plt.plot(g["attacker_share"], g["theory_nakamoto"], linestyle="--",
                 color=line.get_color(), alpha=0.6)
    plt.title("Double-spend success rate vs attacker hash-power share")
    plt.xlabel("Attacker share of total hash power (q)")
    plt.ylabel("Success probability")
    plt.ylim(0, 1.05)
    plt.grid(True, alpha=0.3)
    plt.legend()
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    plt.savefig(out_file, dpi=150, bbox_inches="tight")
    print(f"[ok] plot saved to {out_file}")
    if show:
        plt.show()
    plt.close()


if __name__ == "__main__":
    plot_attack_success(show=True)
