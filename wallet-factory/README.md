# Wallet Factory

Offline-first HD wallet generation for operating many Web3 accounts safely.

Design rules:

- Generation happens **locally**; seed phrases are shown once, written down
  offline by the operator, and never sent to any chat, API, or cloud service.
- Each wallet gets its own encrypted vault directory; the only file that ever
  leaves the machine is `addresses.txt` (public addresses only).
- Re-running the script is idempotent: existing wallets are skipped and only
  their addresses are re-read.

Used to provision batches of agent wallets for testnet work, airdrop farming
and multi-account game/on-chain operations.
