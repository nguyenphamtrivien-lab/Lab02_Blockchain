"""
All-in-One CLI Runner & Interactive Demo for Lab 02: Bitcoin's Scripting Language.

Allows running all Lab 02 steps from a single entry point:
  - Generate/View Task 1 P2PKH & Task 2 2-of-2 P2SH Multisig wallets
  - Run full end-to-end simulation (Lock & Spend P2PKH -> Lock & Spend 2-of-2 Multisig)
  - Check live Testnet3 / Testnet4 UTXO balances and broadcast real transactions
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import utils  # Applies OpenSSL 3.x patch and SelectParams('testnet')
from task1_p2pkh.create_p2pkh import generate_p2pkh_wallet
from task1_p2pkh.spend_p2pkh import spend_p2pkh_funds
from task2_multisig.create_multisig import generate_multisig_wallet
from task2_multisig.spend_multisig import spend_multisig_funds
from tests.test_script_execution import run_visual_stack_demo
from utils.api_client import fetch_utxos


def run_full_demo():
    """
    Execute the complete Lab 02 workflow:
      1. Ensure P2PKH Wallet (Task 1) and 2-of-2 Multisig Wallet (Task 2) exist.
      2. Check if live UTXOs are available on Testnet3/Testnet4.
      3. Demonstrate signed transaction construction and local Bitcoin Script verification
         for both Task 1 (P2PKH -> Multisig) and Task 2 (Multisig -> P2PKH).
      4. Run the 5-test unit verification suite.
    """
    print("=" * 76)
    print("STEP 1: TASK 1 - CREATE P2PKH SCRIPT & TESTNET ADDRESS")
    print("=" * 76)
    p2pkh_wallet = generate_p2pkh_wallet(force_new=False)

    print("\n" + "=" * 76)
    print("STEP 2: TASK 2 - CREATE 2-OF-2 MULTISIG REDEEM SCRIPT & P2SH ADDRESS")
    print("=" * 76)
    multisig_wallet = generate_multisig_wallet(force_new=False)

    print("\n" + "=" * 76)
    print("STEP 3: TASK 1 - SPEND LOCKED P2PKH FUNDS -> TO MULTISIG ADDRESS")
    print("=" * 76)
    utxos_t1, net_t1 = fetch_utxos(p2pkh_wallet["address"])
    if utxos_t1:
        tx1 = spend_p2pkh_funds(
            destination_address=multisig_wallet["address"],
            network=net_t1,
            dry_run=False,
        )
    else:
        print("[Offline Simulation Mode] No live faucet UTXO detected yet on Testnet.")
        print("Simulating funding UTXO (100,000 satoshis) to verify P2PKH unlocking script...")
        simulated_faucet_txid = "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b"
        tx1 = spend_p2pkh_funds(
            txid=simulated_faucet_txid,
            output_index=0,
            destination_address=multisig_wallet["address"],
            amount_to_send=99700,
            utxo_value=100000,
            dry_run=True,
        )

    print("\n" + "=" * 76)
    print("STEP 4: TASK 2 - SPEND LOCKED 2-OF-2 MULTISIG FUNDS -> BACK TO P2PKH")
    print("=" * 76)
    utxos_t2, net_t2 = fetch_utxos(multisig_wallet["address"])
    if utxos_t2:
        spend_multisig_funds(
            destination_address=p2pkh_wallet["address"],
            network=net_t2,
            dry_run=False,
        )
    else:
        from bitcoin.core import b2x
        chained_txid = b2x(tx1.GetTxid()[::-1]) if tx1 else ("b7" * 32)
        print(f"[Offline Simulation Mode] Spending output #0 from Task 1 TXID ({chained_txid})...")
        spend_multisig_funds(
            txid=chained_txid,
            output_index=0,
            destination_address=p2pkh_wallet["address"],
            amount_to_send=99250,
            utxo_value=99700,
            dry_run=True,
        )

    print("\n")
    run_visual_stack_demo()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lab 02 All-in-One CLI Runner")
    parser.add_argument(
        "--action",
        choices=["all", "init-wallets", "check-balance", "spend-p2pkh", "spend-multisig", "test"],
        default="all",
        help="Action to perform (default: all)",
    )
    args = parser.parse_args()

    if args.action == "all":
        run_full_demo()
    elif args.action == "init-wallets":
        generate_p2pkh_wallet(force_new=False)
        print()
        generate_multisig_wallet(force_new=False)
    elif args.action == "check-balance":
        p2pkh = generate_p2pkh_wallet(force_new=False)
        ms = generate_multisig_wallet(force_new=False)
        u1, n1 = fetch_utxos(p2pkh["address"])
        u2, n2 = fetch_utxos(ms["address"])
        print(f"\nP2PKH ({p2pkh['address']}) UTXOs on {n1}: {u1}")
        print(f"Multisig ({ms['address']}) UTXOs on {n2}: {u2}")
    elif args.action == "spend-p2pkh":
        spend_p2pkh_funds()
    elif args.action == "spend-multisig":
        spend_multisig_funds()
    elif args.action == "test":
        run_visual_stack_demo()
