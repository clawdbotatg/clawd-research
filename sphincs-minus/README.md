# SPHINCS- (Nico Consigny, EF) vs our PQ builds

2026-12-05. From [Nico's tweet](https://x.com/ncsgy/status/2065791130457747707) (June 13) and his
[ethresear.ch post](https://ethresear.ch/t/sphincs-minus-efficient-stateless-post-quantum-signature-verification-on-the-evm/25165).
Code: [nconsigny/SPHINCS-](https://github.com/nconsigny/SPHINCS-) (MIT, last push 11-19, "research
prototype, not audited").

## What it is

Hash-based signatures (the SPHINCS+ / SLH-DSA family) tuned so a plain Solidity contract can check
them cheaply. No precompile, no hard fork. Same goal as our PQ Safe Signer and PQ Instant Wallet.

Three tricks:

1. **Fewer signatures per key.** The NIST standard allows 2^64 signatures per key. A wallet needs
   thousands. Cap it at 2^14 to 2^24 and the signature shrinks a lot.
2. **keccak256 instead of SHA-2/SHAKE.** Keccak is a cheap opcode. (This breaks FIPS compliance.)
3. **The signer grinds.** WOTS+C and FORS+C: the signer tries counters until the hash has a wanted
   shape, which drops the checksum chains and one FORS tree. More signer work, less verifier work.

Also: the C13 and SLH-DSA-SHA2-128-24 verifiers have a Lean 4 (Verity) proof against a byte-level
spec. The others don't.

## His numbers (repo README, October 2026)

| Scheme | Signature | Verify gas | Whole tx | Hashes to sign | Standard? |
|---|---|---|---|---|---|
| C7 | 3,704 B | 96K | not re-measured | 4.3M | no |
| C13 (Lean proof) | 3,688 B | 105K | 263K | ~10M | no |
| C12 (hardware wallet) | 6,592 B | 204K | - | 37K | no |
| SLH-DSA-SHA2-128-24 | 3,856 B | 142K | - | ~1.07 billion | NIST draft SP 800-230 |
| SLH-DSA-Keccak-128-24 | 3,856 B | 94K | 178K (June) | ~1.07 billion | no |
| leanSphincs-f | 4,660 B | 44K | 325K | 38K (with a 16 KB cache) | no |
| leanSphincs-layered (EthLib spec) | 7,740 B | 82K | 517K (frame tx) | ~0.5M | the likely enshrined one |

The "$0.07" in the tweet is one verify at June gas prices.

Since October the calldata floor is about 64 gas per signature byte, so **signature size sets the
cost, not verifier work**. A 3.7 KB signature costs ~237K whatever the verifier does.

## Ours

| Build | Scheme | Signature | Gas per send | Sign time | Signs where |
|---|---|---|---|---|---|
| PQ Safe Signer (wedgie-pqsafe) | SLH-DSA-SHA2-128f (FIPS 205) | 17,088 B | 2.75M | ~20 s | on the wedgie (RP2040), self-checked |
| PQ Instant Wallet (iw-pq) | SLH-DSA-SHA2-128s (FIPS 205) + passkey | 7,856 B | 1.17M | ~5 s from tap | in the browser |
| wedgie-pq WOTS | one-time WOTS, Poseidon2 | 2,016 B | no contract yet | 0.55 s | on the wedgie, stateful |
| hashsig-safe | one-time WOTS, keccak | 2,144 B | 280–360K | fast | laptop CLI, stateful |

## How they compare

- **Gas: his is 4x to 10x cheaper.** C13 whole tx 263K vs our 1.17M (Instant Wallet) and 2.75M
  (wedgie). Most of our cost is signature bytes: 17 KB x 64 gas = 1.09M before any hashing.
- **Standards: ours is the real NIST standard.** FIPS 205, any number of signatures, OpenSSL
  verifies it, NIST vectors pass. His cheap ones are non-standard. His SLH-DSA-SHA2-128-24 follows a
  NIST *draft* for limited-signature keys (2^24 cap).
- **Signature cap: ours has none.** His keys wear out: 128-bit security holds to 2^20 for C7/C13,
  drops to 95 bits at 2^20 for C12. Fine for a wallet, but the signer or contract should count.
- **Signing on a wedgie.** Our Pico does about 13K SHA-256 hashes a second (my estimate from 128s:
  ~2.2M hashes in 170 s). At that rate, my estimates: C12 ~3 s, leanSphincs-f ~3 s plus a cached
  subtree, C7 ~5.5 min, C13 ~13 min, the 128-24 sets ~23 hours. Keccak on the Pico is not timed.
  So only C12 and the leanSphincs family fit a wedgie. His Ledger Nano S+ numbers: C12 47.5 s.
- **Signing in a browser.** C7/C13 are 8–78 ms on a CPU natively. He ships a Rust/WASM C13 signer
  with BIP-39. That fits Instant Wallet.
- **Hybrid.** His ERC-4337 `SphincsAccount` needs ECDSA + SPHINCS-. Same idea as our `BothSigner`
  (passkey + SLH-DSA).
- **Safe.** His "Safe PQ owners" needs EIP-8141 frame transactions (testnet only). Ours works on
  mainnet and Base today through an EIP-1271 owner contract.
- **Hardening.** Our signer checks every part twice against glitches and has three reviews. His
  repo says nothing on fault attacks, and his C12 signer had a real forgery bug (about 1,000
  signatures leaked enough; fixed October, B-01 in his security review).
- **Clear signing, locked seed in a chip.** Ours has both. His is verifiers and reference signers.

## Where Ethereum is going

- The plan is to enshrine **leanSPHINCS** in Hegotá (the fork after Glamsterdam) with EIP-8141
  frame transactions and EIP-8298 (migrate an existing account, same address). Parameters still
  open. See [the ethrex comparison](https://ethresear.ch/t/paths-to-post-quantum-execution-in-hegota-an-experimental-comparison/26304)
  (11-27): 7,740-byte signatures, 270–385 PQ transfers per block without aggregation.
- Later, signatures get folded into one STARK per block. Keccak signatures don't fit that cheaply;
  a ZK-friendly hash does. Our Poseidon2 WOTS was built on the same bet.
- SPHINCS- is the bridge until then. So is ours.

## What we could take

1. **PQ Instant Wallet → C13.** Browser signer, so 10M hashes is fine. About 1.17M → ~300–350K gas
   per send (my estimate: his 263K standalone plus Safe overhead). Lean-proved verifier, WASM signer
   exists. Cost: not FIPS, capped key, unaudited verifier.
2. **PQ Safe Signer → C12 or leanSphincs-f.** About 2.75M → ~500–600K gas (my estimate, 6.6 KB or
   4.7 KB of calldata) and sign time 20 s → maybe under 10 s with our double-check. Needs keccak in
   C on the Pico, and our fault checks ported to the grinding variants.
3. **Or stay standard and just go small:** the NIST-draft 128-24 set gives 3.9 KB signatures with
   SHA-2, but signing is a billion hashes. Browser only (8 s on a weak CPU), never a wedgie.

## Not checked

- I ran none of his code. All his numbers are from his README and post.
- Keccak speed on the RP2040.
- Whether his JARDÍN companion (one big signature opens a slot, then 2.7 KB FORS signatures at
  ~173K gas) is still alive. Repo last pushed 08-09.
- His [sig.golf](https://github.com/nconsigny/sig.golf-dev) leanSPHINCS competition.
