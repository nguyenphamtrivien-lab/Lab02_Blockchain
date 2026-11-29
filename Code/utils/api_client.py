"""
Explorer REST API Client for Bitcoin Testnet (Testnet3 & Testnet4).
Provides UTXO discovery, balance checking, and transaction broadcasting (`broadcast_tx`).
"""
from __future__ import annotations

import requests
from bitcoin.core import CTransaction, b2x

from config import DEFAULT_TESTNET_GENERATION, EXPLORER_APIS


def fetch_utxos(address: str, network: str | None = None) -> tuple[list[dict], str]:
    """
    Fetch unspent transaction outputs (UTXOs) for a Bitcoin Testnet address.
    If `network` is None, automatically checks both Testnet3 and Testnet4 so the
    student can use whichever faucet has available funds.

    Returns:
        (utxos, matched_network)
        Each UTXO dict contains: {'txid': str, 'vout': int, 'value': int, 'status': dict}
    """
    networks_to_check = [network] if network else ["testnet3", "testnet4"]
    last_error = None

    for net in networks_to_check:
        endpoints = EXPLORER_APIS.get(net, [])
        for base_url in endpoints:
            url = f"{base_url}/address/{address}/utxo"
            try:
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    utxos = resp.json()
                    if isinstance(utxos, list) and len(utxos) > 0:
                        return utxos, net
            except requests.RequestException as exc:
                last_error = exc

    return [], (network or DEFAULT_TESTNET_GENERATION)


def broadcast_tx(tx: CTransaction | str, network: str | None = None, dry_run: bool = False) -> str | None:
    """
    Broadcast a signed Bitcoin transaction to the Bitcoin Testnet network.
    Matches the `broadcast_tx(tx)` signature required by Lab 02 Section 4.3 and 5.3.

    Args:
        tx: Signed `CTransaction` / `CMutableTransaction` object or raw hex string.
        network: 'testnet3', 'testnet4', or None (tries active network then fallback).
        dry_run: If True, only prints the raw serialized transaction hex without HTTP POST.

    Returns:
        Broadcasted transaction ID (txid) in big-endian hex if successful, else None.
    """
    if isinstance(tx, str):
        raw_tx_hex = tx.strip()
        txid_preview = "(raw hex provided)"
    else:
        raw_tx_hex = b2x(tx.serialize())
        txid_preview = b2x(tx.GetTxid()[::-1])

    print("\n" + "=" * 72)
    print("TRANSACTION SERIALIZATION & BROADCAST")
    print("=" * 72)
    print(f"Computed TXID : {txid_preview}")
    print(f"Size (bytes)  : {len(raw_tx_hex) // 2} bytes")
    print(f"Raw TX (Hex)  : {raw_tx_hex}")

    if dry_run:
        print("[Dry-Run Mode] Skipping network HTTP POST broadcast.")
        print("=" * 72)
        return txid_preview

    networks_to_try = [network] if network else [DEFAULT_TESTNET_GENERATION, "testnet4", "testnet3"]
    seen_nets = []
    for n in networks_to_try:
        if n not in seen_nets:
            seen_nets.append(n)

    errors = []
    for net in seen_nets:
        for base_url in EXPLORER_APIS.get(net, []):
            post_url = f"{base_url}/tx"
            try:
                print(f"Broadcasting to {net} via {post_url} ...")
                resp = requests.post(
                    post_url,
                    data=raw_tx_hex,
                    headers={"Content-Type": "text/plain"},
                    timeout=15,
                )
                if resp.status_code == 200:
                    txid = resp.text.strip()
                    explorer_base = base_url.replace("/api", "")
                    print(f"[SUCCESS] Transaction broadcasted on {net}!")
                    print(f"TXID          : {txid}")
                    print(f"Explorer URL  : {explorer_base}/tx/{txid}")
                    print("=" * 72)
                    return txid
                else:
                    err_msg = f"[{net} | {base_url}] HTTP {resp.status_code}: {resp.text.strip()}"
                    errors.append(err_msg)
            except requests.RequestException as exc:
                errors.append(f"[{net} | {base_url}] Network error: {exc}")

    print("\n[NOTICE] Could not broadcast transaction to live Testnet node:")
    for err in errors:
        print(f"  - {err}")
    print("Tip: Ensure the UTXO exists on Testnet, has not been spent yet, and has adequate miner fee.")
    print("You can also paste the Raw TX (Hex) above directly into:")
    print("  - https://mempool.space/testnet/tx/push")
    print("  - https://mempool.space/testnet4/tx/push")
    print("  - https://blockstream.info/testnet/tx/push")
    print("=" * 72)
    return None
