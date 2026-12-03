# Baochip-1x as a post-quantum signer with a screen

2026-12-03. Austin has about 8 Baochips (from Nicolas Bacca). Goal: plug it into a computer, it
shows the transaction, you press a button, it signs with a post-quantum key that never leaves.

## Biggest finding: the screen-and-buttons device already exists

Bunnie's code has a board called **baosec**: Baochip-1x in a USB token with a display, buttons,
camera, extra memory, and a second random number source. The **DEF CON 34 badge** is that platform
(27,000 made):

- 128x128 black-and-white OLED, SH1107 controller on SPI
- 3 face buttons + a side reset button
- camera (GC2145) for reading QR codes
- USB-C
- already works as a FIDO2 / U2F security key

So the display driver, button handling, and USB token code are already in Xous (`services/bao-video`,
`apps-baosec`, build target `baosec-lite` for the badge). Not found: whether a bare baosec board is
for sale.

Sources: [xous-core Baochip guide](https://github.com/betrusted-io/xous-core/blob/dev/README-baochip.md),
[CHEESO badge page](https://cheeso.io/defcon-34-badge),
[community badge report](https://github.com/doublegate/DEFCON34-Baochip-1x-Report) (written from
public sources, not tested on a badge).

## The Dabao board (measured from the KiCad files)

Repo: [baochip/dabao](https://github.com/baochip/dabao), board `dabao_v3c`. Pinout page:
[baochip.github.io/dabao/pinout](https://baochip.github.io/dabao/pinout/).

- 41 x 21 mm. USB-C. Two buttons: PROG (near USB) and RESET.
- Two rows of 16 pins, 2.54 mm pitch, rows 17.78 mm apart.
- **Same footprint as a Raspberry Pi Pico with the last 4 pins of each row cut off.** Pins are
  numbered 1–16 and 25–40 like a Pico. Power and ground pins are in the Pico's places
  (36 = 3V3, 38 = GND, 39 = VSYS, 40 = VBUS). Exception: pin 25 is GND here, a GPIO on a Pico.
- A Pico hat plugs on physically. Signal pins do different jobs, so each hat needs checking.
- 20 I/O pins. 3.3 V only, not 5 V tolerant. Pull-ups yes, pull-downs no, so buttons go to ground.
- Every I/O pin is also a "BIO" pin (programmable I/O, like the Pico's PIO).

| Pin | Name | Use |
|---|---|---|
| 1 | PC13 | QSPI1 CS1 (used at boot for the USB switch) |
| 2 | PC12 | QSPI1 CS0 / SD CMD |
| 4 | PC11 | QSPI1 CLK / SD CLK |
| 5 | PC10 | QSPI1 D3 |
| 6 | PC9 | QSPI1 D2 / ADC0 |
| 7 | PC8 | QSPI1 D1 |
| 9 | PC7 | QSPI1 D0 |
| 10 | PC3 | SPI2 CS0 |
| 11 | PC2 | SPI2 D1 |
| 12 | PC1 | SPI2 D0 |
| 14 | PC0 | SPI2 CLK |
| 15 | PB14 | UART2 TX (boot console, 1,000,000 baud) |
| 16 | PB13 | UART2 RX |
| 26 | PB12 | I2C0 SDA |
| 27 | PB11 | I2C0 SCL |
| 29 | PB1 | PWM |
| 30 | RUN | reset |
| 31, 32 | PB2, PB3 | PWM |
| 34, 35 | PB4, PB5 | plain I/O |
| 3, 8, 13, 25, 28, 33, 38 | GND | |

### A screen-and-buttons board for it

- Screen: SH1107 128x128 OLED on SPI2 (pins 10, 12, 14, plus two spare pins for data/command and
  reset). Same controller as the badge, so the Xous driver should carry over.
- Buttons: two, on PB4 and PB5 (pins 34, 35), to ground with the chip's pull-ups.
- Leave pins 15/16 free for the debug console.
- Design and order the same way as the picowallet and tropic-hat boards.

## Firmware

- OS: Xous (Rust). `cargo xtask dabao <app>` builds it. Output is three `.uf2` files.
- Flash: hold PROG while plugging in, it shows up as a USB drive, copy the files, press PROG.
- Under Xous the USB port stays usable (serial console; the badge does FIDO over it).
  In bare-metal mode USB goes quiet after boot.
- Example app: [bunnie/dabao-console](https://github.com/bunnie/dabao-console).

## Boot and keys: the part that needs the most care

- Boot chain: boot0 (burned in, can't change) → boot1 → loader → Xous → apps.
- Each stage is checked with Ed25519. **A post-quantum signature (SLH-DSA) is also there**, and a
  one-way `require-pq` setting makes boot1 demand it. So the boot check can be post-quantum.
- Each chip ships trusting four keys. One is a **developer key whose private half is public**.
- Booting a developer-signed image erases the factory secrets and marks the chip as a developer
  device. This can't be undone.
- `lockdown` at boot1 revokes the developer key.
- Burning our own boot0 keys needs about 50,000 chips. On stock chips Baochip's keys stay the root.
- **Open question:** how to lock a stock chip so only our signed firmware runs and our seed can't be
  read by other firmware. If the developer key stays live, anyone holding the device can flash code
  that reads the seed. The guide describes third-party boot1 with our own key list and a
  counter-signature; I have not worked through it.

## Other people's work on it

- [pqriscv](https://github.com/pqriscv/pqriscv): benchmarks ML-KEM, ML-DSA, FN-DSA on the Dabao in
  software. Does not use the hardware hashes or the random number generator. No SLH-DSA.
- [Galdralag-firmware](https://github.com/Supermagnum/Galdralag-firmware): turns a Dabao into an
  OpenPGP USB token. Has XMSS and LMS hash signatures behind a flag. Includes KiCad files for a
  USB-A dongle version of the Dabao. Experimental, mostly AI-written, not reviewed.
- Bare-metal C SDKs: [ArmstrongSubero/dabao-sdk](https://github.com/ArmstrongSubero/dabao-sdk),
  [samblenny/baochip-sdk](https://github.com/samblenny/baochip-sdk).

## The badge key extraction (read 2026-12-03)

Writeup: https://0xebfe.com/writeups/dc34-badge/ (2026-08-11). Earlier:
[Only 132 Bytes](https://www.anthonymattas.com/articles/only-132-bytes) by Anthony Mattas.

- It is a **firmware bug in boot1**, not a chip flaw and not broken crypto.
- Needs only the badge, a USB cable, and the buttons. No lab gear. First done within hours.
- Two holes together: the first 132 bytes of each firmware image are not covered by the signature,
  and that includes the first instruction the CPU runs. And the USB updater writes to any free
  flash address. So you put your code in free space and change the first jump to point at it.
- That code then read every secret in the chip's key store, without tripping the developer-mode
  erase. The writer got their badge's master key and decrypted its storage.
- Bunnie's own source comments say code running in the bootloader or kernel is game over for the
  key store's access control.
- The writeup does not say if it was fixed. boot1 can be updated; boot0 can't.
- It did not get a firmware-signing key, and password-protected storage stayed locked.
- One good sign: the key store mixes in "chaff keys" to make power measurements harder, so power
  leaks were thought about for stored keys. Says nothing about the hash cores.

What it means for a signer:

- Check that boot1 is fixed before anything else. Ask bunnie or Bacca.
- Don't rely on the chip's key store alone. Mix a PIN or passphrase into the seed, so stolen
  hardware isn't enough.
- Any bug in our own firmware has the same result: full key loss.

## Still not checked

- Whether the hardware SHA cores resist power-leak attacks.
- Whether the SHA-3 core can do Ethereum's keccak256.
- Badge pin assignments for the OLED and buttons (they're in `libs/bao1x-hal`).
- Signing speed. SLH-DSA-SHA2 with hardware SHA-256 should be quick; not measured.
- Whether Austin's 8 are Dabaos, badges, or bare chips.

## Suggested first steps

1. Flash `dabao-console` on one board to prove the toolchain.
2. Port `slh.c` from wedgie-pq into a Xous app. Time one signature with software SHA-256, then with
   the hardware core.
3. Breadboard an SH1107 OLED and two buttons. Show the tx, sign on press, answer over USB.
4. Work out the lock-down so only our firmware can touch the seed.
5. Then draw the plug-on board.

## First run on a real Dabao (2026-12-03)

Board RR470D, stepping A0, boot1 v0.10.0-61. Flashed a developer-signed Xous build (v0.10.2-229).

SLH-DSA with bunnie's own crate (`bao1x-boot/slh-dsa-bao1x`), software SHA-256, no self-checks:

| | 128f (17,088 B) | 128s (7,856 B) |
|---|---|---|
| Make the key | 0.09 s | 5.9 s |
| Sign | 2.2 s | 45 s |
| Verify | 0.13 s | 0.04 s |

About 4x faster than the wedgie's RP2040 (8.2 s and 170 s, same no-self-check basis).

What I learned:

- Toolchain: `cargo xtask install-toolkit`, then `cargo xtask dabao dabao-console`. The clone needs
  git tags or image signing fails.
- Flash: copy `loader.uf2`, `xous.uf2`, `apps.uf2` to the BAOCHIP drive, then `boot` on the serial
  console. `baochip-flash.sh` does it. Each new flash needs a replug.
- A standalone app (`cargo xtask dabao pqsign`) printed nothing over USB. Adding a command to
  `dabao-console` works. `baochip-pq.patch` is the change.
- Running Xous, the board shows up as a USB keyboard plus a serial port. macOS opens Keyboard
  Setup Assistant on every boot. Remove the HID interface for a signer.
- Bunnie's SLH-DSA signing uses software SHA-256. The hardware SHA core is only used to hash the
  message in verify. Using it for signing is the next speedup.
- Local checkout: `~/clawd/baochip/xous-core`.

## Nicolas Bacca's reply (2026-12-03)

- A hash-based signer on the Baochip works.
- It is not protected against power analysis by default.
- Power analysis on hash signatures is an open research area. Most people have focused on speed.
- Next-generation secure chips should accelerate hash algorithms too.

Still to ask him: is the boot1 signature bug fixed, how to lock a stock chip to our own firmware
keys, and which next-generation chips he means.

## Stopped here (2026-12-03)

Austin stopped the work: a Baochip signer is the same security level as the wedgie, so not worth
building now.

- `baochip-pq.patch` also holds a `pq reboot` command (restart into the bootloader over USB, so no
  replug per flash). It builds. It was never flashed or tested.
- Board RR470D is a developer device running the earlier build (`pq f`, `pq s`, no reboot).
