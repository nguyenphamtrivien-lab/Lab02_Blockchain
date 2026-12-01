"""
Task 2 (Step 2): Spend Locked Funds from a 2-of-2 P2SH Multisig Address.
Reference: Lab 02 Section 5.3 — Spend Locked Funds.

Constructs a transaction spending a 2-of-2 P2SH UTXO, signs it with both private keys
(`private_key1` and `private_key2`), attaches `OP_0` and `redeem_script`, locally verifies
the script against Bitcoin's `VerifyScript(..., (SCRIPT_VERIFY_P2SH,))` engine, and
broadcasts the transaction to the Bitcoin Testnet.
"""
import argparse
import json
import os
import sys

# Ensure parent Code/ directory is on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import utils  # Applies OpenSSL 3.x patch and SelectParams('testnet')
from bitcoin import *
from bitcoin.core.script import OP_2, OP_CHECKMULTISIG, CScript
from bitcoin.wallet import CBitcoinSecret, P2SHBitcoinAddress
from config import (
    DEFAULT_FEE_MULTISIG,
    DUST_THRESHOLD,
    MULTISIG_WALLET_FILE,
    P2PKH_WALLET_FILE,
)
from utils.api_client import broadcast_tx, fetch_utxos
from utils.tx_helpers import (
    create_signed_transaction,
    create_txin,
    create_txout,
    describe_transaction,
)


def spend_multisig_funds(
    txid: str | None = None,
    output_index: int | None = None,
    destination_address: str | None = None,
    amount_to_send: int | None = None,
    utxo_value: int | None = None,
    fee: int = DEFAULT_FEE_MULTISIG,
    network: str | None = None,
    dry_run: bool = False,
):
    """
    Create, dual-sign, locally verify, and broadcast a transaction spending a 2-of-2 P2SH Multisig UTXO.
    """
    if not os.path.exists(MULTISIG_WALLET_FILE):
        raise FileNotFoundError(
            f"Multisig wallet not found at {MULTISIG_WALLET_FILE}. Run create_multisig.py first."
        )

    with open(MULTISIG_WALLET_FILE, "r", encoding="utf-8") as f:
        wallet = json.load(f)

    # =========================================================================
    # Exact Private Keys, Redeem Script & P2SH Address reconstruction (Sec 5.3)
    # =========================================================================
    secret1_bytes = bytes.fromhex(wallet["secret1_bytes_hex"])
    secret2_bytes = bytes.fromhex(wallet["secret2_bytes_hex"])

    private_key1 = CBitcoinSecret.from_secret_bytes(secret1_bytes)
    private_key2 = CBitcoinSecret.from_secret_bytes(secret2_bytes)

    public_key1 = private_key1.pub
    public_key2 = private_key2.pub

    redeem_script = CScript([OP_2, public_key1, public_key2, OP_2, OP_CHECKMULTISIG])
    address = P2SHBitcoinAddress.from_redeemScript(redeem_script)

    print("Loaded 2-of-2 Multisig P2SH Source Address:", address)

    # Default destination: Task 1 P2PKH address if available
    if not destination_address:
        if os.path.exists(P2PKH_WALLET_FILE):
            with open(P2PKH_WALLET_FILE, "r", encoding="utf-8") as pf:
                p2pkh_wallet = json.load(pf)
                destination_address = p2pkh_wallet["address"]
                print(f"[Auto-Destination] Returning funds to Task 1 P2PKH Address: {destination_address}")
        else:
            destination_address = str(address)
            print(f"[Auto-Destination] Sending to self Multisig Address: {destination_address}")

    # Auto-discover UTXO from Testnet API if txid is not manually passed
    matched_net = network
    if not txid or output_index is None:
        print(f"Querying Testnet Explorer APIs for UTXOs of {address} ...")
        utxos, matched_net = fetch_utxos(str(address), network=network)
        if not utxos:
            print(
                "\n[Info] No live UTXOs found on Testnet yet for this multisig address.\n"
                f"       1. Send Testnet BTC to '{address}' (from Task 1 or a Faucet), OR\n"
                "       2. Pass --txid <64-hex> --vout <index> --amount <sats> (--dry-run for offline demo)."
            )
            return None
        chosen = max(utxos, key=lambda u: u.get("value", 0))
        txid = chosen["txid"]
        output_index = int(chosen["vout"])
        utxo_value = int(chosen["value"])
        print(f"[Found UTXO on {matched_net}] {txid}:{output_index} ({utxo_value} satoshis)")

    # Calculate amount_to_send and validate against fee, dust limit, and UTXO value
    if amount_to_send is None:
        if utxo_value is not None:
            amount_to_send = utxo_value - fee
        else:
            raise ValueError("Please specify --amount (in satoshis) when spending a manual UTXO.")

    if amount_to_send < DUST_THRESHOLD:
        raise ValueError(
            f"amount_to_send ({amount_to_send} sats) is below dust limit ({DUST_THRESHOLD} sats)."
        )
    if utxo_value is not None and amount_to_send + fee > utxo_value:
        raise ValueError(
            f"Insufficient funds: amount_to_send ({amount_to_send}) + fee ({fee}) exceeds UTXO value ({utxo_value})."
        )

    # =========================================================================
    # Exact Transaction Construction & 2-of-2 Signing flow from Lab 02 Sec 5.3
    # =========================================================================
    # Create a transaction input (UTXO)
    txin = create_txin(txid, output_index)

    # Create a transaction output to the desired destination
    txout = create_txout(amount_to_send, destination_address)
    txouts = [txout]

    # Add change output back to multisig address if UTXO value exceeds amount_to_send + fee + dust
    if utxo_value is not None:
        change_amount = utxo_value - amount_to_send - fee
        if change_amount >= DUST_THRESHOLD:
            change_txout = create_txout(change_amount, str(address))
            txouts.append(change_txout)
            print(f"[Change Output] Returning {change_amount} satoshis to {address} (Fee: {fee} sats)")

    # Create the transaction
    tx = create_signed_transaction([txin], txouts, [private_key1, private_key2], redeem_script)

    describe_transaction(tx, label="Task 2: Signed 2-of-2 P2SH Multisig Spending Transaction")
    print("[VerifyScript] Local P2SH + 2-of-2 OP_CHECKMULTISIG execution: PASSED!")

    # Broadcast the transaction
    broadcast_tx(tx, network=matched_net, dry_run=dry_run)
    return tx


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Task 2: Spend Locked Funds from 2-of-2 Multisig Address")
    parser.add_argument("--txid", type=str, default=None, help="UTXO Transaction ID (64-char hex)")
    parser.add_argument("--vout", type=int, default=None, help="UTXO Output index (0, 1, ...)")
    parser.add_argument("--dest", type=str, default=None, help="Destination Testnet address")
    parser.add_argument("--amount", type=int, default=None, help="Amount to send in satoshis")
    parser.add_argument("--utxo-value", type=int, default=None, help="Total value of input UTXO in satoshis")
    parser.add_argument("--fee", type=int, default=DEFAULT_FEE_MULTISIG, help="Miner fee in satoshis")
    parser.add_argument("--network", type=str, choices=["testnet3", "testnet4"], default=None)
    parser.add_argument("--dry-run", action="store_true", help="Sign and verify locally without HTTP broadcast")
    args = parser.parse_args()

    spend_multisig_funds(
        txid=args.txid,
        output_index=args.vout,
        destination_address=args.dest,
        amount_to_send=args.amount,
        utxo_value=args.utxo_value,
        fee=args.fee,
        network=args.network,
        dry_run=args.dry_run,
    )
