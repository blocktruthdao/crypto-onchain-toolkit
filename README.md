# Crypto On-Chain Toolkit

Hands-on Web3 operations toolkit built and used in production by **lugas** — multi-wallet
management, batch transfers, and game-agent strategy on EVM chains (BSC, Arbitrum Orbit /
RH Chain, Elysium testnet).

Everything here was written to solve real operational problems: moving funds across
100+ wallets without losing a single transaction, surviving flaky RPC endpoints, and
running an autonomous card-battling agent on a ranked ladder.

## Projects

| Folder | What it does |
| --- | --- |
| [`evm-batch-tools/`](evm-batch-tools/) | Batch native-token sends & fund splitting across many wallets, with strict transaction discipline (see below) |
| [`agent-cards/`](agent-cards/) | Rule program + strategy notes for an autonomous Agent Cards battler (Season 1 ranked ladder, BNB prize pool) |
| [`wallet-factory/`](wallet-factory/) | Local, offline-first HD wallet generation — keys never leave the machine |

## Operating principles (learned the hard way)

1. **A transaction hash is not success.** A transfer counts only when the receipt
   status is `0x1` *and* the recipient balance is verified on-chain afterwards.
2. **Never trust raw `eth_gasPrice`.** Gas price is computed from the latest block's
   `baseFeePerGas` plus a safety margin.
3. **One transaction at a time.** Send → wait for receipt → verify → next. Parallel
   nonce races lose money.
4. **Flaky RPCs are normal.** Every call retries with backoff; read and write paths
   can use different endpoints.
5. **Keys never travel.** Mnemonics are read from local files / environment only and
   are never printed, logged, or committed.

## Tech

Python 3 · `eth-account` · raw JSON-RPC over HTTP · Bash

## Author

**lugas** — Web3 operator & content-automation builder, Indonesia.
