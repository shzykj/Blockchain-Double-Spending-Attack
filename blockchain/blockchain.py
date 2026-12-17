# blockchain/blockchain.py

import time
from .block import Block
from .transaction import Transaction
from utils.crypto import validate_proof

MINING_REWARD = 1
# Fixed genesis timestamp so every node starts from the identical genesis block
GENESIS_TIMESTAMP = 0


class Blockchain:
    def __init__(self, difficulty=2, genesis_balances=None):
        self.difficulty = difficulty
        # Initial coin distribution, e.g. {"EVE": 10}
        self.genesis_balances = dict(genesis_balances or {})
        self.chain = []
        self.pending_transactions = []
        self.create_genesis_block()

    def create_genesis_block(self):
        self.chain = [Block(0, [], GENESIS_TIMESTAMP, "0")]

    def get_last_block(self):
        return self.chain[-1]

    # ---------- balances / double-spend protection ----------
    @staticmethod
    def balances_of(chain, genesis_balances):
        """Replay a chain from genesis. Raises ValueError on an overspend."""
        bal = dict(genesis_balances)
        for block in chain:
            for tx in block.transactions:
                if tx["sender"] != "System":
                    if bal.get(tx["sender"], 0) < tx["amount"]:
                        raise ValueError(
                            f"block {block.index}: {tx['sender']} overspends")
                    bal[tx["sender"]] -= tx["amount"]
                bal[tx["receiver"]] = bal.get(tx["receiver"], 0) + tx["amount"]
        return bal

    def get_balances(self):
        return self.balances_of(self.chain, self.genesis_balances)

    # ---------- transactions & mining ----------
    def add_transaction(self, tx):
        self.pending_transactions.append(tx)

    def mine_pending_transactions(self, miner_address):
        """Mine one block from pending txs (+ reward), append it to the chain."""
        reward = Transaction("System", miner_address, MINING_REWARD)
        txs = [t.to_dict() if isinstance(t, Transaction) else t
               for t in self.pending_transactions] + [reward.to_dict()]
        block = Block(len(self.chain), txs, time.time(), self.get_last_block().hash)
        block.mine_block(self.difficulty)
        self.chain.append(block)
        self.pending_transactions = []
        return block

    # ---------- validation ----------
    def is_chain_valid(self, chain=None):
        chain = chain or self.chain
        for i in range(1, len(chain)):
            cur, prev = chain[i], chain[i - 1]
            if cur.hash != cur.compute_hash():
                return False
            if cur.previous_hash != prev.hash:
                return False
            if not validate_proof(cur.hash, self.difficulty):
                return False
        try:
            self.balances_of(chain, self.genesis_balances)
        except ValueError:
            return False
        return True

    def replace_chain(self, new_chain):
        """Nakamoto consensus: adopt the longest valid chain."""
        if len(new_chain) > len(self.chain) and self.is_chain_valid(new_chain):
            self.chain = new_chain
            return True
        return False
