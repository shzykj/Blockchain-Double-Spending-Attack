# Getting Started

1. Install Python 3.9+.
2. `python -m venv venv && source venv/bin/activate` (Windows: `venv\Scripts\activate`)
3. `pip install -r requirements.txt`
4. Run from the project root:
   - `python main.py --single`      one verbose attack
   - `python main.py --simulate`    full experiment + plot

## Tweak the experiment
- Mining difficulty: `difficulty=` argument of `Node(...)` / `run_simulation(difficulty=...)`
- Attacker power: `hash_powers=(...)` in `run_simulation`
- Merchant patience: `confirmations_list=(...)` in `run_simulation`
- Give-up threshold: `give_up_deficit` in `NetworkAttacker`

## Common issues
- `ModuleNotFoundError`: run commands from the project root.
- Port busy (HTTP node): choose another `--port`.
