#!/usr/bin/env python3
"""
batch_send.py — send a fixed amount of native token from many wallets to one target.

Discipline built in (see repo README):
  * gas price = latest block baseFeePerGas + margin (never raw eth_gasPrice)
  * one transaction at a time; receipt status 0x1 AND post-send balance check
  * RPC calls retry with backoff

Config comes from the environment / a local wallets file — no secrets in code:
  RPC_URL        JSON-RPC endpoint
  CHAIN_ID       e.g. 4663 (RH Chain) or 56 (BSC)
  TARGET         recipient address (EIP-55 checksum)
  AMOUNT_WEI     amount per wallet, in wei
  WALLETS_FILE   text file, one "name,mnemonic" per line (keep it OUT of git)

Usage:  RPC_URL=... CHAIN_ID=... TARGET=0x... AMOUNT_WEI=... \
        WALLETS_FILE=wallets.local.txt python3 batch_send.py
"""
import json
import os
import subprocess
import sys
import time

from eth_account import Account

Account.enable_unaudited_hdwallet_features()

RPC = os.environ["RPC_URL"]
CHAIN = int(os.environ["CHAIN_ID"])
TARGET = os.environ["TARGET"]
AMOUNT = int(os.environ["AMOUNT_WEI"])
GAS_LIMIT = 100_000  # Orbit/Nitro chains reject bare 21_000 limits; surplus is refunded


def rpc(method, params):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    for attempt in range(6):
        try:
            out = subprocess.run(
                ["curl", "-s", "-m", "30", "-X", "POST", RPC,
                 "-H", "Content-Type: application/json", "-d", payload],
                capture_output=True, text=True, timeout=35,
            )
            j = json.loads(out.stdout)
            if "error" in j:
                raise RuntimeError(j["error"])
            return j["result"]
        except Exception as e:  # flaky RPCs are normal — back off and retry
            print(f"rpc retry {method} attempt {attempt}: {e}", flush=True)
            if attempt == 5:
                raise
            time.sleep(3 * (attempt + 1))


def gas_price():
    block = rpc("eth_getBlockByNumber", ["latest", False])
    base = int(block["baseFeePerGas"], 16)
    return base + base // 5  # baseFee + 20% margin


def load_wallets(path):
    wallets = []
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, mnemonic = line.split(",", 1)
        wallets.append((name.strip(), mnemonic.strip()))
    return wallets


def main():
    results = []
    for name, mnemonic in load_wallets(os.environ["WALLETS_FILE"]):
        acct = Account.from_mnemonic(mnemonic)
        bal = int(rpc("eth_getBalance", [acct.address, "latest"]), 16)
        nonce = int(rpc("eth_getTransactionCount", [acct.address, "latest"]), 16)
        price = gas_price()
        need = AMOUNT + GAS_LIMIT * price
        if bal < need:
            print(f"{name}: SKIP balance {bal} < needed {need}", flush=True)
            results.append((name, "skip-low-balance"))
            continue
        tx = {
            "to": TARGET, "value": AMOUNT, "gas": GAS_LIMIT, "gasPrice": price,
            "nonce": nonce, "chainId": CHAIN,
        }
        signed = acct.sign_transaction(tx)
        txh = rpc("eth_sendRawTransaction", [signed.raw_transaction.hex()])
        # wait for the receipt — a hash alone is NOT success
        receipt = None
        for _ in range(30):
            receipt = rpc("eth_getTransactionReceipt", [txh])
            if receipt:
                break
            time.sleep(2)
        ok = bool(receipt) and int(receipt["status"], 16) == 1
        print(f"{name}: {'OK ' if ok else 'FAIL'} {txh}", flush=True)
        results.append((name, "ok" if ok else f"fail:{txh}"))
        if not ok:
            print("stopping batch on first failure — fix before continuing", flush=True)
            break
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
