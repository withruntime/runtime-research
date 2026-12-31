"""Fetches the projects of a draw again, each at the very commit we used:  python3 -I fetch.py draw.json PROJECTS_DIR [OWNER/NAME...]"""
import json, os, subprocess, sys
keep, into = [d for d in json.load(open(sys.argv[1])) if d["why"] == "kept" and (not sys.argv[3:] or d["name"] in sys.argv[3:])], os.path.abspath(sys.argv[2])
env = {**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0"}
for d in keep:
    at = f"{into}/{d['name'].replace('/', '__')}"
    if os.path.exists(at + "/package.json"): continue
    subprocess.run(["rm", "-rf", at]); os.makedirs(at); git = lambda *a: subprocess.run(["git", "-C", at, *a], env=env, check=True)
    git("init", "-q"); git("fetch", "-q", "--depth", "1", f"https://github.com/{d['name']}", d["commit"]); git("checkout", "-q", "FETCH_HEAD")
    if os.path.exists(at + "/.gitmodules"): subprocess.run(["git", "-C", at, "-c", "url.https://github.com/.insteadOf=git@github.com:", "submodule", "update", "-q", "--init", "--recursive", "--depth", "1"], env=env)  # parts kept in other repositories
    subprocess.run(["rm", "-rf", at + "/.git"]); print(d["name"], flush=True)
