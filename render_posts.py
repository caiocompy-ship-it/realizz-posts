"""Renderiza os carrosséis da Realizz em JPEG 1080x1350 a partir de posts.json."""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

NAVY = "#0B2D63"
GOLD = "#F2B705"
CREAM = "#F6F3EC"

CSS = f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1080px; height:1350px; font-family:'Inter Display','Inter',sans-serif; overflow:hidden; }}
.s {{ width:1080px; height:1350px; position:relative; padding:110px 96px; display:flex; flex-direction:column; }}
.cover {{ background:{NAVY}; color:#fff; justify-content:center; }}
.inner {{ background:{CREAM}; color:{NAVY}; justify-content:center; }}
.cta {{ background:{GOLD}; color:{NAVY}; justify-content:center; }}
.kicker {{ position:absolute; top:84px; left:96px; font-size:28px; font-weight:600; letter-spacing:4px; text-transform:uppercase; opacity:.85; }}
.cover .kicker {{ color:{GOLD}; }}
.h {{ font-weight:800; line-height:1.08; letter-spacing:-1.5px; }}
.cover .h {{ font-size:92px; }}
.inner .h {{ font-size:66px; }}
.cta .h {{ font-size:78px; }}
.h em {{ font-style:normal; color:{GOLD}; }}
.inner .h em {{ color:{NAVY}; background:linear-gradient(transparent 62%, {GOLD}88 62%); }}
.cta .h em {{ color:{NAVY}; text-decoration:underline; text-decoration-thickness:8px; text-underline-offset:10px; }}
.sub {{ margin-top:40px; font-size:38px; font-weight:500; line-height:1.35; opacity:.9; }}
.num {{ width:104px; height:104px; border-radius:52px; background:{GOLD}; color:{NAVY}; font-size:52px; font-weight:800;
        display:flex; align-items:center; justify-content:center; margin-bottom:56px; }}
.foot {{ position:absolute; bottom:72px; left:96px; right:96px; display:flex; justify-content:space-between; align-items:center;
         font-size:28px; font-weight:600; }}
.brand {{ font-size:38px; font-weight:800; letter-spacing:-0.5px; }}
.cover .brand span, .inner .brand span {{ color:{GOLD}; }}
.cta .brand span {{ color:#fff; }}
.swipe {{ opacity:.75; }}
.bar {{ position:absolute; left:0; top:0; width:20px; height:100%; background:{GOLD}; }}
"""


def fmt(text: str) -> str:
    text = (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", text).replace("\n", "<br>")


def slide_html(slide: dict, idx: int, total: int) -> str:
    kind = slide["kind"]
    brand = '<div class="brand">Realiz<span>z</span></div>'
    if kind == "cover":
        body = (f'<div class="kicker">{fmt(slide.get("kicker", "Realizz · Pederneiras"))}</div>'
                f'<div class="h">{fmt(slide["title"])}</div>'
                + (f'<div class="sub">{fmt(slide["sub"])}</div>' if slide.get("sub") else "")
                + f'<div class="foot">{brand}<div class="swipe">arraste →</div></div>')
    elif kind == "inner":
        num = f'<div class="num">{slide["num"]}</div>' if slide.get("num") else ""
        body = ('<div class="bar"></div>' + num + f'<div class="h">{fmt(slide["title"])}</div>'
                + (f'<div class="sub">{fmt(slide["sub"])}</div>' if slide.get("sub") else "")
                + f'<div class="foot">{brand}<div class="swipe">{idx}/{total}</div></div>')
    else:  # cta
        body = (f'<div class="h">{fmt(slide["title"])}</div>'
                + (f'<div class="sub">{fmt(slide["sub"])}</div>' if slide.get("sub") else "")
                + f'<div class="foot">{brand}<div>Siqueira Campos, 315 · Pederneiras</div></div>')
    return f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="s {kind}">{body}</div></body></html>'


def main(posts_json: str, out_dir: str) -> None:
    posts = json.loads(Path(posts_json).read_text(encoding="utf-8"))
    out = Path(out_dir)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1080, "height": 1350})
        for post in posts:
            d = out / post["slug"]
            d.mkdir(parents=True, exist_ok=True)
            total = len(post["slides"])
            for i, slide in enumerate(post["slides"], 1):
                page.set_content(slide_html(slide, i, total), wait_until="load")
                page.evaluate("document.fonts.ready")
                page.screenshot(path=str(d / f"{i:02d}.jpg"), type="jpeg", quality=92)
            print(post["slug"], total)
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
