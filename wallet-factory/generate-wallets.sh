#!/bin/bash
# Generate N HD wallets LOCALLY on your own machine.
# Keys/mnemonics NEVER leave the machine: each wallet's vault stays in ./wallets,
# and the only summary written is the public addresses list (addresses.txt).
# You will be asked to write down each wallet's recovery words OFFLINE before continuing.
set -e
COUNT="${1:-10}"
if [ -z "$MUSE_PASSPHRASE" ]; then
  read -s -p "PASSPHRASE (typed in your terminal, never displayed): " MUSE_PASSPHRASE
  echo
  export MUSE_PASSPHRASE
fi
mkdir -p wallets
: > addresses.txt
for i in $(seq 0 $((COUNT-1))); do
  state="wallets/wallet-$i"
  if [ -e "$state/vault.json" ]; then
    echo "wallet-$i already exists, skipping creation, reading address only"
  else
    echo "=== wallet-$i: WRITE DOWN the recovery words shown below, OFFLINE, before continuing ==="
    python3 -m muse --state "$state" new --show-words
    echo "=== words for wallet-$i stored offline? Press Enter to continue ==="
    read -r _
  fi
  addr=$(python3 -m muse --state "$state" address --chain bsc --count 1)
  echo "wallet-$i $addr" | tee -a addresses.txt
done
echo "Done. Addresses are in addresses.txt. Vaults live in wallets/wallet-* — never share or upload them."
