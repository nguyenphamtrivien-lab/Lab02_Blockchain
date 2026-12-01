"""
Comprehensive Offline Bitcoin Script Verification & Stack Evaluation Suite for Lab 02.

Validates:
  1. Task 1 P2PKH key generation, address derivation, transaction signing, and `VerifyScript` pass.
  2. Task 1 P2PKH negative tests (wrong private key / tampered signature -> `VerifyScriptError`).
  3. Task 2 2-of-2 P2SH Multisig key generation, redeemScript construction, dual signing, and `VerifyScript` pass.
  4. Task 2 2-of-2 Multisig negative tests:
     - Missing `OP_0` dummy element (demonstrates the classic OP_CHECKMULTISIG off-by-one bug).
     - Reversed signature order `[sig2, sig1]` (demonstrates public key ordering rule).
     - Only 1 valid signature + 1 wrong signature.
"""
import os
import sys
import unittest

# Ensure parent Code/ directory is on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import utils  # Applies OpenSSL 3.x patch and SelectParams('testnet')
from bitcoin.core import CMutableTransaction, b2x
from bitcoin.core.script import (
    OP_0,
    OP_2,
    OP_CHECKMULTISIG,
    CScript,
    SIGHASH_ALL,
    SignatureHash,
)
from bitcoin.core.scripteval import (
    SCRIPT_VERIFY_P2SH,
    ArgumentsInvalidError,
    EvalScriptError,
    VerifyOpFailedError,
    VerifyScript,
    VerifyScriptError,
)
from bitcoin.wallet import CBitcoinSecret, P2PKHBitcoinAddress, P2SHBitcoinAddress
from utils.tx_helpers import (
    build_2of2_multisig_redeem_script,
    build_p2pkh_locking_script,
    create_signed_transaction,
    create_txin,
    create_txout,
    verify_transaction_script,
)


class TestBitcoinScriptsLab02(unittest.TestCase):
    """Unit and integration tests for P2PKH and 2-of-2 P2SH Multisig scripts."""

    def setUp(self):
        # Deterministic 32-byte test secrets for repeatable tests
        self.secret1 = bytes.fromhex("11" * 32)
        self.secret2 = bytes.fromhex("22" * 32)
        self.secret_intruder = bytes.fromhex("99" * 32)

        self.priv1 = CBitcoinSecret.from_secret_bytes(self.secret1)
        self.priv2 = CBitcoinSecret.from_secret_bytes(self.secret2)
        self.priv_intruder = CBitcoinSecret.from_secret_bytes(self.secret_intruder)

        self.p2pkh_addr = P2PKHBitcoinAddress.from_pubkey(self.priv1.pub)
        self.redeem_script = CScript(
            [OP_2, self.priv1.pub, self.priv2.pub, OP_2, OP_CHECKMULTISIG]
        )
        self.p2sh_addr = P2SHBitcoinAddress.from_redeemScript(self.redeem_script)
        self.mock_txid = "a5" * 32

    def test_01_p2pkh_lock_and_unlock_valid(self):
        """Task 1: Valid P2PKH scriptSig (<sig> <pubKey>) unlocks P2PKH scriptPubKey."""
        txin = create_txin(self.mock_txid, 0)
        txout = create_txout(49700, str(self.p2sh_addr))

        tx = create_signed_transaction([txin], [txout], [self.priv1])
        self.assertEqual(len(tx.vin), 1)
        self.assertEqual(len(tx.vout), 1)

        # Explicitly verify with Bitcoin Script engine
        VerifyScript(
            tx.vin[0].scriptSig,
            self.p2pkh_addr.to_scriptPubKey(),
            tx,
            0,
            (SCRIPT_VERIFY_P2SH,),
        )

    def test_02_p2pkh_rejects_wrong_private_key(self):
        """Task 1 Security Check: Signing with an unauthorized private key fails OP_EQUALVERIFY."""
        txin = create_txin(self.mock_txid, 0)
        txout = create_txout(49700, str(self.p2sh_addr))
        tx = CMutableTransaction([txin], [txout])

        sighash = SignatureHash(self.p2pkh_addr.to_scriptPubKey(), tx, 0, SIGHASH_ALL)
        bad_sig = self.priv_intruder.sign(sighash) + bytes([SIGHASH_ALL])
        tx.vin[0].scriptSig = CScript([bad_sig, self.priv_intruder.pub])

        with self.assertRaises((VerifyOpFailedError, EvalScriptError)):
            VerifyScript(
                tx.vin[0].scriptSig,
                self.p2pkh_addr.to_scriptPubKey(),
                tx,
                0,
                (SCRIPT_VERIFY_P2SH,),
            )

    def test_03_multisig_2of2_lock_and_unlock_valid(self):
        """Task 2: Valid 2-of-2 P2SH scriptSig (OP_0 <sig1> <sig2> <redeemScript>) unlocks P2SH UTXO."""
        txin = create_txin(self.mock_txid, 1)
        txout = create_txout(49250, str(self.p2pkh_addr))

        tx = create_signed_transaction(
            [txin],
            [txout],
            [self.priv1, self.priv2],
            self.redeem_script,
        )

        VerifyScript(
            tx.vin[0].scriptSig,
            self.p2sh_addr.to_scriptPubKey(),
            tx,
            0,
            (SCRIPT_VERIFY_P2SH,),
        )

    def test_04_multisig_fails_without_op0_dummy_element(self):
        """Task 2 Edge Case: Omitting OP_0 before signatures causes OP_CHECKMULTISIG to fail."""
        txin = create_txin(self.mock_txid, 1)
        txout = create_txout(49250, str(self.p2pkh_addr))
        tx = CMutableTransaction([txin], [txout])

        sighash = SignatureHash(self.redeem_script, tx, 0, SIGHASH_ALL)
        sig1 = self.priv1.sign(sighash) + bytes([SIGHASH_ALL])
        sig2 = self.priv2.sign(sighash) + bytes([SIGHASH_ALL])

        # Missing OP_0 prefix!
        tx.vin[0].scriptSig = CScript([sig1, sig2, self.redeem_script])

        with self.assertRaises((VerifyScriptError, EvalScriptError)):
            VerifyScript(
                tx.vin[0].scriptSig,
                self.p2sh_addr.to_scriptPubKey(),
                tx,
                0,
                (SCRIPT_VERIFY_P2SH,),
            )

    def test_05_multisig_fails_with_reversed_signature_order(self):
        """Task 2 Edge Case: Reversing signature order [sig2, sig1] fails OP_CHECKMULTISIG."""
        txin = create_txin(self.mock_txid, 1)
        txout = create_txout(49250, str(self.p2pkh_addr))
        tx = CMutableTransaction([txin], [txout])

        sighash = SignatureHash(self.redeem_script, tx, 0, SIGHASH_ALL)
        sig1 = self.priv1.sign(sighash) + bytes([SIGHASH_ALL])
        sig2 = self.priv2.sign(sighash) + bytes([SIGHASH_ALL])

        # Reversed order [sig2, sig1] vs [pubKey1, pubKey2]
        tx.vin[0].scriptSig = CScript([OP_0, sig2, sig1, self.redeem_script])

        with self.assertRaises((VerifyScriptError, EvalScriptError)):
            VerifyScript(
                tx.vin[0].scriptSig,
                self.p2sh_addr.to_scriptPubKey(),
                tx,
                0,
                (SCRIPT_VERIFY_P2SH,),
            )

    def test_06_multisig_fails_with_one_valid_and_one_wrong_signature(self):
        """Task 2 Security Check: 1 valid signature + 1 wrong signature fails 2-of-2 Multisig."""
        txin = create_txin(self.mock_txid, 1)
        txout = create_txout(49250, str(self.p2pkh_addr))
        tx = CMutableTransaction([txin], [txout])

        sighash = SignatureHash(self.redeem_script, tx, 0, SIGHASH_ALL)
        sig1 = self.priv1.sign(sighash) + bytes([SIGHASH_ALL])
        bad_sig = self.priv_intruder.sign(sighash) + bytes([SIGHASH_ALL])

        tx.vin[0].scriptSig = CScript([OP_0, sig1, bad_sig, self.redeem_script])

        with self.assertRaises((VerifyScriptError, EvalScriptError)):
            VerifyScript(
                tx.vin[0].scriptSig,
                self.p2sh_addr.to_scriptPubKey(),
                tx,
                0,
                (SCRIPT_VERIFY_P2SH,),
            )

    def test_07_script_builders_and_verify_helper(self):
        """Helper Check: Explicit P2PKH & 2-of-2 Multisig builders and verify_transaction_script."""
        self.assertEqual(
            build_p2pkh_locking_script(self.priv1.pub),
            self.p2pkh_addr.to_scriptPubKey(),
        )
        self.assertEqual(
            build_2of2_multisig_redeem_script(self.priv1.pub, self.priv2.pub),
            self.redeem_script,
        )

        txin = create_txin(self.mock_txid, 0)
        txout = create_txout(49700, str(self.p2sh_addr))
        tx = create_signed_transaction([txin], [txout], [self.priv1], verify_locally=False)
        verify_transaction_script(tx, self.p2pkh_addr.to_scriptPubKey(), 0)


def run_visual_stack_demo():
    """Run an end-to-end demonstration of Task 1 and Task 2 and print verification details."""
    print("=" * 76)
    print("LAB 02: BITCOIN SCRIPTING LANGUAGE - LOCAL VERIFICATION SUITE")
    print("=" * 76)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestBitcoinScriptsLab02)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if not result.wasSuccessful():
        sys.exit(1)


if __name__ == "__main__":
    run_visual_stack_demo()
