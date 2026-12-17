# blockchain/transaction.py

import time


class Transaction:
    """A simple transfer of value (signatures are skipped for simplicity)."""

    def __init__(self, sender, receiver, amount, timestamp=None):
        self.sender = sender
        self.receiver = receiver
        self.amount = amount
        self.timestamp = timestamp if timestamp is not None else time.time()

    def to_dict(self):
        return {
            "sender": self.sender,
            "receiver": self.receiver,
            "amount": self.amount,
            "timestamp": self.timestamp,
        }

    @staticmethod
    def from_dict(data):
        return Transaction(data["sender"], data["receiver"],
                           data["amount"], data.get("timestamp"))
