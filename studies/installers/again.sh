#!/bin/bash
# The runs that readers of the page led to (method, 34 to 36, 41 and 42). As root, on the machine of the count, after run.sh and checks.sh.
set -e -o pipefail
cd "$(dirname "$0")"; export R=${R:-/srv/pm} LANES=1; O=$R/out
names() { python3 -I - "$1" data/results.json <<'P'
import json, sys
for p in json.load(open(sys.argv[2]))["each"]:
    if sys.argv[1] == "conflict" and p["why"].get("npm", {}).get("reason") == "two packages want different versions of a third": print(p["project"] + "=npm")
    if sys.argv[1] == "four" and all(a == "installed" for a in p["answer"].values()): print(p["project"])
P
}
export RATE=1gbit RTT_MS=10; bash setup.sh | tail -1; wc -l < $R/log/access.log > $O/again-skip
KEEP=legacy python3 -I drive.py fill 3 1 npm-legacy $(names conflict)
KEEP=state ONLY=Yarn python3 -I drive.py count 3 1 yarn-state $(names four)
ONLY=Yarn python3 -I drive.py count 3 1 yarn-no-cache SBoudrias/Inquirer.js drl990114/MarkFlowy graphile/worker
export RATE=100mbit RTT_MS=40; bash setup.sh | tail -1; python3 -I drive.py count 3 1 slow-network $(names four)
echo "AGAIN DONE"
