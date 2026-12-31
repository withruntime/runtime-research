#!/bin/bash
# rig.sh OUT   Everything study 2 runs on, as one OUT/rig.tar.gz: a clean Ubuntu 24.04 with every tool in it, Linux's source, the one file, bench.py. Prints its SHA-256.
# As root on Ubuntu 24.04. What is fetched is kept in /srv/nt, so a second call takes a minute. run.sh runs it, on a server with nothing else on it.
set -eu -o pipefail
H=$(cd "$(dirname "$0")" && pwd); OUT=$1; K=/srv/nt; R=$K/root; G=https://github.com; mkdir -p $K/bin $K/got "$OUT"
get() { [ -s $K/got/$1 ] || { curl -fsSL -m 150 -o $K/got/$1.new "$2"; mv $K/got/$1.new $K/got/$1; }; }
# Where a maker ships two builds for this kind of machine, the one for Ubuntu's own C library (gnu), as someone on Ubuntu would take; uutils' needs a newer Ubuntu than 24.04, so its other one.
one() { [ -x $K/bin/$1 ] || { get $1.pack "$G/$2"; T=$(mktemp -d); case $2 in *.tar.gz) tar -xzf $K/got/$1.pack -C $T; install "$(find $T -type f -name $1 | head -1)" $K/bin/$1 ;; *) install $K/got/$1.pack $K/bin/$1 ;; esac; rm -r $T; }; }
U=x86_64-unknown-linux-gnu
one rg BurntSushi/ripgrep/releases/download/16.0.0/ripgrep-16.0.0-$U.tar.gz & one fd sharkdp/fd/releases/download/v10.5.2/fd-v10.5.2-$U.tar.gz &
one eza eza-community/eza/releases/download/v0.23.5/eza_$U.tar.gz & one lsd lsd-rs/lsd/releases/download/v1.2.0/lsd-v1.2.0-$U.tar.gz &
one dust bootandy/dust/releases/download/v1.2.8/dust-v1.2.8-$U.tar.gz & one sd chmln/sd/releases/download/v1.1.0/sd-v1.1.0-$U.tar.gz &
one coreutils uutils/coreutils/releases/download/0.13.0/coreutils-0.13.0-x86_64-unknown-linux-musl.tar.gz & one bat sharkdp/bat/releases/download/v0.27.0/bat-v0.27.0-$U.tar.gz &
one choose theryangeary/choose/releases/download/v1.3.7/choose-$U & one gojq itchyny/gojq/releases/download/v0.12.21/gojq_v0.12.21_linux_amd64.tar.gz &
one b3sum BLAKE3-team/BLAKE3/releases/download/1.8.9/b3sum_linux_x64_bin & { get ack.pack https://beyondgrep.com/ack-v3.10.0; install $K/got/ack.pack $K/bin/ack; } &
get base.tar.gz https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/ubuntu-base-24.04.4-base-amd64.tar.gz & get ugrep.tar.gz $G/Genivia/ugrep/archive/refs/tags/v7.8.5.tar.gz &
wait
. $H/files.sh > /dev/null; for t in rg fd eza lsd dust sd coreutils bat choose gojq b3sum ack; do $K/bin/$t --version > /dev/null || { echo "$t does not start" >&2; exit 1; }; done
[ -x $K/bin/ugrep ] || { T=$(mktemp -d); tar -xzf $K/got/ugrep.tar.gz -C $T --strip-components=1; (cd $T && ./build.sh > $K/ugrep.log 2>&1); install $T/bin/ugrep $K/bin/ugrep; rm -r $T; }
if [ ! -d $R ]; then
  rm -rf $R.new; mkdir $R.new; tar -xzf $K/got/base.tar.gz -C $R.new; cp /etc/resolv.conf $R.new/etc/resolv.conf; mount --bind /dev $R.new/dev; trap 'umount $R.new/dev 2> /dev/null || :' EXIT
  chroot $R.new sh -c 'export DEBIAN_FRONTEND=noninteractive; apt-get -qq update && apt-get -qq install -y --no-install-recommends python3 perl jq pigz bzip2 lbzip2 pbzip2 xz-utils pixz silversearcher-ag libpcre2-8-0 zlib1g libbz2-1.0 liblzma5 liblz4-1 libzstd1 libbrotli1 > /dev/null && apt-get clean'
  umount $R.new/dev; mv $R.new $R
fi
rm -rf $R/nt; mkdir -p $R/nt; cp $K/bin/* $R/usr/local/bin/; cp $H/*.py $H/*.json $R/nt/; cp $K/one-file $K/linux-version $R/nt/; cp -a $K/small $R/nt/small
python3 -I -c 'import json,random; r=random.Random(1); print(json.dumps([{"id":i,"name":"%08x"%r.getrandbits(32),"tags":["%x"%r.getrandbits(16) for _ in range(3)],"at":{"x":r.random(),"y":r.random()}} for i in range(200000)]))' > $R/nt/records.json
python3 -I -c 'import random; r=random.Random(2); [print("%x:%x:%x:%x"%tuple(r.getrandbits(40) for _ in range(4))) for _ in range(500000)]' > $R/nt/table
tar -C $K --exclude=./root/tmp/* -cf - root linux | gzip -1 > "$OUT/rig.tar.gz.new"; mv "$OUT/rig.tar.gz.new" "$OUT/rig.tar.gz"; sha256sum "$OUT/rig.tar.gz" | cut -d' ' -f1; ls -la "$OUT/rig.tar.gz" >&2
