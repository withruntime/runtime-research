#!/bin/bash
# newest.sh RIG.tar.gz OUT.tar.gz   The pack of larger.sh with the newest release of every old command in /opt/newest beside Ubuntu's, as METHOD.md promised. Built from its maker's own release with the maker's own settings, on Ubuntu 24.04. Prints its SHA-256.
# sha256sum gets OpenSSL as Ubuntu's has; without it, it would be a slower program than anyone on Ubuntu has. jq is the file its makers ship.
set -eu -o pipefail
H=$(cd "$(dirname "$0")" && pwd); B=/srv/nt/newest; T=$(mktemp -d /dev/shm/newest.XXXX); trap 'rm -rf "$T"' EXIT; mkdir -p "$B/got" "$B/bin"
if [ ! -e "$B/done" ]; then
  apt-get install -y -qq gcc make xz-utils libssl-dev > /dev/null
  last() { curl -fsSL -m 60 "https://ftp.gnu.org/gnu/$1/" | grep -oE "$1-[0-9.]+\.tar\.[gx]z" | sort -uV | tail -1; }
  : > "$B/versions"; build() { # NAME TARBALL URL WHERE_THE_PROGRAMS_ARE CONFIGURE...
    local n=$1 f=$2 u=$3 p=$4; shift 4; [ -s "$B/got/$f" ] || curl -fsSL -m 150 -o "$B/got/$f" "$u"; mkdir "$T/$n"; tar -xf "$B/got/$f" -C "$T/$n" --strip-components=1
    (cd "$T/$n" && FORCE_UNSAFE_CONFIGURE=1 ./configure -q "$@" > log 2>&1 && make -s -j4 >> log 2>&1) || { tail -5 "$T/$n/log" >&2; exit 1; }
    for x in $p; do install "$T/$n/$x" "$B/bin/"; done; echo "$n $f $(sha256sum "$B/got/$f" | cut -d' ' -f1)" >> "$B/versions"; }
  for n in grep findutils sed gzip coreutils; do
    f=$(last $n); case $n in grep) p=src/grep ;; findutils) p=find/find ;; sed) p=sed/sed ;; gzip) p=gzip ;; coreutils) p="src/ls src/du src/cat src/cut src/sort src/wc src/sha256sum" ;; esac
    build $n "$f" "https://ftp.gnu.org/gnu/$n/$f" "$p" $([ $n = coreutils ] && echo --with-openssl=yes)
  done
  latest() { basename "$(curl -fsSL -m 60 -o /dev/null -w '%{url_effective}' "https://github.com/$1/releases/latest")"; }
  v=$(latest tukaani-project/xz); build xz "xz-${v#v}.tar.gz" "https://github.com/tukaani-project/xz/releases/download/$v/xz-${v#v}.tar.gz" src/xz/xz --disable-shared
  v=$(latest jqlang/jq); curl -fsSL -m 100 -o "$B/bin/jq" "https://github.com/jqlang/jq/releases/download/$v/jq-linux-amd64"; chmod +x "$B/bin/jq"; echo "jq $v $(sha256sum "$B/bin/jq" | cut -d' ' -f1)" >> "$B/versions"
  touch "$B/done"
fi
cat "$B/versions" >&2; tar -xzf "$1" -C "$T"; mkdir -p "$T/root/opt/newest"; cp "$B"/bin/* "$T/root/opt/newest/"; cp "$B/versions" "$T/root/nt/newest-versions"
for x in "$T"/root/opt/newest/*; do n=$(basename "$x"); chroot "$T/root" "/opt/newest/$n" --version 2>&1 | head -1 >&2; done
cp "$H"/bench.py "$H"/pack.py "$H"/pairs-newest.json "$T/root/nt/"; tar -C "$T" -cf - root linux | gzip -1 > "$2.new"; mv "$2.new" "$2"; sha256sum "$2" | cut -d' ' -f1
