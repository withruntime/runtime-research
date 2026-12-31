#!/bin/bash
# larger.sh RIG.tar.gz OUT.tar.gz   The same pack with what is timed beside the rest: the first 120 MB of what one-file is the first 30 MB of, uutils' main build, and today's scripts. Not one tool already in it is made or fetched again. Prints its SHA-256.
set -eu -o pipefail
H=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d /dev/shm/larger.XXXX); trap 'rm -rf "$T"' EXIT; tar -xzf "$1" -C "$T"
python3 -I - "$T" <<'P'
import pathlib, sys
t = pathlib.Path(sys.argv[1]); b = bytearray()
for f in sorted((t / "linux/drivers").rglob("*.c"), key=lambda p: str(p).encode()):
    b += f.read_bytes()
    if len(b) >= 120_000_000: break
assert len(b) >= 120_000_000 and b[:30_000_000] == (t / "root/nt/one-file").read_bytes(), "not the same source"
(t / "root/nt/larger-file").write_bytes(b[:120_000_000])
P
# uutils' main build asks for a newer C library than Ubuntu 24.04 has, so it gets the one of Ubuntu 26.04 in a folder of its own, which no other tool sees.
mkdir -p "$T/newer" "$T/uu" "$T/root/opt/uutils"; curl -fsSL -m 100 https://cdimage.ubuntu.com/ubuntu-base/releases/26.04/release/ubuntu-base-26.04.1-base-amd64.tar.gz | tar -xz -C "$T/newer"
curl -fsSL -m 100 https://github.com/uutils/coreutils/releases/download/0.13.0/coreutils-0.13.0-x86_64-unknown-linux-gnu.tar.gz | tar -xz -C "$T/uu"; cp "$(find "$T/uu" -type f -name coreutils)" "$T/root/opt/uutils/"
L="$T/newer/usr/lib/x86_64-linux-gnu"; cp -L "$L/ld-linux-x86-64.so.2" "$T/root/opt/uutils/ld.so"
for l in $(python3 -I -c 'import re, sys; print(*sorted({x.decode() for x in re.findall(rb"lib[a-z_+-]+[.]so[.][0-9]+", open(sys.argv[1], "rb").read())}))' "$T/root/opt/uutils/coreutils") libc.so.6; do [ ! -e "$L/$l" ] || cp -L "$L/$l" "$T/root/opt/uutils/"; done
chroot "$T/root" /opt/uutils/ld.so --library-path /opt/uutils /opt/uutils/coreutils --version >&2; ls "$T/root/opt/uutils" >&2
cp "$H"/bench.py "$H"/pack.py "$H"/pairs-larger.json "$T/root/nt/"; tar -C "$T" -cf - root linux | gzip -1 > "$2.new"; mv "$2.new" "$2"; sha256sum "$2" | cut -d' ' -f1
