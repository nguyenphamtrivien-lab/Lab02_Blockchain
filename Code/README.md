# Lab 02: Understanding Bitcoin’s Scripting Language (P2PKH & 2-of-2 P2SH Multisig)

Hệ thống hiện thực hoàn chỉnh các yêu cầu của **Lab 02** sử dụng ngôn ngữ Python và thư viện `python-bitcoinlib` trên mạng **Bitcoin Testnet (`Testnet3` & `Testnet4`)**. Hệ thống cho phép khởi tạo khóa mật mã đường cong elliptic `secp256k1`, xây dựng kịch bản khóa quỹ (`scriptPubKey`) và kịch bản mở khóa (`scriptSig`) cho hai mô hình giao dịch chuẩn: **Pay-to-Public-Key-Hash (P2PKH)** ở Task 1 và **Pay-to-Script-Hash (P2SH) 2-of-2 Multisignature** ở Task 2, tích hợp trình thông dịch máy ảo ngăn xếp Bitcoin Script cục bộ (`VerifyScript` với cờ đồng thuận `SCRIPT_VERIFY_P2SH`) và tự động tương tác với Block Explorer REST API (`Mempool.space` / `Blockstream.info`).

---

## Cài đặt

Yêu cầu Python 3.11 trở lên (hỗ trợ hoàn toàn Python 3.11 – 3.14 trên Windows, Linux và macOS).

```bash
cd Code
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## Chạy toàn bộ quy trình & kiểm thử (một entry point duy nhất)

Tại thư mục `Code/`, chạy lệnh:

```bash
python run_lab02_cli.py            # Khởi tạo ví + nối chuỗi giao dịch Task 1 -> Task 2 + chạy 5 unit tests
python run_lab02_cli.py --action test           # Chỉ chạy bộ 5 bài kiểm thử máy ảo VerifyScript
python run_lab02_cli.py --action check-balance  # Truy vấn số dư UTXO thực tế trên Testnet3 & Testnet4
```

`run_lab02_cli.py` thực hiện tuần tự 4 bước và trả mã thoát `0` khi tất cả đều đạt:
1. Tạo (hoặc nạp lại) ví **P2PKH** (Task 1) tại `wallets/p2pkh_wallet.json`.
2. Tạo (hoặc nạp lại) ví **2-of-2 P2SH Multisig** (Task 2) kèm `redeemScript` tại `wallets/multisig_wallet.json`.
3. Kiểm tra UTXO thực tế trên mạng Testnet; thực hiện tạo giao dịch, ký số ECDSA (`SIGHASH_ALL`), kiểm chứng thực thi Opcode trên Stack bằng `VerifyScript` cho cả Task 1 (`P2PKH -> P2SH Multisig`) và Task 2 (`P2SH 2-of-2 Multisig -> P2PKH`).
4. Chạy bộ 7 Unit Tests trong `tests/test_script_execution.py` kiểm chứng cả luồng hợp lệ lẫn các kịch bản lỗi/tấn công.

---

## Chạy từng kịch bản (Task 1 & Task 2)

### 1. Task 1 — Pay-to-Public-Key-Hash (P2PKH)
```bash
# Bước 1.1: Sinh khóa bí mật, khóa công khai và địa chỉ P2PKH Testnet
python task1_p2pkh/create_p2pkh.py

# Bước 1.2: Mở khóa và chi tiêu UTXO từ địa chỉ P2PKH (tự động lấy UTXO từ API hoặc truyền thủ công)
python task1_p2pkh/spend_p2pkh.py
python task1_p2pkh/spend_p2pkh.py --txid <64_HEX_TXID> --vout 0 --amount 50000 --dest <DEST_ADDRESS>
```

### 2. Task 2 — 2-of-2 Multisignature (P2SH)
```bash
# Bước 2.1: Sinh 2 cặp khóa, tạo 2-of-2 redeemScript và địa chỉ P2SH Testnet
python task2_multisig/create_multisig.py

# Hoặc tạo địa chỉ 2-of-2 Multisig từ 2 khóa công khai được giảng viên cung cấp sẵn (Mục 5.2):
python task2_multisig/create_multisig.py --pubkey1 <HEX_PUBKEY_1> --pubkey2 <HEX_PUBKEY_2>

# Bước 2.2: Đồng ký bằng cả 2 khóa bí mật (OP_0 <sig1> <sig2> <redeemScript>) và chi tiêu P2SH UTXO
python task2_multisig/spend_multisig.py
python task2_multisig/spend_multisig.py --txid <64_HEX_TXID> --vout 0 --amount 49000 --dest <DEST_ADDRESS>
```

> **Danh sách Bitcoin Testnet Faucet để nạp coin thử nghiệm:**
> - **Testnet4 Faucet**: https://mempool.space/testnet4/faucet hoặc https://faucet.testnet4.dev/
> - **Testnet3 Faucet**: https://coinfaucet.eu/en/btc-testnet/ hoặc https://bitcoinfaucet.uo1.net/

---

## Kịch bản kiểm thử máy ảo Bitcoin Script (`tests/test_script_execution.py`)

| Mã Test | Mô tả kịch bản kiểm thử | Cờ / Opcode kiểm tra | Kết quả kiểm tra |
| --- | --- | --- | --- |
| `test_01` | Khóa và mở khóa P2PKH hợp lệ (`<sig> <pubKey>`) | `OP_DUP`, `OP_HASH160`, `OP_EQUALVERIFY`, `OP_CHECKSIG` | `OK (PASSED)` |
| `test_02` | Ký mở khóa P2PKH bằng khóa bí mật của kẻ tấn công (`intruder`) | `OP_EQUALVERIFY` phát hiện băm khóa công khai không khớp | `OK (VerifyOpFailedError)` |
| `test_03` | Khóa và mở khóa 2-of-2 P2SH Multisig hợp lệ (`OP_0 <sig1> <sig2> <redeemScript>`) | `SCRIPT_VERIFY_P2SH`, `OP_2`, `OP_CHECKMULTISIG` | `OK (PASSED)` |
| `test_04` | Bỏ phần tử giả `OP_0` ở đầu `scriptSig` khi mở khóa 2-of-2 Multisig | Kiểm chứng lỗi off-by-one lịch sử của `OP_CHECKMULTISIG` | `OK (ArgumentsInvalidError: missing dummy value)` |
| `test_05` | Đảo ngược thứ tự 2 chữ ký `[OP_0, sig2, sig1, redeemScript]` | Kiểm chứng quy tắc đối chiếu tuần tự chữ ký theo thứ tự `pubKey` | `OK (VerifyScriptError)` |
| `test_06` | Ký 2-of-2 Multisig với 1 chữ ký đúng + 1 chữ ký sai (`[OP_0, sig1, bad_sig, redeemScript]`) | `OP_CHECKMULTISIG` từ chối vì không đủ 2 chữ ký hợp lệ | `OK (VerifyScriptError)` |
| `test_07` | Kiểm tra hàm dựng script tường minh & hàm `verify_transaction_script` | `build_p2pkh_locking_script`, `build_2of2_multisig_redeem_script`, `VerifyScript` | `OK (PASSED)` |

---

## Cấu trúc dự án

```text
Lab02_23120182_23120107_23120307/
├── Report.pdf                        báo cáo kỹ thuật (11 trang, 12pt, không chèn source code)
└── Code/
    ├── README.md                     hướng dẫn cài đặt, chạy thực nghiệm & kiểm thử
    ├── requirements.txt              thư viện cần thiết (python-bitcoinlib, requests)
    ├── config.py                     tham số mạng Testnet3/Testnet4, API endpoints, phí & dust
    ├── run_lab02_cli.py              entry point duy nhất điều phối toàn bộ quy trình Lab 02
    ├── utils/
    │   ├── __init__.py               nạp bản vá OpenSSL 3.x & chọn mạng SelectParams('testnet')
    │   ├── compat_patch.py           tự động định vị libcrypto DLL & RIPEMD-160 thuần Python
    │   ├── tx_helpers.py             create_txin, create_txout, create_signed_transaction & VerifyScript
    │   └── api_client.py             truy vấn UTXO (fetch_utxos) & phát tán giao dịch (broadcast_tx)
    ├── task1_p2pkh/
    │   ├── create_p2pkh.py           Task 1.1: sinh khóa bí mật, khóa công khai & địa chỉ P2PKH
    │   └── spend_p2pkh.py            Task 1.2: mở khóa & chi tiêu UTXO từ địa chỉ P2PKH
    ├── task2_multisig/
    │   ├── create_multisig.py        Task 2.1: tạo redeemScript 2-of-2 & địa chỉ P2SH Multisig
    │   └── spend_multisig.py         Task 2.2: đồng ký 2 khóa bí mật, mở khóa & chi tiêu P2SH
    ├── wallets/
    │   ├── p2pkh_wallet.json         lưu trữ bền vững khóa và địa chỉ P2PKH Testnet
    │   └── multisig_wallet.json      lưu trữ 2 khóa, redeemScript và địa chỉ P2SH 2-of-2
    └── tests/
        └── test_script_execution.py  (7 test) kiểm thử máy ảo ngăn xếp Bitcoin Script
```

---

## Các quyết định thiết kế chính

- **Chuẩn hóa bốn hàm giao dịch theo đề bài:** Hiện thực đầy đủ `create_txin(txid, output_index)`, `create_txout(amount_to_send, destination_address)`, `create_signed_transaction(txins, txouts, private_keys, redeem_script=None)` và `broadcast_tx(tx)` đúng theo chữ ký hàm ở Mục 4.3 và 5.3 của đề.
- **Nối chuỗi giao dịch (Transaction Chaining):** Giao dịch chi tiêu P2PKH ở Task 1 mặc định chuyển quỹ sang địa chỉ 2-of-2 P2SH Multisig của Task 2, sau đó Task 2 chi tiêu quay về P2PKH. Nhờ vậy chỉ cần xin Faucet 1 lần duy nhất để hoàn tất cả hai Task trên mạng thực tế.
- **Xử lý lỗi lấy dư phần tử của `OP_CHECKMULTISIG` và quy tắc thế `SIGHASH` trong P2SH:** Khi ký đầu vào P2SH, `SignatureHash` được tính trên phần thân `redeem_script` với cờ `SIGHASH_ALL`, và `scriptSig` luôn được chèn `OP_0` ở đầu (`CScript([OP_0, sig1, sig2, redeem_script])`).
- **Tương thích đa nền tảng với OpenSSL 3.x (`compat_patch.py`):** Tự động định vị thư viện động `libcrypto-3*.dll` trên các bản phân phối Python 3.12+ / 3.14 hiện đại và cung cấp bộ băm `RIPEMD-160` thuần Python dự phòng khi OpenSSL legacy provider bị tắt.
- **Kiểm chứng cục bộ và bảo vệ tiền thừa (`Change Output` & `Dust Threshold`):** Mọi giao dịch đều được kiểm chứng qua `VerifyScript(..., (SCRIPT_VERIFY_P2SH,))` trước khi broadcast và tự động tạo đầu ra tiền thừa (change output) nếu phần chênh lệch vượt ngưỡng dust (`546 satoshis`).
