const D = JSON.parse(document.getElementById("d").textContent), $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const say = (s) => (s >= 100 ? s.toFixed(0) + " s" : s >= 1 ? s.toFixed(1) + " s" : Math.round(s * 1000) + " ms"), still = matchMedia("(prefers-reduced-motion: reduce)").matches, sel = $("select");
let c = Object.keys(D.cases)[0], raf = 0;
const now = () => D.p[+sel.value], times = (p, k) => D.who.map((w) => p.s[k]?.[w]), whole = D.p.map((p, i) => [p, i]).filter(([p]) => D.who.every((w) => p.a[w] === "installed"));
function draw(at) {
  const t = times(now(), c), slow = Math.max(...t), quick = Math.min(...t);
  $$(".lane").forEach((l, i) => { const x = Math.min(at, t[i]); $(".b", l).style.transform = `scaleX(${x / t[i]})`; $(".v", l).textContent = say(at >= t[i] ? t[i] : at); l.classList.toggle("won", at >= t[i] && t[i] === quick); });
  if (at < slow) return false;
  const best = D.who[t.indexOf(quick)], worst = D.who[t.indexOf(slow)], k = Math.max(...Object.values(now().k));
  $(".note").textContent = `${now().n}, about ${k.toLocaleString("en")} packages: ${best} was done after ${say(quick)}, ${worst} ${(slow / quick).toFixed(1)} times later.`.replace("times later", "times as long"); return true;
}
function set() { cancelAnimationFrame(raf); $(".when").textContent = D.cases[c][1]; $$(".tabs button").forEach((b) => b.setAttribute("aria-selected", b.dataset.c === c)); mark(); $(".note").textContent = ""; draw(0); }
function go() { set(); if (still) return draw(1e9); const t0 = performance.now(), by = $(".sp input").checked ? 10000 : 1000; const f = (t) => { if (!draw(Math.max(0, t - t0) / by)) raf = requestAnimationFrame(f); }; raf = requestAnimationFrame(f); }
$$(".tabs button").forEach((b) => (b.onclick = () => { c = b.dataset.c; dots(); $(".sp input").checked = Math.max(...times(now(), c)) < 4; go(); })); $(".go").onclick = go; sel.onchange = go;
$(".any").onclick = () => { sel.selectedIndex = (sel.selectedIndex + 1 + Math.floor(Math.random() * (sel.length - 1))) % sel.length; go(); };
const mark = () => $$(".dots button").forEach((b) => b.classList.toggle("on", b.dataset.p === sel.value));
function dots() {
  const r = whole.map(([p, i]) => { const t = times(p, c), q = Math.min(...t); return [p, i, t.map((x) => x / q), t]; }), top = Math.max(2, ...r.flatMap((x) => x[2])), at = (x) => (Math.log(x) / Math.log(top)) * 100;
  $$(".dots").forEach((d) => {
    const w = D.who.indexOf(d.dataset.w), seen = []; d.textContent = "";
    for (const [p, i, x, t] of [...r].sort((a, b) => a[2][w] - b[2][w])) {
      const b = document.createElement("button"), left = at(x[w]); let y = 0;
      while (Math.abs(y) < 4 && seen.some(([l, u]) => u === y && Math.abs(l - left) < 1.2)) y = y > 0 ? -y : 1 - y;
      if (Math.abs(y) > 3) y = (i % 7) - 3;
      seen.push([left, y]); b.className = "b " + d.dataset.w; b.dataset.p = i; b.style.left = left + "%"; b.style.top = `calc(50% + ${y * 11}px)`;
      b.title = `${p.n}: ${D.who[w]} ${say(t[w])}` + (x[w] > 1 ? `, ${x[w].toFixed(1)} times as long as the fastest` : ", the fastest"); b.setAttribute("aria-label", b.title);
      b.onclick = () => { sel.value = i; go(); $("#race").scrollIntoView({ behavior: still ? "auto" : "smooth", block: "center" }); }; d.append(b);
    }
  });
  $(".ticks").innerHTML = [1, 2, 5, 10, 20, 50, 100, 200, 500].filter((x) => x <= top).map((x) => `<i style="left:${at(x)}%">${x === 1 ? "fastest" : x + "×"}</i>`).join(""); mark();
}
$$(".cells .c").forEach((b) => (b.onclick = b.onmouseenter = () => { $(".c.sel")?.classList.remove("sel"); b.classList.add("sel"); const p = D.p[+b.dataset.p], w = b.dataset.w, y = p.y[w], o = $(".why"); o.innerHTML = "<b></b><br><code></code>"; $("b", o).textContent = `${p.n} with ${w}: ${p.a[w]}${y ? ". " + y[0][0].toUpperCase() + y[0].slice(1) + "." : "."}`; $("code", o).textContent = y ? y[1].trim() : `The project uses ${p.l.join(" and ")}.`; }));
// At rest the race stands at the moment the first was done.
const mid = whole.map(([p, i]) => [Math.max(...times(p, c)), i]).sort((a, b) => a[0] - b[0]); sel.value = mid[Math.floor(mid.length / 2)][1]; dots(); set();
const t = times(now(), c), q = Math.min(...t); draw(q);
$(".note").textContent = `The moment ${D.who[t.indexOf(q)]} was done with ${now().n}. Still to go: ${t.map((x, i) => [D.who[i], x - q]).filter((x) => x[1] > 0).map(([w, x]) => `${w} ${say(x)}`).join(", ")}.`;
