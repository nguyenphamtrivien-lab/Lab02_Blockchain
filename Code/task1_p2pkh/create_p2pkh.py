"""
Task 1 (Step 1): Create a P2PKH Script and Bitcoin Testnet Address.
Reference: Lab 02 Section 4.3 — Create a P2PKH Script.

Follows the exact code structure from Lab 02.pdf while persisting the generated
32-byte secret, WIF private key, public key, and Testnet P2PKH address to
`wallets/p2pkh_wallet.json` so that funds received from a Testnet faucet are never lost.
"""
import argparse
import json
import os
import sys

# Ensure parent Code/ directory is on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import utils  # Applies OpenSSL 3.x patch and SelectParams('testnet')
from bitcoin import *
from bitcoin.core import b2x
from bitcoin.wallet import CBitcoinSecret, P2PKHBitcoinAddress
from config import P2PKH_WALLET_FILE


def generate_p2pkh_wallet(force_new: bool = False, secret_hex: str | None = None) -> dict:
    """
    Generate or load a P2PKH keypair and Bitcoin Testnet address.
    """
    if os.path.exists(P2PKH_WALLET_FILE) and not force_new and not secret_hex:
        with open(P2PKH_WALLET_FILE, "r", encoding="utf-8") as f:
            wallet = json.load(f)
        print(f"[Info] Loaded existing P2PKH wallet from {P2PKH_WALLET_FILE}")
        print("       (Pass --new to overwrite with a freshly generated random key)")
        secret_bytes = bytes.fromhex(wallet["secret_bytes_hex"])
    else:
        secret_bytes = bytes.fromhex(secret_hex) if secret_hex else os.urandom(32)

    # =========================================================================
    # Exact P2PKH Script creation logic required by Lab 02 Section 4.3
    # =========================================================================
    # Generate a random private key
    private_key = CBitcoinSecret.from_secret_bytes(secret_bytes)

    # Derive the public key and Bitcoin address
    public_key = private_key.pub
    address = P2PKHBitcoinAddress.from_pubkey(public_key)

    print("Private Key:", private_key)
    print("Public Key:", public_key.hex())
    print("Bitcoin Address:", address)
    # =========================================================================

    script_pubkey = address.to_scriptPubKey()
    wallet_data = {
        "type": "P2PKH",
        "network": "testnet",
        "secret_bytes_hex": secret_bytes.hex(),
        "private_key_wif": str(private_key),
        "public_key_hex": public_key.hex(),
        "address": str(address),
        "script_pubkey_hex": b2x(bytes(script_pubkey)),
        "script_pubkey_asm": "OP_DUP OP_HASH160 <pubKeyHash> OP_EQUALVERIFY OP_CHECKSIG",
    }

    with open(P2PKH_WALLET_FILE, "w", encoding="utf-8") as f:
        json.dump(wallet_data, f, indent=2)

    print(f"\n[Saved] P2PKH Wallet details written to: {P2PKH_WALLET_FILE}")
    print(f"Locking Script (scriptPubKey Hex): {wallet_data['script_pubkey_hex']}")
    return wallet_data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Task 1: Create a P2PKH Script and Testnet Address")
    parser.add_argument("--new", action="store_true", help="Force generation of a new random private key")
    parser.add_argument("--secret", type=str, default=None, help="Optional 64-char hex secret bytes")
    args = parser.parse_args()

    generate_p2pkh_wallet(force_new=args.new, secret_hex=args.secret)
