# EVM Batch Tools

Batch native-token operations across many wallets, written for day-to-day Web3 ops
(testnet farming, fund consolidation, airdrop prep) on EVM chains — used on BSC,
RH Chain (Arbitrum Orbit, chain id 4663) and the Elysium testnet (chain id 99801).

- `batch_send.py` — one fixed amount from N wallets → one target address.
- `split_funds.py` — one wallet's balance → equal shares to N recipients.

Both tools enforce the same transaction discipline:

1. Gas priced from the latest block's `baseFeePerGas` + 20% margin.
2. One transaction at a time; the next send waits for the previous receipt.
3. Success = receipt status `0x1`, never just a returned hash.
4. RPC failures retry with backoff instead of crashing the batch.
5. Secrets come from the environment / local files only. **Never commit a wallets file.**

## Setup

```bash
pip install eth-account
cp .env.example .env   # fill in your own values, keep .env out of git
```

## Notes

- Orbit/Nitro chains can reject a bare 21 000 gas limit for plain transfers;
  these tools use 100 000 (the unused part is refunded).
- Addresses must be EIP-55 checksummed on RH Chain.
