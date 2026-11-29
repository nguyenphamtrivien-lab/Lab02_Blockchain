"""
Global configuration for Lab 02: Understanding Bitcoin's Scripting Language.
Supports both Bitcoin Testnet3 and Testnet4 seamlessly.
"""
import os

# Base directory of the Code folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WALLETS_DIR = os.path.join(BASE_DIR, "wallets")

# Ensure wallets directory exists
os.makedirs(WALLETS_DIR, exist_ok=True)

P2PKH_WALLET_FILE = os.path.join(WALLETS_DIR, "p2pkh_wallet.json")
MULTISIG_WALLET_FILE = os.path.join(WALLETS_DIR, "multisig_wallet.json")

# Bitcoin network parameter for python-bitcoinlib ('testnet' covers both testnet3 & testnet4 address prefixes)
BITCOIN_NETWORK_PARAM = "testnet"

# Active explorer network ('testnet3' or 'testnet4')
DEFAULT_TESTNET_GENERATION = os.environ.get("BTC_TESTNET_GEN", "testnet3")

# Block explorer REST API endpoints (Esplora-compatible endpoints for UTXO lookup & TX broadcast)
EXPLORER_APIS = {
    "testnet3": [
        "https://mempool.space/testnet/api",
        "https://blockstream.info/testnet/api",
    ],
    "testnet4": [
        "https://mempool.space/testnet4/api",
    ],
}

# Transaction fee and dust parameters (in satoshis)
DEFAULT_FEE_P2PKH = 300       # ~192 vB * ~1.5 sat/vB
DEFAULT_FEE_MULTISIG = 450    # ~295 vB * ~1.5 sat/vB
DUST_THRESHOLD = 546          # Minimum non-dust output value in satoshis
