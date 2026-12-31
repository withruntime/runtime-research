#!/bin/bash
# Lays the machine for the study: the four installers, a copy of npm's registry kept beside them, and one closed room per lane.
# Ubuntu 24.04, as root, 16 CPUs, on a machine that can be thrown away. Everything goes under $R.
set -eu
R=${R:-/srv/pm}; LANES=${LANES:-1}; RTT_MS=${RTT_MS:-10}; RATE=${RATE:-1gbit}
HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p $R/{tools,mirror,etc,out,log}; cd $R
. $HERE/versions.env
has() { local c; for c; do command -v $c >/dev/null || return 1; done; }
{ has nginx bwrap openssl ip tc iptables && ldconfig -p | grep -q libatomic.so.1; } || { apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends nginx-light bubblewrap openssl iproute2 iptables libatomic1 >/dev/null; }
systemctl disable --now nginx >/dev/null 2>&1 || true

# The installers, each exactly as its maker ships it.
[ -x tools/node/bin/node ] || { mkdir -p tools/node; curl -fsS https://nodejs.org/dist/v$NODE/node-v$NODE-linux-x64.tar.xz | tar xJ --strip-components 1 -C tools/node; }
if [ ! -e tools/done ]; then
  export PATH=$R/tools/node/bin:$PATH
  for t in npm:npm@$NPM pnpm:pnpm@$PNPM yarn:@yarnpkg/cli-dist@$YARN bun:@oven/bun-linux-x64@$BUN; do
    mkdir -p tools/${t%%:*}; (cd tools/${t%%:*}; echo '{"private":true}' > package.json; npm install --no-audit --no-fund --loglevel=error "${t#*:}")
  done
  touch tools/done
fi

# The mirror answers as npm's registry and Yarn's, by the same names and over HTTPS, so no installer has to be told it is there.
# A few projects also ask for a package straight from GitHub or from SheetJS's own site. Those names lead through the mirror too, unkept.
OTHER="github.com codeload.github.com api.github.com raw.githubusercontent.com cdn.sheetjs.com"
if [ ! -e etc/other ]; then
  openssl req -x509 -newkey rsa:2048 -nodes -days 365 -subj "/CN=study mirror" -keyout etc/ca.key -out etc/ca.pem 2>/dev/null
  openssl req -newkey rsa:2048 -nodes -subj "/CN=registry.npmjs.org" -keyout etc/key.pem -out etc/csr.pem 2>/dev/null
  openssl x509 -req -in etc/csr.pem -CA etc/ca.pem -CAkey etc/ca.key -days 365 -out etc/cert.pem -extfile <(echo "subjectAltName=DNS:registry.npmjs.org,DNS:registry.yarnpkg.com$(printf ',DNS:%s' $OTHER)") 2>/dev/null
  cat etc/ca.pem /etc/ssl/certs/ca-certificates.crt > etc/ca-all.pem; chmod 644 etc/*.pem; touch etc/other
fi
cat > etc/nginx.conf <<N
user root; worker_processes 4; worker_cpu_affinity auto 1111000000000000; error_log $R/log/nginx-error.log warn; pid $R/log/nginx.pid; worker_rlimit_nofile 65536;
events { worker_connections 8192; }
http {
  sendfile on; tcp_nopush on; keepalive_timeout 120; keepalive_requests 1000000; server_tokens off; resolver $(awk '/^nameserver/{print $2; exit}' /etc/resolv.conf) ipv6=off;
  log_format j '\$msec \$remote_addr \$status \$upstream_cache_status \$body_bytes_sent \$request_time \$server_protocol \$request_method \$uri'; access_log $R/log/access.log j buffer=256k flush=1s;
  proxy_cache_path $R/mirror levels=1:2 keys_zone=npm:300m max_size=45g inactive=3650d use_temp_path=off;
  map \$uri \$k { ~\.tgz\$ "tgz"; default "\$http_accept|\$http_accept_encoding"; }
  upstream npm { $(getent ahostsv4 registry.npmjs.org | awk '{print $1}' | sort -u | sed 's/.*/server &:443;/' | tr '\n' ' ') keepalive 64; }
  server {
    listen 443 ssl http2; server_name $OTHER; ssl_certificate $R/etc/cert.pem; ssl_certificate_key $R/etc/key.pem;
    location / { proxy_pass https://\$host\$request_uri; proxy_http_version 1.1; proxy_set_header Connection ""; proxy_ssl_server_name on; proxy_ssl_name \$host; proxy_buffering off; proxy_buffer_size 64k; proxy_buffers 16 64k; client_max_body_size 50m; }
  }
  server {
    listen 443 ssl http2 default_server; ssl_certificate $R/etc/cert.pem; ssl_certificate_key $R/etc/key.pem; ssl_session_cache shared:s:20m; default_type application/json;
    location /-/npm/v1/security/ { client_max_body_size 50m; return 200 '{}'; }
    location / {
      proxy_pass https://npm; proxy_http_version 1.1; proxy_set_header Connection ""; proxy_set_header Host registry.npmjs.org; proxy_ssl_server_name on; proxy_ssl_name registry.npmjs.org;
      proxy_set_header Accept-Encoding \$http_accept_encoding; proxy_cache npm; proxy_cache_key "\$request_uri|\$k"; proxy_cache_valid 200 301 302 404 3650d; proxy_ignore_headers Cache-Control Expires Set-Cookie Vary X-Accel-Expires;
      proxy_cache_lock on; proxy_cache_lock_timeout 120s; proxy_cache_lock_age 120s; proxy_max_temp_file_size 2048m; proxy_buffers 16 64k; proxy_buffer_size 64k; proxy_next_upstream error timeout http_502 http_503 http_429; proxy_next_upstream_tries 4;
    }
  }
}
N
[ -e log/nginx.pid ] && kill "$(cat log/nginx.pid)" 2>/dev/null && sleep 1 || true
nginx -c $R/etc/nginx.conf

# One room per lane: its own network, which leads to the mirror and nowhere else, $RATE wide and $RTT_MS ms there and back.
iptables -D INPUT -i pm+ -j PM 2>/dev/null || true; iptables -F PM 2>/dev/null || iptables -N PM
iptables -A PM -p tcp --dport 443 -j ACCEPT; iptables -A PM -j DROP; iptables -I INPUT -i pm+ -j PM; iptables -C FORWARD -i pm+ -j DROP 2>/dev/null || iptables -I FORWARD -i pm+ -j DROP
half=$(awk "BEGIN{print $RTT_MS/2}")
for i in $(seq 0 $((LANES - 1))); do
  ip netns del lane$i 2>/dev/null || true; ip link del pm$i 2>/dev/null || true; ip netns add lane$i
  ip link add pm$i type veth peer name eth0 netns lane$i; ip addr add 10.9.$i.1/24 dev pm$i; ip link set pm$i up
  ip -n lane$i addr add 10.9.$i.2/24 dev eth0; ip -n lane$i link set eth0 up; ip -n lane$i link set lo up
  tc qdisc add dev pm$i root netem delay ${half}ms rate $RATE limit 200000; ip netns exec lane$i tc qdisc add dev eth0 root netem delay ${half}ms rate $RATE limit 200000
  # The lane's disk is ext4 held in memory: the installs write terabytes in all, and a real drive would wear, fill and slow down under them.
  umount lane$i 2>/dev/null || true; umount ram$i 2>/dev/null || true; rm -rf lane$i; mkdir -p lane$i ram$i; mount -t tmpfs -o size=${LANE_GB:-13}g tmpfs ram$i
  truncate -s ${LANE_GB:-13}G ram$i/disk; mkfs.ext4 -q -m 0 -E lazy_itable_init=0,lazy_journal_init=0 ram$i/disk; mount -o loop,discard ram$i/disk lane$i; mkdir -p lane$i/{home,tmp,w}; printf '127.0.0.1 localhost\n10.9.%s.1 registry.npmjs.org registry.yarnpkg.com %s\n' $i "$OTHER" > etc/hosts$i; chown -R 4000:4000 lane$i
done
chmod 644 etc/ca.pem etc/ca-all.pem; printf 'root:x:0:0::/:/bin/sh\nstudy:x:4000:4000::/lane/home:/bin/sh\n' > etc/passwd; printf 'root:x:0:\nstudy:x:4000:\n' > etc/group; printf 'hosts: files\n' > etc/nsswitch.conf; : > etc/resolv.conf
cat > room.sh <<'N'
#!/bin/bash
# room.sh LANE CMD...: runs CMD in the lane's room: no secret, no other user's files, another user than root, CPUs 4*LANE to 4*LANE+3
R=$(cd "$(dirname "$0")" && pwd); i=$1; shift
exec ip netns exec lane$i taskset -c $((4 * i))-$((4 * i + 3)) bwrap --clearenv --unshare-pid --unshare-ipc --unshare-uts --die-with-parent --cap-add CAP_SETUID --cap-add CAP_SETGID \
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/sbin /sbin --proc /proc --dev /dev --perms 0755 --tmpfs /etc --perms 0755 --dir /etc/ssl --perms 0755 --dir /etc/ssl/certs \
  --ro-bind $R/etc/hosts$i /etc/hosts --ro-bind $R/etc/passwd /etc/passwd --ro-bind $R/etc/group /etc/group --ro-bind $R/etc/nsswitch.conf /etc/nsswitch.conf --ro-bind $R/etc/resolv.conf /etc/resolv.conf \
  --ro-bind $R/etc/ca.pem /etc/ca.pem --ro-bind $R/etc/ca-all.pem /etc/ssl/certs/ca-certificates.crt --ro-bind $R/tools /tools --ro-bind $R/projects /projects --ro-bind $R/study /study --bind $R/lane$i /lane --bind $R/lane$i/tmp /tmp \
  --chdir /lane --setenv PATH /tools/node/bin:/usr/bin:/bin --setenv HOME /lane/home --setenv LANE $i --setenv KEEP "${KEEP:-}" setpriv --reuid 4000 --regid 4000 --clear-groups --no-new-privs --inh-caps=-all --bounding-set=-all "$@"
N
# Pictures, films and models that a project carries are left out of the copies: no installer reads them, and one project holds 6 GB of them.
[ -d projects ] && find projects -type f -size +1M ! -name '*.json' ! -name '*.yaml' ! -name '*.yml' ! -name '*.lock' ! -name '*.lockb' ! -name '*.tgz' ! -name '*.tar.gz' ! -name '*.js' ! -name '*.cjs' ! -name '*.mjs' ! -name '*.patch' -delete
chmod +x room.sh; rm -rf study; mkdir study; cp $HERE/*.py $HERE/versions.env study/; mkdir -p projects
echo "LAID: $LANES lanes, $RATE, $RTT_MS ms"
