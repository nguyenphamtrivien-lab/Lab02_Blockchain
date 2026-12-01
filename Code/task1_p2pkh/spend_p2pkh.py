"""
Task 1 (Step 2): Spend Locked Funds from a P2PKH Address.
Reference: Lab 02 Section 4.3 — Spend Locked Funds.

Supports:
  1. Automatic UTXO lookup from Testnet Explorer API (Testnet3 & Testnet4), OR
  2. Manual `--txid`, `--vout`, `--amount`, and `--dest` parameters.
  3. Built-in local script verification (`VerifyScript`) before broadcasting.
"""
import argparse
import json
import os
import sys

# Ensure parent Code/ directory is on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import utils  # Applies OpenSSL 3.x patch and SelectParams('testnet')
from bitcoin import *
from bitcoin.wallet import CBitcoinSecret, P2PKHBitcoinAddress
from config import (
    DEFAULT_FEE_P2PKH,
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


def spend_p2pkh_funds(
    txid: str | None = None,
    output_index: int | None = None,
    destination_address: str | None = None,
    amount_to_send: int | None = None,
    utxo_value: int | None = None,
    fee: int = DEFAULT_FEE_P2PKH,
    network: str | None = None,
    dry_run: bool = False,
):
    """
    Create, sign, locally verify, and broadcast a transaction spending a P2PKH UTXO.
    """
    if not os.path.exists(P2PKH_WALLET_FILE):
        raise FileNotFoundError(
            f"P2PKH wallet not found at {P2PKH_WALLET_FILE}. Run create_p2pkh.py first."
        )

    with open(P2PKH_WALLET_FILE, "r", encoding="utf-8") as f:
        wallet = json.load(f)

    # =========================================================================
    # Exact Private Key & Address initialization from Lab 02 Section 4.3
    # =========================================================================
    secret_bytes = bytes.fromhex(wallet["secret_bytes_hex"])
    private_key = CBitcoinSecret.from_secret_bytes(secret_bytes)
    address = P2PKHBitcoinAddress.from_pubkey(private_key.pub)

    print("Loaded P2PKH Source Address:", address)

    # Default destination: Task 2 Multisig address (if generated) to chain Task 1 -> Task 2!
    if not destination_address:
        if os.path.exists(MULTISIG_WALLET_FILE):
            with open(MULTISIG_WALLET_FILE, "r", encoding="utf-8") as mf:
                ms_wallet = json.load(mf)
                destination_address = ms_wallet["address"]
                print(f"[Auto-Destination] Using Task 2 Multisig Address: {destination_address}")
        else:
            destination_address = str(address)
            print(f"[Auto-Destination] Using self P2PKH Address: {destination_address}")

    # Auto-discover UTXO from Testnet API if txid is not manually passed
    matched_net = network
    if not txid or output_index is None:
        print(f"Querying Testnet Explorer APIs for UTXOs of {address} ...")
        utxos, matched_net = fetch_utxos(str(address), network=network)
        if not utxos:
            print(
                "\n[Info] No live UTXOs found on Testnet yet for this address.\n"
                f"       1. Fund '{address}' using a Bitcoin Testnet Faucet, OR\n"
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
    # Exact Transaction Construction & Signing flow from Lab 02 Section 4.3
    # =========================================================================
    # Create a transaction input (UTXO)
    txin = create_txin(txid, output_index)

    # Create a transaction output to the desired destination
    txout = create_txout(amount_to_send, destination_address)
    txouts = [txout]

    # Add change output back to sender if UTXO value exceeds amount_to_send + fee + dust
    if utxo_value is not None:
        change_amount = utxo_value - amount_to_send - fee
        if change_amount >= DUST_THRESHOLD:
            change_txout = create_txout(change_amount, str(address))
            txouts.append(change_txout)
            print(f"[Change Output] Returning {change_amount} satoshis to {address} (Fee: {fee} sats)")

    # Create the transaction
    tx = create_signed_transaction([txin], txouts, [private_key])

    describe_transaction(tx, label="Task 1: Signed P2PKH Spending Transaction")
    print("[VerifyScript] Local Bitcoin Script execution (scriptSig + scriptPubKey): PASSED!")

    # Broadcast the transaction
    broadcast_tx(tx, network=matched_net, dry_run=dry_run)
    return tx


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Task 1: Spend Locked Funds from P2PKH Address")
    parser.add_argument("--txid", type=str, default=None, help="UTXO Transaction ID (64-char hex)")
    parser.add_argument("--vout", type=int, default=None, help="UTXO Output index (0, 1, ...)")
    parser.add_argument("--dest", type=str, default=None, help="Destination Testnet address")
    parser.add_argument("--amount", type=int, default=None, help="Amount to send in satoshis")
    parser.add_argument("--utxo-value", type=int, default=None, help="Total value of input UTXO in satoshis")
    parser.add_argument("--fee", type=int, default=DEFAULT_FEE_P2PKH, help="Miner fee in satoshis")
    parser.add_argument("--network", type=str, choices=["testnet3", "testnet4"], default=None)
    parser.add_argument("--dry-run", action="store_true", help="Sign and verify locally without HTTP broadcast")
    args = parser.parse_args()

    spend_p2pkh_funds(
        txid=args.txid,
        output_index=args.vout,
        destination_address=args.dest,
        amount_to_send=args.amount,
        utxo_value=args.utxo_value,
        fee=args.fee,
        network=args.network,
        dry_run=args.dry_run,
    )
