# Post-quantum secure element: how you'd build one

2026-12-03. Asked after Dankrad's thread: "we really want the secure elements asap"
([tweet](https://x.com/dankrad/status/2128454051339612276)). The PQ wedgie is a PQ signer, but the
signing math runs on the Pico, outside the secure chip.

## Short answer

Don't fab first. A hash-based signer needs very little from a chip, and two open, programmable
security chips already exist in real silicon. Put the signer on one of those. Fabbing your own chip
is cheap as a learning project ($70 to $15k) and very expensive as a real secure element (my
estimate: millions of dollars and years).

## What a secure element is

Five things in one package:

1. **Key storage** that can't be read out. Non-volatile memory (OTP, flash, RRAM), usually encrypted.
2. **The crypto runs inside.** The key never crosses a pin.
3. **A random number generator** to make the key on chip.
4. **Physical defenses.** Metal shield over the logic, sensors for voltage/clock/light/temperature
   glitches, and circuits built so power draw doesn't leak the key.
5. **Rules.** A counter that only goes up, PIN attempt limits, locked config.

Plus trust: a lab certificate (Common Criteria EAL5+/6+) or open design that people can check.

## What changes for post-quantum

For hash-based signatures (WOTS, XMSS, SPHINCS+/SLH-DSA, leanSPHINCS) the chip only needs:

- a hash core
- a secret seed
- a counter (for the stateful schemes)

No big-number math. It is the simplest secure element you could design. Two hard parts:

- **Power analysis.** The seed goes through the same hash thousands of times per signature, so an
  attacker gets many traces. The hash core must be masked. Keccak masks well: about 2x area and
  under 25% slower in [SLotH](https://eprint.iacr.org/2024/367.pdf). SHA-2 is harder to mask.
  A [2026 paper](https://eprint.iacr.org/2026/2584.pdf) shows the attack working on SHAKE-based
  SLH-DSA on a real microcontroller.
- **Fault attacks.** One glitch during a SPHINCS+ signature can make a one-time key sign twice
  (the "grafting trees" attack), which leads to forgery. Simple run-it-twice checks are
  [not enough against a strong attacker](https://tches.iacr.org/index.php/TCHES/article/download/11424/10930/11701).

Which hash is still open on Ethereum's side. Sources disagree on leanSPHINCS: Keccak or a
ZK-friendly Poseidon. A chip with a fixed hash core is a bet. A programmable chip isn't.
I found no work on masking Poseidon in hardware.

## The options, easiest first

| Path | Cost | Time | What you get |
|---|---|---|---|
| **Now: Trust M + Pico** (PQ wedgie) | done | done | Master secret locked in the chip. Per-tx seed and all hashing happen on the Pico, so code on the Pico can steal future keys. |
| **Buy a closed PQ chip** | ~$ per chip + NDA | months | [SEALSQ QS7001](https://www.sealsq.com/investors/news-releases/sealsq-announces-comprehensive-2026-certification-roadmap-for-qs7001-secure-element-and-qvault-tpm-product-lines): ML-DSA and ML-KEM only, samples Oct 2026, EAL5+ in progress. No hash-based signing. Closed. |
| **Open programmable security chip** | ~$10–20 dev board | weeks | Write the signer as firmware. Seed never leaves the chip. See below. |
| **FPGA prototype of our own core** | ~$100 | weeks | Proves the logic. No physical security. |
| **Hobby tapeout, open PDK** | $70 – $15k | 5–6 months | A real chip that signs. Not secure against a lab. |
| **Real secure element tapeout** | $M (my estimate) | 2+ years | What Tropic Square and SEALSQ did. |

### Open programmable chips that exist today

- **Baochip-1x** (bunnie). RISC-V, TSMC 22nm, 4 MB RRAM, TRNG, glitch sensors, key slots. RTL is open
  for everything that touches data. Chip can be checked against the design with infrared imaging
  (IRIS). 27,000 shipped as the DEF CON 34 badge. General sale listed for Q4 2026; Dabao dev board on
  Crowd Supply. Not certified. I did not confirm whether its hash cores are masked.
  [bunnie's post](https://www.bunniestudios.com/blog/2026/baochip-1x-a-mostly-open-22nm-soc-for-high-assurance-applications/)
- **OpenTitan Earl Grey** (Nuvoton makes it). Fully open RTL, shipping in Chromebooks since March 2026.
  Has a side-channel-protected Keccak core and already uses SLH-DSA for secure boot. Parts through
  ZeroRISC's early access program; no public price.
  [Google post](https://opensource.googleblog.com/2026/03/opentitan-shipping-in-production.html),
  [ZeroRISC](https://www.zerorisc.com/build)
- **TROPIC01**. Open RTL but fixed function: P-256 and Ed25519 only. Can't run our signer.
  Found no PQ roadmap.
- **Caliptra 2.1**. Open RTL with masked ML-DSA/ML-KEM
  ([release](https://www.chipsalliance.org/news/caliptra2-1/)). It's a block inside server chips,
  not a part you can buy.

### Fabbing it yourself

The flow: write Verilog → Yosys + OpenROAD → GDS layout file → send to a shuttle (many designs
share one wafer).

Prices checked late Nov 2026 by [vlsi.kr](https://www.vlsi.kr/en/open-source-chip-design-vitalik-en/):

| Shuttle | Process | Price | You get |
|---|---|---|---|
| Tiny Tapeout | SKY130 / GF180 | €70 per tile | Your design on a shared chip. A masked hash core needs many tiles. |
| wafer.space Run 3 | GF180 | $3k–$8k | 1,000 bare dies, Q2 2027. Buy by Dec 9. |
| ChipFoundry chipIgnite | SKY130 | $14,950 | 100 packaged chips + eval board, ~5 months |

Why that chip is not a secure element:

- **Key storage.** The open PDKs have little or no proven non-volatile memory. Tiny Tapeout called it
  "notably missing" a year ago. I did not find what OTP exists today.
- **Big features.** 130–180 nm wires are easy to image and probe.
- **No analog defenses** unless you design the sensors and TRNG yourself.
- **No certificate.**

A real one needs a commercial process with embedded memory (22–40 nm), which means NDAs, a closed
PDK, licensed analog blocks, a full mask set, and a lab evaluation. bunnie's shortcut was riding in
spare area of someone else's chip (CrossBar's), so no mask set and no VC money.

Vitalik posted "A shallow dive into open-source chip design" on 2026-11-26 with the line
"not your silicon, not your keys". Same direction.

## What I'd do

1. **Port the PQ wedgie signer to a Baochip-1x.** Seed, counter, hashing, and the button check all in
   one open chip. That closes the gap Dankrad pointed at, with caveats: not certified, masking unknown.
2. **Try the same on OpenTitan** if ZeroRISC will sell parts. It has the masked Keccak.
3. **Tiny Tapeout a hash-signature core** for learning and a good post. Not for holding funds.
4. **Ask bunnie / Tropic / ZeroRISC** for a masked hash + hash-signature block in their next chip.
   That is how a real PQ secure element reaches wallets soonest.

## Not checked

- Baochip price and whether general sale has started.
- OpenTitan part price and whether user firmware can use the masked Keccak for signing.
- Tropic Square's PQ plans.
- OTP/eFuse options on GF180 and SKY130.
- NXP, Infineon, ST post-quantum secure elements (search returned nothing useful).

## Production run (added 2026-12-03)

Austin's real question: a production PQ secure element that many devices use. All numbers here are
my estimates, not quotes.

Three routes, fastest first:

1. **New firmware on a certified chip that already exists.** The secure chips in today's wallets are
   small programmable computers (Ledger writes its own OS on ST's ST33). A hash-based signer can be
   firmware. No new silicon. Needs an NDA and dev kit from ST, NXP, or Infineon. About a year.
   Catch: closed, and signing is slow without a masked hash core.
2. **Get an open-chip maker to add it.** OpenTitan (Nuvoton fabs it, masked Keccak already inside)
   or Tropic Square (Trezor's chip company). They already own the fab relationship, memory, sensors,
   and test line. We bring the signer design and the demand. 1–2 years.
3. **Our own chip.** $5–15M, 2–3 years, 10–20 people:
   - Design: reuse OpenTitan blocks (masked Keccak, entropy, OTP control, lifecycle). License the
     analog parts: memory, noise source, sensors, pads.
   - Foundry: a 22–40 nm process with built-in memory (TSMC, GlobalFoundries, UMC). Small companies
     go through a broker (imec IC-Link, Europractice, GUC, Alchip).
   - Test chips on a shared shuttle first ($50–300k), attack them in a lab, respin.
   - Full mask set: about $0.5–2M. After that each chip is well under $1 plus package and test.
   - Key loading at a secure site, one identity per chip.
   - Certification (Common Criteria EAL5+/6+): $300k–1M and 9–18 months.

Pick: route 2. Write the open hash-signature block, prove it on OpenTitan or Baochip, then get
ZeroRISC/Nuvoton or Tropic to ship it. Wallet makers buy the part.
