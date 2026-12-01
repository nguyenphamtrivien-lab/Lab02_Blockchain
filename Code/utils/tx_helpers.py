"""
Core Transaction & Bitcoin Script Helper Functions for Lab 02.

Implements the exact functions specified in Lab 02 Sections 4.3 & 5.3:
  - create_txin(txid, output_index)
  - create_txout(amount_to_send, destination_address)
  - create_signed_transaction(txins, txouts, private_keys, redeem_script=None)
  - verify_transaction_script(tx, prev_script_pub_key, input_index=0)
"""
from __future__ import annotations

import utils  # Ensures OpenSSL patch and SelectParams('testnet') are active
from bitcoin.core import (
    CMutableTransaction,
    CMutableTxIn,
    CMutableTxOut,
    COutPoint,
    CTransaction,
    Hash160,
    b2x,
    lx,
)
from bitcoin.core.script import (
    OP_0,
    OP_2,
    OP_CHECKMULTISIG,
    OP_CHECKSIG,
    OP_DUP,
    OP_EQUAL,
    OP_EQUALVERIFY,
    OP_HASH160,
    CScript,
    SIGHASH_ALL,
    SignatureHash,
)
from bitcoin.core.scripteval import SCRIPT_VERIFY_P2SH, VerifyScript
from bitcoin.wallet import CBitcoinAddress, CBitcoinSecret, P2PKHBitcoinAddress, P2SHBitcoinAddress


def create_txin(txid: str, output_index: int) -> CMutableTxIn:
    """
    Create a mutable transaction input referencing a previous UTXO.

    Args:
        txid: 64-character hexadecimal transaction ID (big-endian as shown in block explorers).
        output_index: Zero-based index (vout) of the output in the referenced transaction.

    Returns:
        CMutableTxIn instance with COutPoint(lx(txid), output_index).
    """
    clean_txid = txid.strip()
    if len(clean_txid) != 64:
        raise ValueError(f"Invalid txid length ({len(clean_txid)} chars). Expected 64-character hex string.")
    return CMutableTxIn(COutPoint(lx(clean_txid), int(output_index)))


def create_txout(amount_to_send: int, destination_address: str | CBitcoinAddress) -> CMutableTxOut:
    """
    Create a mutable transaction output locking `amount_to_send` satoshis to `destination_address`.

    Args:
        amount_to_send: Amount in satoshis (1 BTC = 100,000,000 satoshis).
        destination_address: Recipient's Bitcoin address (string or CBitcoinAddress object).

    Returns:
        CMutableTxOut instance containing the amount and destination scriptPubKey.
    """
    amt = int(amount_to_send)
    if amt <= 0:
        raise ValueError(f"amount_to_send must be positive (got {amt} satoshis).")

    if not isinstance(destination_address, CBitcoinAddress):
        destination_address = CBitcoinAddress(str(destination_address).strip())

    script_pubkey = destination_address.to_scriptPubKey()
    return CMutableTxOut(amt, script_pubkey)


def create_signed_transaction(
    txins: list[CMutableTxIn],
    txouts: list[CMutableTxOut],
    private_keys: list[CBitcoinSecret],
    redeem_script: CScript | None = None,
    verify_locally: bool = True,
) -> CMutableTransaction:
    """
    Construct and sign a Bitcoin transaction for either:
      1. Task 1 — P2PKH (when `redeem_script` is None):
         `create_signed_transaction([txin], [txout], [private_key])`
         Produces scriptSig: `<sig> <pubKey>`
          against scriptPubKey: `OP_DUP OP_HASH160 <pubKeyHash> OP_EQUALVERIFY OP_CHECKSIG`

      2. Task 2 — 2-of-2 P2SH Multisig (when `redeem_script` is provided):
         `create_signed_transaction([txin], [txout], [private_key1, private_key2], redeem_script)`
         Produces scriptSig: `OP_0 <sig1> <sig2> <redeem_script>`
         against scriptPubKey: `OP_HASH160 <scriptHash> OP_EQUAL`

    Note on OP_CHECKMULTISIG:
        Due to the historical off-by-one bug in Bitcoin Core's OP_CHECKMULTISIG implementation,
        one extra unused value is popped from the stack. Consensus rules require prefixing
        the signatures with `OP_0` (an empty byte array).
    """
    tx = CMutableTransaction(txins, txouts)

    if redeem_script is None:
        # ------------------------------------------------------------------
        # Task 1: Pay-to-Public-Key-Hash (P2PKH)
        # ------------------------------------------------------------------
        if not private_keys:
            raise ValueError("At least one private key is required to sign a P2PKH transaction.")

        for idx, txin in enumerate(tx.vin):
            priv_key = private_keys[min(idx, len(private_keys) - 1)]
            pub_key = priv_key.pub
            source_address = P2PKHBitcoinAddress.from_pubkey(pub_key)
            prev_script_pubkey = source_address.to_scriptPubKey()

            # Compute the SIGHASH_ALL digest over the source P2PKH scriptPubKey
            sighash = SignatureHash(prev_script_pubkey, tx, idx, SIGHASH_ALL)

            # Sign the digest and append the 1-byte hash type flag (SIGHASH_ALL = 0x01)
            signature = priv_key.sign(sighash) + bytes([SIGHASH_ALL])

            # Construct unlocking script (scriptSig): <sig> <pubKey>
            txin.scriptSig = CScript([signature, pub_key])

            if verify_locally:
                verify_transaction_script(tx, prev_script_pubkey, idx)
    else:
        # ------------------------------------------------------------------
        # Task 2: Pay-to-Script-Hash (P2SH) 2-of-2 Multisignature
        # ------------------------------------------------------------------
        if len(private_keys) < 2:
            raise ValueError("2-of-2 Multisig requires 2 private keys.")

        p2sh_address = P2SHBitcoinAddress.from_redeemScript(redeem_script)
        prev_script_pubkey = p2sh_address.to_scriptPubKey()

        for idx, txin in enumerate(tx.vin):
            # For P2SH inputs, SignatureHash is calculated using the inner redeem_script!
            sighash = SignatureHash(redeem_script, tx, idx, SIGHASH_ALL)

            # Sign with each private key in the exact order their public keys appear in redeem_script
            signatures = [
                priv_key.sign(sighash) + bytes([SIGHASH_ALL])
                for priv_key in private_keys
            ]

            # Construct unlocking script (scriptSig): OP_0 <sig1> <sig2> <serialized_redeem_script>
            txin.scriptSig = CScript([OP_0, *signatures, redeem_script])

            if verify_locally:
                verify_transaction_script(tx, prev_script_pubkey, idx)

    return tx


def verify_transaction_script(
    tx: CTransaction,
    prev_script_pub_key: CScript,
    input_index: int = 0,
) -> None:
    """Verify an input's scriptSig against the referenced UTXO scriptPubKey using VerifyScript."""
    VerifyScript(
        tx.vin[input_index].scriptSig,
        prev_script_pub_key,
        tx,
        input_index,
        (SCRIPT_VERIFY_P2SH,),
    )


def build_p2pkh_locking_script(public_key: bytes) -> CScript:
    """Explicitly build a P2PKH locking script (scriptPubKey) using Bitcoin Script opcodes."""
    pubkey_hash = Hash160(public_key)
    return CScript([OP_DUP, OP_HASH160, pubkey_hash, OP_EQUALVERIFY, OP_CHECKSIG])


def build_2of2_multisig_redeem_script(public_key1: bytes, public_key2: bytes) -> CScript:
    """Explicitly build a 2-of-2 multisig redeemScript: OP_2 <pubKey1> <pubKey2> OP_2 OP_CHECKMULTISIG."""
    return CScript([OP_2, public_key1, public_key2, OP_2, OP_CHECKMULTISIG])


def describe_transaction(tx: CTransaction, label: str = "Signed Transaction") -> None:
    """Print a detailed human-readable breakdown of the transaction inputs, outputs, and scripts."""
    txid_hex = b2x(tx.GetTxid()[::-1])
    raw_hex = b2x(tx.serialize())
    print("\n" + "-" * 72)
    print(f"{label}")
    print("-" * 72)
    print(f"TXID              : {txid_hex}")
    print(f"Total Size        : {len(raw_hex) // 2} bytes")
    print(f"Inputs Count      : {len(tx.vin)}")
    for i, vin in enumerate(tx.vin):
        prev_txid = b2x(vin.prevout.hash[::-1])
        print(f"  [Input #{i}] Prev UTXO : {prev_txid}:{vin.prevout.n}")
        print(f"             scriptSig : {b2x(bytes(vin.scriptSig))[:80]}... ({len(vin.scriptSig)} bytes)")
    print(f"Outputs Count     : {len(tx.vout)}")
    for j, vout in enumerate(tx.vout):
        addr_str = str(CBitcoinAddress.from_scriptPubKey(vout.scriptPubKey))
        print(f"  [Output #{j}] Value    : {vout.nValue} satoshis -> Address: {addr_str}")
        print(f"              scriptPubKey: {b2x(bytes(vout.scriptPubKey))}")
    print("-" * 72)
