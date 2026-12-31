# The files every pair works on, made once and kept in /srv/nt. Sourced by rig.sh.
K=/srv/nt; G=https://github.com; mkdir -p $K
[ -s $K/linux-version ] || curl -fsS -m 20 https://www.kernel.org/releases.json | python3 -I -c 'import json,sys; print(json.load(sys.stdin)["latest_stable"]["version"])' > $K/linux-version
V=$(cat $K/linux-version)
[ -d $K/linux ] || { rm -rf $K/linux.new; /usr/bin/git -c advice.detachedHead=false clone -q --depth 1 -b v$V $G/gregkh/linux $K/linux.new; mv $K/linux.new $K/linux; }
[ "$(stat -c %s $K/one-file 2>/dev/null)" = 30000000 ] || python3 -I - $K <<'P'
import pathlib, sys
k = pathlib.Path(sys.argv[1]); b = bytearray()
for f in sorted((k / "linux/drivers").rglob("*.c"), key=lambda p: str(p).encode()):
    b += f.read_bytes()
    if len(b) >= 30_000_000: break
(k / "one-file").write_bytes(b[:30_000_000])
P

# The small project: the first of study 1's lot, at the commit that study used, with its packages installed from its own lockfile, as on its authors' machines.
[ -d $K/small ] || { rm -rf $K/small.new $K/node; mkdir -p $K/small.new $K/node; curl -fsSL -m 100 https://nodejs.org/dist/v26.15.1/node-v26.15.1-linux-x64.tar.gz | tar -xz -C $K/node --strip-components=1
  (cd $K/small.new; g="/usr/bin/git -c advice.detachedHead=false"; $g init -q; $g fetch -q --depth 1 $G/cyntler/hamburger-react 70e43e5187fd30562561ddbf527f1c0e5cea901d; $g checkout -q FETCH_HEAD; PATH=$K/node/bin:$PATH npm ci --ignore-scripts --no-audit --no-fund --loglevel=error > $K/npm.log 2>&1); mv $K/small.new $K/small; }
