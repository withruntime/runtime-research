"""The page as Markdown, for AI assistants and anyone who reads without a browser. Made from the finished page itself, so the two cannot differ.

  python3 -I page/twin.py PAGE.html OUT.md
"""
import html.parser, re, sys


class Twin(html.parser.HTMLParser):
    """Headings, text, lists and tables. What only works by hand (the race, the map of dots, the squares, buttons) and drawings are left out: their numbers are in the tables."""
    SKIP, VOID = {"script", "style", "button", "select", "header", "figure"}, {"br", "input", "meta", "link", "img"}
    def __init__(s): super().__init__(); s.out, s.text, s.row, s.off, s.head = [], "", None, [], False
    def flush(s, before="", after="\n\n"):
        t = re.sub(r"\s+", " ", s.text).strip(); s.text = ""
        if t: s.out.append(before + t + after)
    def handle_starttag(s, tag, a):
        c = dict(a).get("class", "") or ""
        if tag == "br" and s.row is not None and not s.off: s.text += " " if s.text.rstrip().endswith(":") else "; "
        if tag in s.VOID: return
        if s.off or tag in s.SKIP or {"race", "map", "mx", "key", "why", "hand"} & set(c.split()): s.off.append(tag); return
        if tag == "tr": s.row = []
        elif tag == "code" and s.row is not None and s.text.strip(): s.text += "; "
        elif tag == "table": s.flush(); s.head = True
        elif tag == "b" and s.row is None: s.text += "**"
        elif tag == "small": s.text += " ("
        elif tag in ("h1", "h2", "p", "ul", "section", "div"): s.flush()
    def handle_endtag(s, tag):
        if tag in s.VOID: return
        if s.off:
            if tag == s.off[-1]: s.off.pop()
            return
        if tag in ("td", "th"): s.row.append(re.sub(r"\s+", " ", s.text).strip().replace("|", "\\|")); s.text = ""
        elif tag == "tr":
            s.out.append("| " + " | ".join(s.row) + " |\n")
            if s.head: s.out.append("|" + " --- |" * len(s.row) + "\n"); s.head = False
            s.row = None
        elif tag == "table": s.out.append("\n")
        elif tag == "b" and s.row is None: s.text += "**"
        elif tag == "small": s.text += ")"
        elif tag in ("h1", "h2"): s.flush("#" * int(tag[1]) + " ")
        elif tag == "li": s.flush("- ", "\n")
        elif tag == "ul": s.out.append("\n")
        elif tag == "summary": s.flush("### ")
        elif tag in ("p", "footer"): s.flush()
    def handle_data(s, d):
        if not s.off: s.text += d


page = open(sys.argv[1]).read(); body = page[page.index("<main>") + 6:page.index("</main>")]; parts = re.findall(r"<section.*?</section>|(?:(?!<section).)+", body, re.S)
parts = [p for p in parts if not re.search(r'<section class="race', p)]; facts = [p for p in parts if 'id="facts"' in p]  # the race goes; the facts come first, for who reads no further
t = Twin(); [t.feed(p) for p in [parts[0], *facts, *[p for p in parts[1:] if p not in facts]]]; t.flush()
open(sys.argv[2], "w").write(re.sub(r"\n{3,}", "\n\n", "".join(t.out)).strip() + "\n"); print(sys.argv[2], len("".join(t.out)) // 1024, "KB")
