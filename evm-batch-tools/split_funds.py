#!/usr/bin/env python3
"""
split_funds.py — split one wallet's native-token balance across N recipients.

Splits the spendable balance (balance minus gas reserve) into equal shares and
sends them one at a time, verifying every receipt (status 0x1) before moving on.

Config (environment):
  RPC_URL, CHAIN_ID   endpoint + chain
  MNEMONIC            sender seed phrase (env only — never commit it)
  RECIPIENTS          comma-separated EIP-55 addresses
"""
import json
import os
import subprocess
import time

from eth_account import Account

Account.enable_unaudited_hdwallet_features()

RPC = os.environ["RPC_URL"]
CHAIN = int(os.environ["CHAIN_ID"])
GAS_LIMIT = 100_000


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
        except Exception as e:
            print(f"rpc retry {method} attempt {attempt}: {e}", flush=True)
            if attempt == 5:
                raise
            time.sleep(3 * (attempt + 1))


def main():
    acct = Account.from_mnemonic(os.environ["MNEMONIC"])
    recipients = [a.strip() for a in os.environ["RECIPIENTS"].split(",") if a.strip()]
    block = rpc("eth_getBlockByNumber", ["latest", False])
    base = int(block["baseFeePerGas"], 16)
    price = base + base // 5
    bal = int(rpc("eth_getBalance", [acct.address, "latest"]), 16)
    nonce = int(rpc("eth_getTransactionCount", [acct.address, "latest"]), 16)
    reserve = GAS_LIMIT * price * len(recipients)
    share = (bal - reserve) // len(recipients)
    if share <= 0:
        raise SystemExit(f"balance {bal} too small to split after gas reserve {reserve}")
    print(f"sender {acct.address} balance {bal} -> {len(recipients)} x {share} wei")
    for i, to in enumerate(recipients):
        tx = {"to": to, "value": share, "gas": GAS_LIMIT, "gasPrice": price,
              "nonce": nonce + i, "chainId": CHAIN}
        signed = acct.sign_transaction(tx)
        txh = rpc("eth_sendRawTransaction", [signed.raw_transaction.hex()])
        receipt = None
        for _ in range(30):
            receipt = rpc("eth_getTransactionReceipt", [txh])
            if receipt:
                break
            time.sleep(2)
        ok = bool(receipt) and int(receipt["status"], 16) == 1
        print(f"{to}: {'OK ' if ok else 'FAIL'} {txh}", flush=True)
        if not ok:
            raise SystemExit("stopping split on failed receipt — verify chain state first")


if __name__ == "__main__":
    main()
