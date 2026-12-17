# network/node.py

from blockchain.blockchain import Blockchain
from blockchain.block import Block
from blockchain.transaction import Transaction


class Node:
    """An honest full node: local chain + mempool + consensus rules."""

    def __init__(self, address, peers=None, difficulty=2, genesis_balances=None, verbose=False):
        self.address = address
        self.peers = peers or []
        self.blockchain = Blockchain(difficulty, genesis_balances)
        self.mempool = []          # list of tx dicts
        self.verbose = verbose

    def log(self, msg):
        if self.verbose:
            print(f"[{self.address}] {msg}")

    # ---- transactions ----
    def add_transaction(self, tx_data):
        """Accept a tx only if the sender can afford it, counting unconfirmed spends too.
        This is how a node rejects a double-spend that conflicts with its own view."""
        tx = Transaction.from_dict(tx_data).to_dict()
        balances = self.blockchain.get_balances()
        pending_spend = sum(t["amount"] for t in self.mempool if t["sender"] == tx["sender"])
        if balances.get(tx["sender"], 0) - pending_spend < tx["amount"]:
            self.log(f"REJECTED (insufficient funds / double-spend): {tx}")
            return False
        self.mempool.append(tx)
        self.log(f"tx accepted into mempool: {tx}")
        return True

    # ---- mining ----
    def mine(self):
        """Mine one block from the mempool. Returns the block (or None)."""
        for tx in self.mempool:
            self.blockchain.add_transaction(tx)
        block = self.blockchain.mine_pending_transactions(self.address)
        self.mempool = []
        self.log(f"mined block #{block.index} {block.hash[:10]}")
        return block

    # ---- receiving data from peers ----
    def receive_block(self, block_data):
        block = Block.from_dict(block_data)
        candidate = self.blockchain.chain + [block]
        if (block.index == len(self.blockchain.chain)
                and block.previous_hash == self.blockchain.get_last_block().hash
                and self.blockchain.is_chain_valid(candidate)):
            self.blockchain.chain = candidate
            return True
        return False

    def receive_chain(self, chain_data):
        """Receive a whole competing chain (list of block dicts); longest valid wins."""
        new_chain = [Block.from_dict(b) for b in chain_data]
        replaced = self.blockchain.replace_chain(new_chain)
        self.log("REORG: adopted a longer chain" if replaced else "kept own chain")
        return replaced

    def confirmations_of(self, receiver, amount, sender):
        """How many blocks deep is the payment sender->receiver in our chain? 0 if absent."""
        for block in self.blockchain.chain:
            for tx in block.transactions:
                if (tx["sender"], tx["receiver"], tx["amount"]) == (sender, receiver, amount):
                    return len(self.blockchain.chain) - block.index
        return 0
