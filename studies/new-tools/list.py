"""Rule 2 of METHOD.md, the half about Ubuntu: every package of 24.04 whose own description says it does the work of one of the named commands. Read by hand after: each is kept or left out with a reason.

  for c in main universe; do curl -fsS -o DIR/$c.gz http://archive.ubuntu.com/ubuntu/dists/noble/$c/binary-amd64/Packages.gz; done; python3 -I list.py DIR
"""
import gzip,re,sys
d={}
for c in ('main','universe'):
    for b in gzip.open(f'{sys.argv[1]}/{c}.gz','rt').read().split('\n\n'):
        m=dict(re.findall(r'^(Package|Version|Description|Homepage): (.*)$',b,re.M))
        if 'Package' in m: d[m['Package']]=m
print(len(d))
# rule 2: whose own description says it does the work of one of the named commands
W=r"\b(grep|find|sed|sort|du|ls|wc|gzip|bzip2|xz|sha256sum|jq)\b"
for k,m in sorted(d.items()):
    t=m.get('Description','')
    if re.search(W,t,re.I) and re.search(r"parallel|fast|alternative|replacement|like|clone|modern|multi|compatible|implementation|improved|better|friendly|intuitive",t,re.I) and not re.match(r'(lib|python3-|golang-|node-|ruby-|r-|elpa-|perl|haskell|liblz|vim|emacs)',k) and not k.endswith(('-dev','-doc','-dbg')): print(k,m['Version'],'|',t[:110],'|',m.get('Homepage','')[:60])
