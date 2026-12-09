"""Turn the listing text in docs/printables_listing.md (between the two --- lines) into
docs/printables_description.html. Open that in a browser, select all and copy, then paste
into the Printables description box: headings, lists, bold and links keep their format.
Handles only what the listing uses: #/##/### headings, paragraphs, - lists (one nested
level), **bold**, `code` and <url> links."""
import html, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "docs", "printables_listing.md")
OUT = os.path.join(HERE, "..", "docs", "printables_description.html")


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"&lt;(https?://[^&\s]+)&gt;", r'<a href="\1">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def convert(lines):
    out, para, items = [], [], []          # items: [(depth, text)]

    def flush():
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para))); para.clear()
        if items:
            out.append("<ul>")
            for i, (d, t) in enumerate(items):
                nxt = items[i + 1][0] if i + 1 < len(items) else 0
                out.append("<li>" + inline(t))
                if nxt > d:
                    out.append("<ul>")
                elif nxt < d:
                    out.append("</li></ul></li>")
                else:
                    out.append("</li>")
            out.append("</ul>"); items.clear()

    for ln in lines:
        m = re.match(r"^(#{1,3}) (.*)", ln)
        b = re.match(r"^( *)- (.*)", ln)
        if m:
            flush(); n = len(m.group(1)) + 1; out.append("<h%d>%s</h%d>" % (n, inline(m.group(2)), n))
        elif b:
            if para:
                flush()
            items.append((1 if len(b.group(1)) >= 2 else 0, b.group(2)))
        elif not ln.strip():
            flush()
        elif items:                       # continuation of a list item
            d, t = items[-1]; items[-1] = (d, t + " " + ln.strip())
        else:
            para.append(ln.strip())
    flush()
    return out


def main():
    text = open(SRC, encoding="utf-8").read().splitlines()
    cuts = [i for i, l in enumerate(text) if l.strip() == "---"]
    if len(cuts) < 2:
        sys.exit("need the listing between two --- lines")
    body = convert(text[cuts[0] + 1:cuts[1]])
    page = ("<!doctype html><html><head><meta charset='utf-8'><title>Printables description</title>"
            "<style>body{font-family:sans-serif;max-width:760px;margin:2em auto;line-height:1.45}</style>"
            "</head><body>\n" + "\n".join(body) + "\n</body></html>\n")
    tmp = OUT + ".tmp"
    open(tmp, "w", encoding="utf-8").write(page)
    os.replace(tmp, OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
