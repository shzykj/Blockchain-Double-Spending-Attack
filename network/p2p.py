# network/p2p.py
"""Optional HTTP wrapper: run one node as a Flask server.

    python network/p2p.py --port 5001 --address NODE_1
"""

import os
import sys
from flask import Flask, request, jsonify

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from network.node import Node  # noqa: E402


def create_app(node):
    app = Flask(__name__)

    @app.route("/chain", methods=["GET"])
    def get_chain():
        return jsonify({"length": len(node.blockchain.chain),
                        "chain": [b.to_dict() for b in node.blockchain.chain]})

    @app.route("/add_transaction", methods=["POST"])
    def add_transaction():
        ok = node.add_transaction(request.json)
        return jsonify({"success": ok}), (201 if ok else 400)

    @app.route("/mine", methods=["GET"])
    def mine():
        return jsonify(node.mine().to_dict())

    @app.route("/receive_block", methods=["POST"])
    def receive_block():
        ok = node.receive_block(request.json)
        return jsonify({"success": ok}), (200 if ok else 400)

    @app.route("/receive_chain", methods=["POST"])
    def receive_chain():
        ok = node.receive_chain(request.json["chain"])
        return jsonify({"replaced": ok})

    @app.route("/balances", methods=["GET"])
    def balances():
        return jsonify(node.blockchain.get_balances())

    @app.route("/peers", methods=["GET"])
    def peers():
        return jsonify({"peers": node.peers})

    return app


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--address", type=str, required=True)
    args = parser.parse_args()
    node = Node(args.address, genesis_balances={"EVE": 10}, verbose=True)
    create_app(node).run(host="127.0.0.1", port=args.port, threaded=True)
