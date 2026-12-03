#!/bin/zsh
# Waits for the BAOCHIP drive, copies the firmware, boots it, runs console commands.
R=~/clawd/baochip/xous-core/target/riscv32imac-unknown-xous-elf/release
for i in {1..300}; do [ -d /Volumes/BAOCHIP ] && break; /bin/sleep 2; done
[ -d /Volumes/BAOCHIP ] || { echo "no BAOCHIP drive"; exit 1; }
/bin/sleep 2
for f in loader xous apps; do cp -X $R/$f.uf2 /Volumes/BAOCHIP/ && echo "$f ok"; sync; done
/bin/sleep 2; diskutil eject /Volumes/BAOCHIP >/dev/null 2>&1
cd /private/tmp/claude-501/-Users-austingriffith-clawd-clawd-harness-projects-clawd-research/3ea2379a-01cf-4ab2-b670-99b482e0fc50/scratchpad && WAIT=8 uv run -q --with pyserial python3 bao_boot.py "$@"
