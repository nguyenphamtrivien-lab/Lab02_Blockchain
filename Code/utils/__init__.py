"""
Utility package for Lab 02: Bitcoin Script & Transactions.
Automatically applies the OpenSSL 3.x compatibility patch and selects Bitcoin Testnet parameters.
"""
from .compat_patch import apply_openssl_patch

apply_openssl_patch()

import bitcoin
from config import BITCOIN_NETWORK_PARAM

# Select Bitcoin Testnet parameters globally ('m'/'n' for P2PKH, '2' for P2SH)
bitcoin.SelectParams(BITCOIN_NETWORK_PARAM)
