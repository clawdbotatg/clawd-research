# Who has a PQ key inside a secure chip (2026-12-03)

Question: is there a device where the post-quantum key is made, kept, and used inside a secure chip?

Short answer: yes for **ML-DSA** (lattice), in chips and beta products. No for **hash-based**
signatures (SLH-DSA / SPHINCS+), which is where Ethereum is leaning. This corrects my earlier
"none found".

## Secure chips that sign ML-DSA inside

| Chip / product | Status | Notes | Source |
|---|---|---|---|
| Infineon TEGRION SLC27 | Samples and volume | EAL6+ certified ML-KEM/ML-DSA library. Sold to card makers. | [Infineon](https://www.infineon.com/technology-news/2025/INFCSS202510-004) |
| jNet Javelin OS-PQC on SLC27 | Eval kit, partners only | Java Card OS, so custom applets are possible. 3 dev cards in the kit. No price. | [jNet](https://www.jnet-secure.com/evaluation-kit) |
| Infineon OPTIGA TPM SLB 9678 | Demoed Oct 2026 | ML-DSA signing inside the TPM. Only source is wolfSSL. | [wolfSSL](https://www.wolfssl.com/wolftpm-now-supports-the-infineon-slb9678-with-post-quantum-cryptography/) |
| Samsung S3SSE2A (Thales OS) | Announced CES 2026 | ML-DSA-65 sign in 19 ms with hardware help. For phones. | [Samsung](https://semiconductor.samsung.com/security-solution/mobile-iot-se/part-number/s3sse2a-2/) |
| SEALSQ QS7001 | Samples Oct 2026 | ML-DSA-87, EAL5+ in progress. | [SEALSQ](https://www.sealsq.com/investors/news-releases/sealsq-announces-comprehensive-2026-certification-roadmap-for-qs7001-secure-element-and-qvault-tpm-product-lines) |
| ST ST33KTPM, ST54M | Listed | ML-DSA listed in ST's brochure. Details not checked. | [ST brochure](https://www.st.com/resource/en/brochure/stsafe-brochure.pdf) |
| YubiKey (next gen) | Public beta since 2026-11-03 | ML-DSA passkeys and PIV on a new secure element. Old YubiKeys can't upgrade. | [Yubico](https://www.yubico.com/pqc-beta-program/) |
| Feitian keys/cards | Announced 2026-06-22 | EAL6+ chip, ML-DSA in a co-processor. Model names not found. | [Ciptor](https://ciptor.com/ciptor-security-insights/feitian-s-post-quantum-upgrade-what-nordic-cisos-need-to-know-before-their-next-hardware-key-procurement/) |

## Wallets

- **Ledger**: ML-DSA and ML-KEM in the Ledger SDK since 2026-07-06, running on the secure element
  (ST33), Nano X first. Experimental; Ledger's engineer said it is not fully secure yet. Software
  only, some signatures took over 10 s in Ledger's tests with countermeasures off. ZKNOX (Nicolas
  Bacca's company) wrote the low-memory ML-DSA and Ledger says it signed the first end-to-end PQ
  Ethereum transaction on a hardware wallet.
  [Ledger SDK post](https://www.ledger.com/blog-post-quantum-cryptography-ledger-sdk),
  [Ledger quantum post](https://www.ledger.com/blog-quantum-computing-threat-to-blockchain)
- **Trezor Safe 7**: PQ only for boot and firmware checks. User keys are still ECDSA.
- **Tropic Square**: full PQ is for a later chip. No name or date.
  [FAQ](https://www.tropicsquare.com/faqs)
- **PQ1, Dark Bio Ark, wedgie**: sign on a general-purpose chip.
- **Keystone, Tangem**: nothing found.

## Hash-based signing inside a secure chip

Nothing for sale. Only research: XMSS on an Infineon SLE78 smart card and on Java Card
([Hülsing et al.](https://eprint.iacr.org/2018/924.pdf),
[Java Card XMSS](https://cryptojedi.org/papers/javacardxmss-20180614.pdf)). Slow.
Ledger's CTO says Bitcoin and Ethereum lean toward SLH-DSA, not ML-DSA.

## Can Ethereum use ML-DSA today?

Yes, through a smart account, but it costs a lot of gas. Verifier only, not a full account tx:

- ML-DSA-44: about 1.2M gas (Fireblocks; needs a one-time ~4.1M gas key setup).
  [Fireblocks](https://www.fireblocks.com/blog/post-quantum-signatures-ethereum-cheaper-gas)
- ZKNOX ETHDilithium (Keccak variant): about 850k gas on an experimental branch.
  [ETHDILITHIUM](https://github.com/ZKNoxHQ/ETHDILITHIUM)
- Precompile drafts (EIP-8051, EIP-8164) would cut this to 4,500–50,000 gas. Not scheduled.

For comparison, the wedgie's SLH-DSA Safe owner costs about 1.1M gas.

## What this means for us

- Fastest route to "PQ key never leaves a secure chip" on Ethereum today: ML-DSA on a Ledger
  (ZKNOX's app) or on an SLC27 Java Card, with an ML-DSA verifier contract as the Safe owner.
- Bacca is the person to ask. He gave Austin the Baochips, wrote the Ledger ML-DSA code, and
  shipped the Universal Ethereum Signer on Foundation Passport (2026-11-12, EF grant).
- Hash-based inside a secure chip is still open. Baochip or OpenTitan firmware is the way there.

## Not done

- The badge key-extraction writeup (0xebfe.com/writeups/dc34-badge/) and Baochip power-leak
  resistance: my searches on these were blocked by a safety filter. Austin should read it.
- Whether Ledger's ML-DSA makes and keeps the key fully inside the secure element.
- jNet eval kit price and whether they'd sell to us.
