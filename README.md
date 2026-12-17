# Blockchain Double-Spending Attack Simulation

A small Python simulation of a proof-of-work blockchain that shows **how a double-spend attack works** and how its success depends on the attacker's **hash power** and the number of **confirmations** the merchant waits for.

## Project structure

```
project-root/
├── blockchain/            # Core blockchain logic
│   ├── block.py           # Block + Proof-of-Work mining
│   ├── transaction.py     # Transaction (sender, receiver, amount)
│   └── blockchain.py      # Chain, balance replay, validation, longest-chain rule
├── network/
│   ├── node.py            # Honest node: chain, mempool, consensus (reorg)
│   └── p2p.py             # Optional Flask HTTP wrapper around a node
├── attacker/
│   └── attacker.py        # Double-spend attacker (private fork + race)
├── analysis/
│   ├── simulation_runner.py   # Sweeps hash power x confirmations, writes CSV
│   └── result_visualizer.py   # Plots success rate (simulated vs theory)
├── utils/
│   └── crypto.py          # SHA-256 + PoW check
├── main.py                # Entry point
└── requirements.txt
```

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py --single                       # one verbose attack
python main.py --single --power 0.3 --confirmations 4
python main.py --simulate --rounds 200        # full sweep -> CSV + plot
python main.py --plot                         # re-plot last results
```

Results are written to `analysis/results/simulation_results.csv` and `analysis/results/success_rate_plot.png`.
(`--distributed` is kept as an alias of `--simulate`.)

## How the attack works

1. **Eve** pays **Merchant** 10 coins (tx1) on the public chain.
2. Eve secretly builds a **private fork** containing tx2, the same 10 coins sent to her own second address. An honest node rejects tx2 because Eve's funds are already spent, so the double-spend can only succeed through a fork.
3. Merchant waits for *z* confirmations, then ships the goods.
4. Eve keeps mining privately. Each new block is found by Eve with probability `q = ratio / (1 + ratio)`, otherwise by the honest network (blocks use real Proof-of-Work).
5. If Eve's fork becomes **longer** than the honest chain she publishes it. Honest nodes adopt the longest valid chain (a **reorg**), tx1 disappears and the merchant is left with nothing.

## Key concepts

- **Double-spend protection inside one chain:** `Blockchain.balances_of()` replays the ledger and rejects any overspend.
- **Nakamoto consensus:** `Blockchain.replace_chain()` switches to a longer valid chain.
- **Hash power ratio:** attacker speed relative to the honest network.
- **Confirmations (z):** blocks built on top of the payment block before the merchant ships.
- **Theory curve:** `nakamoto_probability()` implements section 11 of the Bitcoin whitepaper; the plot overlays it as dashed lines.

## Optional: run a node as an HTTP server

```bash
python network/p2p.py --port 5001 --address NODE_1
curl http://localhost:5001/chain
curl -X POST http://localhost:5001/add_transaction -H "Content-Type: application/json" \
     -d '{"sender":"EVE","receiver":"MERCHANT","amount":10}'
curl http://localhost:5001/mine
curl http://localhost:5001/balances
```

Sending a second `EVE -> someone` payment of 10 returns `{"success": false}`: the node refuses the double-spend.

## Notes and limitations

- The attacker gives up when more than 8 blocks behind, so at q = 0.5 success is slightly under 100%.
- Success is counted only when the private fork is strictly longer (ties do not trigger a reorg).
- No digital signatures, fees, or real network latency; difficulty is low so simulations run fast.

## Countermeasures to discuss

- Wait for more confirmations on high-value payments.
- Alert on conflicting transactions and long reorgs.
- Checkpointing or finality gadgets.
- Keep mining decentralized so no one controls close to 50% of hash power.


