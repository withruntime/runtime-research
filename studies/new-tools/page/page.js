for (const box of document.querySelectorAll(".pairs")) {
  const tabs = [...box.querySelectorAll("[data-w]")], rows = [...box.querySelectorAll("[data-n]")], why = box.querySelector(".why"); let way = "A", sel;
  const say = () => { if (!sel) return; const p = D.p[sel.dataset.n], x = p[way], c = (t) => Object.assign(document.createElement("code"), { textContent: t }); why.replaceChildren(p.s, c(`${p.o}   ${x[3]}`), c(`${way === "A" ? p.n : p.f}   ${x[4]}`)); };
  const go = (w) => { way = w; for (const t of tabs) t.setAttribute("aria-selected", t.dataset.w === w); box.querySelector(".when").textContent = D.w[w];
    for (const r of rows) { const [css, side, v] = D.p[r.dataset.n][w], i = r.querySelector("i"); i.style.cssText = css; i.className = side; r.querySelector(".v").textContent = v; } say(); };
  for (const t of tabs) t.onclick = () => go(t.dataset.w);
  for (const r of rows) r.onclick = () => { sel?.classList.remove("sel"); sel = r; r.classList.add("sel"); say(); };
}
