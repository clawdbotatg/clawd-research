# SPHINCS- next to ours: what they do, what we do, what to take

2026-12-07. A read of [nconsigny/SPHINCS-](https://github.com/nconsigny/SPHINCS-) at `61b63f1` (11-19) against
wedgie-pq `a1a9210`, wedgie-pqsafe and iw-pq `7045ed3`. Numbers and the first look: [README.md](README.md).

Read on their side: the FIPS verifier (`src/sha/SLH-DSA-SHA2-128-24verifier.sol`), `SphincsOwnerAccount.sol`,
`SphincsAccount.sol`, all of `SECURITY-REVIEW-2026-10.md` and `SECURITY-ANALYSIS.md`, most of
`SECURITY-REVIEW-C13-SLHDSA.md`, the invariants in `safe-pq-owners.md`, `verity/README.md`, the test list, the CI file.
Not read: the keccak verifiers line by line, the Rust signers, the Lean proofs, `SphincsFrameAccount`. I ran none of
their code.

## The short answer

- It is the same scheme as ours, with cheaper numbers. One of their verifiers
  (`SLH-DSA-SHA2-128-24`) is the same algorithm as our `SlhSigner`: FIPS 205 verify through the SHA-256 precompile.
  Only the parameter set differs.
- Our contract holds up against every finding in their three reviews. Nothing they found in their code is in ours.
- Nobody has a human audit. Theirs says so on every page, as ours does. Both are model-reviewed.
- **An audit of theirs covers ours only if we run their verifier byte for byte.** `SlhSigner` is our own code. And
  no audit of their repo covers our signer (`slh.c`), the wedgie app or the page.
- Where they are ahead: a machine-checked proof of two verifiers, CI, a review method that proves each finding, a
  cheaper deploy.
- Where we are ahead: a signer that survives a fault, a key locked in a chip, NIST's own vectors on both sides, clear
  signing, and it runs on mainnet today.

## How each one is built

| | Theirs | Ours |
|---|---|---|
| Verifier | One contract per scheme, deployed once, no state. `verify(pkSeed, pkRoot, message, sig)`. | `SlhSigner`: one contract per key, the key in its code. Checks 128s and 128f. |
| Safe owner | `SphincsOwnerAccount`: holds a key and the verifier's address, answers EIP-1271 (both forms). 183 lines. | `SlhSigner` is the owner itself (both forms). |
| Two keys | `SphincsAccount` (ERC-4337): ECDSA and SPHINCS- both sign the same `userOpHash`. | `BothSigner`: P-256 (Safe's passkey signer) and SLH-DSA. The SLH-DSA key signs the hash tied to chain and contract. |
| Change a key | `rotateKeys` in the 4337 account. The Safe owner has no way: swap the owner. | Swap the Safe owner. |
| Sending | Safe path needs EIP-8141 frame transactions (testnet). 4337 path on Sepolia. | Any wallet calls `execTransaction`. Ethereum and Base. |
| Signers | Python, Rust, WASM, C, a GPU one. All software. A Ledger app was timed: 47.5 s for C12. | `slh.c` on the wedgie (19 s, 128f). noble's SLH-DSA in the browser (Instant Wallet, 128s). |
| Proof | Lean 4 model of C13 and SLH-DSA-SHA2-128-24, proved against a byte-level spec. | None. |
| Review | Three model reviews, about 50 findings. | Three model reviews of wedgie-pq, one of iw-pq. |

## Their findings, checked against our code

| Their finding | What it was | Ours |
|---|---|---|
| **B-01, critical** | The C12 signer made FORS secrets without the tree position. About 1,000 signatures let anyone forge. The verifier was fine; the signer's self-check used the same wrong code, so no test saw it. | Not in ours. `slh.c` `fors_secret` is the FIPS PRF over the whole address (layer, tree, key pair, index). And this class can't hide in ours: our signatures must equal NIST's bytes (26 per set, `tools/acvp_c.py`), which fixes every secret. The browser signer is noble's. Our old C11 port (`iw-pq` `sphincs.ts`, unused now) binds the position too. |
| C13-X-f2 | The randomizer R had no secret in it, so an attacker could pick messages that all land on one FORS key: 2^41 work to forge. | Not in ours. R = HMAC(SK.prf, PK.seed, message), the FIPS way. |
| SLH-X-f1 | "FIPS bit-exact" was the internal form: no `00 00` in front of the message. NIST's public vectors failed. | Ours has had the `00 00` from the start and passes NIST's vectors through the contract. |
| H-02, §6.1 | A missing or failing SHA-256 precompile. Their fast kernel checks the first call and the last call only. It names the risk that leaves: a chain where one call fails without burning gas. | Ours checks every call: success and 32 bytes back (F13). Their §6.1 calls that the safe form. It costs us a little gas. |
| C13-evm-f1 | `memory-safe` on a block that writes over the free-memory pointer. | Ours takes memory above the pointer and moves it. It uses only the scratch word at 0. I re-added the offsets: no write lands outside what it took. |
| C13-V-f1, H-04, H-06 | A key with junk in its low half, a zero root, a verifier with no code: an account that can never sign. | `bytes16` keys can't have a low half. `BothSigner.says` refuses a signer with no code. We don't refuse a zero root: a typo there makes a dead owner. Low. |
| C13-acc-g1 | The 4337 account reverted on a badly packed signature. In 4337 that can kill a whole bundle. | `BothSigner.verify` also reverts on bad packing (`abi.decode`). Fine for a Safe: the Safe reverts anyway. It would matter only under 4337. |
| Invariant 4 | A yes only on success, exactly 32 bytes, exactly the right word. Never a yes when out of gas. | The same rule in `BothSigner.says`. `Gas.t.sol` covers low gas for `SlhSigner`. |
| Invariants 5, 6 | A signature for one use, Safe, chain or nonce is no good for another. | The Safe transaction hash does it for a plain owner. `slhHash` adds chain and contract for `BothSigner`. Tested on a fork. |
| SLH-V-f3, C13-V-f4 | Numbers hard-coded that only work at today's parameters. | Ours works them out from `hp, d, a, k`. Still fixed in ours: w = 16, 35 chains, n = 16. |
| B-02, B-03 | EIP-8141 opcodes moved under them. | We don't use frames. |
| Key budget (SLH-X-f2cap) | Their keys wear out; the docs overstated the cap. | Ours is 2^64. No counter needed. |

So: **no finding of theirs is a bug in ours.** Two small things came out of it: a zero-root check, and the note that
`BothSigner` must not go under 4337 as it is.

## What they do better, and what we can take

1. **A proof.** `verity/` proves in Lean that the SLH-DSA-SHA2-128-24 verifier does what a byte-level spec says. That
   verifier is our algorithm with other numbers. Limits they state: the Lean model is typed in by hand from the
   assembly, it is not what's deployed, and the SHA-2 proof still leans on one memory axiom and treats SHA-256 as
   opaque. *Take:* the cheapest way to borrow it is to use their verifier. To prove ours, port their spec to 128s and
   128f (w = 16, many layers). That is real work and I don't know its size.
2. **CI.** Their first review found the cross-check test didn't compile and nothing ran in CI. Now every push runs the
   signers against each other, the pinned NIST vector, and all the verifier suites. *Take:* wedgie-pq has no CI at
   all. Its tests run when someone runs them. Add a workflow: `forge test --ffi`, `acvp_c.py`, `fault_slh.py`.
3. **Each finding is proven, then pinned.** One agent per finding had to reproduce it or drop it. Every fix has a
   test that fails on the old code. They also test the tests: a verifier that always says yes must fail the suite
   (they found tests that hit a guard and never reached the real compare). *Take:* done once on ours, below.
4. **They check the deployed bytes.** A test reads the owner account's bytecode and requires no SSTORE, no CALL, no
   CREATE, one STATICCALL. *Take:* the same test for `SlhSigner` (only STATICCALL to address 2) and `BothSigner`.
5. **One verifier for everyone.** Their owner is small and points at a shared verifier. Ours puts the whole verifier
   in every owner: 652K gas per key. *Take:* for a next version. It changes every address, so not now.
6. **Old and new compared hash by hash.** When they made the verifiers 24% cheaper, they recorded every hash input of
   the old and new code on about 2,000 signatures and required them equal. *Take:* the way to do any gas work on
   `SlhSigner`.
7. **They say what is proven and what is guessed.** `SECURITY-ANALYSIS.md` splits "the code checks this" from "this
   bound is an estimate". Our `AUDIT.md` got a list of claims said too strongly in review 1; same lesson.
8. **Three Safe versions.** They test 1.4.1, 1.5.0 and main. We test 1.4.1. *Take:* add 1.5.0 to `Safe.t.sol` (it
   calls the other `isValidSignature`, which we have but only unit-test).

## Our tests, tested their way (12-07)

I broke `SlhSigner` and `BothSigner` 15 ways in a scratch copy and ran the suite on each (`forge test`, and
`--ffi` for the ones it missed). 10 were caught. The 5 that were not:

| Break | Why no test saw it | What it means |
|---|---|---|
| `BothSigner.says` without its `ok` (a revert whose bytes are a yes counts) | No stand-in signer reverted with those bytes. | A test gap. Fixed: wedgie-pq `afb7c5a`. |
| `BothSigner` without the no-code check | A call to an address with no code gives no bytes, and the 32-byte rule already says no. | The check is spare. Nothing to fix. |
| `SlhSigner` without the 32-bytes-back checks | With the whole precompile broken, the root never matches anyway. | Spare safety, as review 1 said (F13). Shows only if one single call fails and the rest work. |
| `SlhSigner` ignoring a failed call inside a WOTS chain | The same. `test_sha256_one_part_broken` breaks calls but never builds the signature that would use the gap. | The same. Their review built that signature (their §6.1). We could: see next steps. |
| The last compare on 64 of the root's 128 bits | The root is also hashed into the message digest, so no changed key gets that far. Showing it needs 2^64 work. | No test can see this. Only reading the line can, and `Pin.t.sol`, which fixes the deployed code's hash. |

The contracts are right in all five. In three of them, a later edit could weaken the check with every test still green. `SlhSigner` can't be edited without `Pin.t.sol` failing, which is the real guard.

## What we do that they don't

- **Faults.** `slh.c` works every tree out twice and reads every one-time signature back before the next key signs.
  Their repo has nothing on glitches, and their grinding variants would be harder to protect this way.
- **A real hardware signer** with the seed locked in a secure chip and a button press. Theirs are software; the one
  hardware number is a Ledger at 750 hashes a second. Our Pico does about 13,000.
- **NIST's vectors on the signer too**, byte for byte. That is what would have caught their B-01.
- **Fuzzing against OpenSSL**: 45,000 changed signatures refused.
- **The second key is tied to chain and contract** (`slhHash`). Their hybrid signs the bare hash with both.
- **Clear signing** on the device, and warnings for owner changes and delegatecalls.
- **Live on Ethereum and Base** with an unmodified Safe.

## Why theirs is cheaper

Three levers, and where our gas goes:

| | 128f (wedgie) | 128s (Instant Wallet) |
|---|---|---|
| Signature | 17,088 B | 7,856 B |
| What we pay | 2.75M | 1.1M |
| The least those bytes can cost (64 gas a byte) | 1.09M | 0.50M |

More than half of our gas is hashing: about 6,100 SHA-256 calls for 128f, each around 300 to 400 gas through the
precompile (my estimate). keccak is an opcode at about a quarter of that. So:

1. **keccak for SHA-256**: ours would drop to about the floor (1.1M and 0.5M). Not FIPS any more.
2. **Fewer signatures per key**: this is what shrinks the bytes. 2^64 to about 2^20 takes 17 KB to 4 to 7 KB.
3. **Grinding** (+C): a little smaller again, more signer work, and new security arguments (their own review calls two
   of them unproven in the repo).

The step that keeps most of what we have: their **C12** is plain SPHINCS+ (no grinding) with keccak and small numbers:
6,592 B, 204K to verify, 37K hashes to sign. `slh.c` and its fault checks would carry over with new parameters, w = 8
and keccak. Its weakness: full strength only to about 16,000 signatures per key (128 bits at 2^14, 109 at 2^18), so
the wedgie would count. leanSphincs-f is smaller (4,660 B) and is where Ethereum is heading, but it grinds and wants a
16 KB cache.

## Next steps, in the order I'd do them

1. CI on wedgie-pq (their item 2). Small.
2. A bytecode test for `SlhSigner` and `BothSigner` (their item 4). Small.
3. Safe 1.5.0 in the fork test (their item 8). Small.
4. The "one call fails" forgery test: record a good verify's hash calls, move one chain value a step on, make that
   one call fail, expect no. Medium.
5. Ask Nico what an audit of theirs will cover, and how big a Lean port to 128s and 128f is.
6. Decide the cheaper scheme (C12, leanSphincs-f, or stay): Austin's call.

## Open questions

- How big is porting their Lean spec to our parameter sets?
- keccak speed on the RP2040 (not timed).
- Whether their C12-SHA (342K to verify, SHA-2, 6.6 KB) is worth it as a "small but still SHA-2" step. Still not FIPS.
- Will they get a human audit, and of which verifier? Worth asking Nico.
