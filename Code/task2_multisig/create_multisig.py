"""
Task 2 (Step 1): Create a 2-of-2 Multisig Script and P2SH Bitcoin Testnet Address.
Reference: Lab 02 Section 5.3 — Create a 2-of-2 Multisig Script.

Supports:
  1. Generating two random private keys via `os.urandom(32)` as shown in Section 5.3, OR
  2. Accepting two provided public keys (`--pubkey1`, `--pubkey2`) as mentioned in Section 5.2
     ("create a 2-of-2 multisig script using provided public keys").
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
from bitcoin.core.script import OP_2, OP_CHECKMULTISIG, CScript
from bitcoin.wallet import CBitcoinSecret, P2SHBitcoinAddress
from config import MULTISIG_WALLET_FILE


def generate_multisig_wallet(
    force_new: bool = False,
    pubkey1_hex: str | None = None,
    pubkey2_hex: str | None = None,
) -> dict:
    """
    Generate or load a 2-of-2 P2SH Multisig script and Testnet address.
    """
    if bool(pubkey1_hex) != bool(pubkey2_hex):
        raise ValueError("Both --pubkey1 and --pubkey2 must be provided together.")

    if (
        os.path.exists(MULTISIG_WALLET_FILE)
        and not force_new
        and not (pubkey1_hex and pubkey2_hex)
    ):
        with open(MULTISIG_WALLET_FILE, "r", encoding="utf-8") as f:
            wallet = json.load(f)
        print(f"[Info] Loaded existing 2-of-2 Multisig wallet from {MULTISIG_WALLET_FILE}")
        print("       (Pass --new to overwrite with freshly generated random keys)")
        secret1_bytes = bytes.fromhex(wallet["secret1_bytes_hex"])
        secret2_bytes = bytes.fromhex(wallet["secret2_bytes_hex"])
    else:
        secret1_bytes = os.urandom(32)
        secret2_bytes = os.urandom(32)

    if pubkey1_hex and pubkey2_hex:
        # Mode B: Using externally provided public keys (Section 5.2)
        private_key1 = None
        private_key2 = None
        public_key1 = bytes.fromhex(pubkey1_hex.strip())
        public_key2 = bytes.fromhex(pubkey2_hex.strip())
    else:
        # =====================================================================
        # Mode A: Exact 2-of-2 Multisig Script logic from Lab 02 Section 5.3
        # =====================================================================
        # Generate two random private keys
        private_key1 = CBitcoinSecret.from_secret_bytes(secret1_bytes)
        private_key2 = CBitcoinSecret.from_secret_bytes(secret2_bytes)

        # Derive the public keys
        public_key1 = private_key1.pub
        public_key2 = private_key2.pub

    # Create a 2-of-2 multisig redeem script
    redeem_script = CScript([OP_2, public_key1, public_key2, OP_2, OP_CHECKMULTISIG])

    # Create a P2SH address from the redeem script
    address = P2SHBitcoinAddress.from_redeemScript(redeem_script)

    print("Private Key 1:", private_key1 if private_key1 else "(External Public Key 1 Provided)")
    print("Private Key 2:", private_key2 if private_key2 else "(External Public Key 2 Provided)")
    print("Public Key 1:", public_key1.hex())
    print("Public Key 2:", public_key2.hex())
    print("Redeem Script:", redeem_script.hex())
    print("Multisig Address:", address)
    # =========================================================================

    script_pubkey = address.to_scriptPubKey()
    wallet_data = {
        "type": "P2SH_2OF2_MULTISIG",
        "network": "testnet",
        "secret1_bytes_hex": secret1_bytes.hex() if private_key1 else None,
        "secret2_bytes_hex": secret2_bytes.hex() if private_key2 else None,
        "private_key1_wif": str(private_key1) if private_key1 else None,
        "private_key2_wif": str(private_key2) if private_key2 else None,
        "public_key1_hex": public_key1.hex(),
        "public_key2_hex": public_key2.hex(),
        "redeem_script_hex": redeem_script.hex(),
        "redeem_script_asm": "OP_2 <pubKey1> <pubKey2> OP_2 OP_CHECKMULTISIG",
        "address": str(address),
        "script_pubkey_hex": b2x(bytes(script_pubkey)),
        "script_pubkey_asm": "OP_HASH160 <redeemScriptHash160> OP_EQUAL",
    }

    if private_key1 and private_key2:
        with open(MULTISIG_WALLET_FILE, "w", encoding="utf-8") as f:
            json.dump(wallet_data, f, indent=2)
        print(f"\n[Saved] 2-of-2 Multisig Wallet written to: {MULTISIG_WALLET_FILE}")
    print(f"P2SH Locking Script (scriptPubKey Hex): {wallet_data['script_pubkey_hex']}")
    return wallet_data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Task 2: Create a 2-of-2 Multisig Script & P2SH Address")
    parser.add_argument("--new", action="store_true", help="Force generation of two new random private keys")
    parser.add_argument("--pubkey1", type=str, default=None, help="Optional provided Public Key 1 (hex)")
    parser.add_argument("--pubkey2", type=str, default=None, help="Optional provided Public Key 2 (hex)")
    args = parser.parse_args()

    generate_multisig_wallet(
        force_new=args.new,
        pubkey1_hex=args.pubkey1,
        pubkey2_hex=args.pubkey2,
    )
