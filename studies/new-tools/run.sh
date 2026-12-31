# run.sh RIG.tar.gz OUT.jsonl PAIRS RUNS [NAME...]   Runs pairs of a pack that rig.sh, larger.sh or newest.sh made, on this machine, as root. PAIRS is a .json of the pack by its name without the end: pairs, pairs-small, pairs-larger, pairs-newest.
set -eu
[ $# -ge 4 ] || { sed -n 1p "$0"; exit 2; }
rig=$(realpath "$1") out=$(realpath -m "$2") pairs=$3 runs=$4 own=$(mktemp -d /var/tmp/new-tools.XXXXXX) at=
shift 4
trap 'cd /; [ -z "$at" ] || umount -l "$at"/dev/shm "$at"/dev/null "$at"/proc 2> /dev/null; rm -rf --one-file-system "$own"' EXIT
trap 'exit 143' TERM INT
tar -xzf "$rig" -C "$own"; at=$own/root
# One thread of each core, as in the study, and 16 of them at most.
cpus=$(python3 -c 'import glob, os
first, may = {}, os.sched_getaffinity(0)
for t in glob.glob("/sys/devices/system/cpu/cpu[0-9]*/topology"):
    n, read = int(t.split("/")[5][3:]), lambda f: int(open(f"{t}/{f}").read())
    if n in may and read("physical_package_id") == 0: k = read("core_id"); first[k] = min(n, first.get(k, n))
print(",".join(map(str, sorted(first.values())[:16])))')
mkdir -p "$at/proc" "$at/dev/shm" "$at/sys/devices/system/cpu"; cat /sys/devices/system/cpu/online > "$at/sys/devices/system/cpu/online"; : > "$at/dev/null"
mount -t proc proc "$at/proc"; mount --bind /dev/null "$at/dev/null"; mount -t tmpfs -o size=12g tmpfs "$at/dev/shm"
mkdir "$at/dev/shm/nt"; cp -a "$own/linux" "$at/dev/shm/nt/linux"
cp "$at"/nt/one-file "$at"/nt/table "$at"/nt/records.json "$at/dev/shm/nt/"
taskset -c "$cpus" chroot "$at" /usr/bin/env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/tmp TO=/dev/shm/answer sh -c 'cd /nt; python3 -I bench.py "$0.json" raw.jsonl "$@"' "$pairs" "$runs" "$@"
mv "$at/nt/raw.jsonl" "$out"
