# attacker/attacker.py

import random
from blockchain.blockchain import Blockchain
from blockchain.transaction import Transaction


class NetworkAttacker:
    """Simulates a double-spend by a miner who controls a share of the hash power.

    Story
    -----
    1. EVE pays MERCHANT (tx1) on the public chain.
    2. EVE secretly builds a private fork containing tx2 (same coins -> EVE_2).
    3. MERCHANT ships the goods after `confirmations` blocks.
    4. EVE keeps mining privately. If her fork becomes LONGER than the public
       chain she publishes it; honest nodes reorganise and tx1 vanishes.

    hash_power_ratio = attacker speed / honest speed  (2.0 -> twice as fast).
    Each new block is therefore found by the attacker with probability
    q = ratio / (1 + ratio); the blocks themselves use real Proof-of-Work.
    """

    def __init__(self, attacker_address, victim_address, honest_node,
                 hash_power_ratio=1.0, confirmations=2, amount=10,
                 give_up_deficit=8, rng=None, verbose=False):
        self.attacker_address = attacker_address
        self.victim_address = victim_address
        self.honest_node = honest_node
        self.hash_power_ratio = hash_power_ratio
        self.confirmations = confirmations
        self.amount = amount
        self.give_up_deficit = give_up_deficit
        self.rng = rng or random.Random()
        self.verbose = verbose
        self.q = hash_power_ratio / (1 + hash_power_ratio)
        # Private fork starts from the same genesis as the honest chain
        self.private_chain = Blockchain(honest_node.blockchain.difficulty,
                                        honest_node.blockchain.genesis_balances)

    def log(self, msg):
        if self.verbose:
            print(f"[ATTACKER] {msg}")

    def simulate_attack(self):
        """Run one attack. Returns True if the double-spend succeeded."""
        node = self.honest_node
        eve, merchant, amt = self.attacker_address, self.victim_address, self.amount

        # Step 1: public payment to the merchant
        tx1 = Transaction(eve, merchant, amt).to_dict()
        assert node.add_transaction(tx1), "honest node rejected the legit payment"
        node.mine()                                    # block #1 holds tx1
        self.log(f"tx1 {eve}->{merchant} ({amt}) mined into block #1 of the honest chain")

        # Step 2: conflicting private tx. Honest nodes would refuse it:
        tx2 = Transaction(eve, "EVE_2", amt).to_dict()
        accepted = node.add_transaction(tx2)
        self.log(f"honest node accepts conflicting tx2? {accepted}  (expected False)")
        self.private_chain.add_transaction(tx2)

        # Step 3: attacker mines first block (contains tx2) privately
        self.private_chain.mine_pending_transactions(eve)

        # Step 4: public chain grows until the merchant sees enough confirmations;
        # in parallel the attacker may find blocks with probability q.
        while node.confirmations_of(merchant, amt, eve) < self.confirmations:
            self._step()
        self.log(f"merchant sees {self.confirmations} confirmation(s) and ships the goods")

        # Step 5: the race
        while True:
            honest_len = len(node.blockchain.chain)
            private_len = len(self.private_chain.chain)
            if private_len > honest_len:
                chain_data = [b.to_dict() for b in self.private_chain.chain]
                node.receive_chain(chain_data)                      # broadcast fork
                ok = node.confirmations_of(merchant, amt, eve) == 0  # tx1 erased?
                self.log("fork published -> " + ("REORG, merchant payment erased!" if ok else "rejected"))
                return ok
            if honest_len - private_len > self.give_up_deficit:
                self.log("attacker gives up (too far behind)")
                return False
            self._step()

    def _step(self):
        """One block is found: by the attacker with prob q, else by the honest network."""
        if self.rng.random() < self.q:
            self.private_chain.mine_pending_transactions(self.attacker_address)
        else:
            self.honest_node.mine()
