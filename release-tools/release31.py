"""Add the 3.1 editorial release to the checksum-pinned 3.0.x build.
Original HTML is preserved byte-for-byte except for two additive insertions.
No external assets, scripts, trackers or rights grants are introduced.
"""
import argparse
import functools
import html
import http.server
import json
import re
from pathlib import Path
import threading

TRACKS = (
    ("01", "Living Bone", "bLhQXMGM47I", "Consciousness, conflict and the human–machine threshold."),
    ("02", "I Choose Life", "2PeOLXQXbIs", "Love, vulnerability and the freedom to remain oneself."),
    ("03", "Seek the Supermind", "nYa2w-JcMfI", "Love, memory, identity and the search for answers within ourselves."),
)
QUOTE = "It's a beautiful song, and I think it would fit Radio Hybrid well."
ATTRIBUTION = "Dietmar | Radio Hybrid, 11 December 2026."
NOTICE = "Personal preliminary editorial impression; not a formal endorsement or confirmation of radio airplay."
RADIO = "https://www.radio-hybrid.de/"
CHANNEL = "https://www.youtube.com/@alexliminalai"
RIGHTS = ("Music generated with Google Gemini (Lyria); creative direction: Alex Lim. "
          "Listening links are provided for review only. Commercial licensing rights remain under clarification. "
          "No additional permission to broadcast, reuse or license the recordings is granted.")
CSS = """
#liminal31, .liminal31-press {box-sizing:border-box;color:#edf2f7;background:#10141c;font:16px/1.65 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;overflow-wrap:anywhere}
#liminal31 *, .liminal31-press * {box-sizing:border-box}
#liminal31 {position:relative;z-index:0;width:100%;padding:clamp(24px,5vw,64px) clamp(16px,5vw,48px)}
#liminal31 .l31-inner,.liminal31-press .l31-inner {width:100%;max-width:1100px;margin:0 auto}
#liminal31 .l31-eyebrow,.liminal31-press .l31-eyebrow {color:#b4c6df;letter-spacing:.15em;font-size:.78rem;text-transform:uppercase;font-weight:700}
#liminal31 h2,.liminal31-press h1 {font-size:clamp(1.7rem,5vw,2.7rem);line-height:1.15;margin:12px 0;color:#fff}
#liminal31 h3,.liminal31-press h2 {font-size:1.25rem;margin:24px 0 12px;color:#fff}
#liminal31 p,.liminal31-press p {margin:8px 0 16px}
#liminal31 a,.liminal31-press a {color:#c3dfff;text-decoration:underline;text-underline-offset:.2em}
#liminal31 a:focus-visible,.liminal31-press a:focus-visible {outline:3px solid #fff;outline-offset:4px}
#liminal31 .l31-grid,.liminal31-press .l31-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:16px;margin:24px 0}
#liminal31 .l31-track,.liminal31-press .l31-track {padding:20px;border:1px solid #49566b;border-radius:12px;background:#1a2230;min-width:0}
#liminal31 .l31-track h3,.liminal31-press .l31-track h3 {font-size:1.15rem;line-height:1.35;margin:8px 0;color:#fff}
#liminal31 .l31-track a,.liminal31-press .l31-track a {display:inline-flex;align-items:center;min-height:44px;font-weight:600}
#liminal31 blockquote,.liminal31-press blockquote {margin:16px 0;padding:16px 20px;border-left:3px solid #b4c6df;background:#1a2230;font-size:1.12rem}
#liminal31 .l31-editorial-card {max-width:760px;margin:0;padding:clamp(16px,3vw,24px);border:1px solid #49566b;border-radius:12px;background:#1a2230}
#liminal31 .l31-editorial-card blockquote {margin:12px 0;padding:4px 16px}
#liminal31 .l31-editorial-card .l31-note {margin-bottom:0}
#liminal31 .l31-note,.liminal31-press .l31-note {color:#c3ccd9;font-size:.9rem}
#liminal31 .l31-cta,.liminal31-press .l31-cta {display:inline-flex;align-items:center;min-height:44px;padding:8px 18px;border:1px solid #b4c6df;border-radius:8px;margin:8px 8px 8px 0;font-weight:600}
.liminal31-press {margin:0;padding:clamp(20px,5vw,60px)}
@media print {.liminal31-press,.liminal31-press .l31-track,.liminal31-press blockquote{background:#fff!important;color:#111!important;border-color:#aaa!important}.liminal31-press *{color:#111!important}.liminal31-press .l31-grid{display:block}.liminal31-press .l31-track{break-inside:avoid;margin:10px 0}.liminal31-press .l31-cta{display:none}}
""".strip()

def esc(s):
    return html.escape(s, quote=True)

def tracks():
    return '<div class="l31-grid">' + ''.join(
        f'<article class="l31-track"><div class="l31-eyebrow">Chapter {num}</div>'
        f'<h3>{esc(title)}</h3><p>{esc(desc)}</p>'
        f'<a href="https://www.youtube.com/watch?v={video}">Listen to {esc(title)} on YouTube</a></article>'
        for num, title, video, desc in TRACKS
    ) + '</div>'

def editorial():
    return ('<h3>Editorial Feedback</h3><blockquote>“' + esc(QUOTE) +
            '”</blockquote><p>' + esc(ATTRIBUTION) + ' <a href="' + RADIO +
            '">Official Radio Hybrid website</a></p><p class="l31-note">' + esc(NOTICE) + '</p>')

def living_bone_editorial():
    byline = esc(ATTRIBUTION).replace(
        "Radio Hybrid", f'<a href="{RADIO}">Radio Hybrid</a>', 1
    )
    return ('<section aria-labelledby="l31-editorial-title">'
            '<h3 id="l31-editorial-title">Editorial Feedback</h3>'
            '<figure class="l31-editorial-card">'
            '<div class="l31-eyebrow">Living Bone</div>'
            '<blockquote>“' + esc(QUOTE) + '”</blockquote>'
            '<figcaption><p>' + byline + '</p>'
            '<p class="l31-note">' + esc(NOTICE) + '</p></figcaption>'
            '</figure></section>')

def section():
    return ('<section id="liminal31" lang="en" aria-labelledby="liminal31-title" data-release="3.1.0">'
            '<div class="l31-inner"><div class="l31-eyebrow">LIMINAL MUSIC · Release 3.1</div>'
            '<h2 id="liminal31-title">Beyond the Threshold</h2>'
            '<p>Alex Lim — three chapters exploring the boundary between human and artificial intelligence.</p>'
            '<h3>Official listening catalogue</h3>' + tracks() + living_bone_editorial() +
            '<p><a class="l31-cta" href="./press-kit-3.1.html">Press Kit 3.1</a>'
            f'<a class="l31-cta" href="{CHANNEL}">Official YouTube channel</a></p>'
            '<p class="l31-note">' + esc(RIGHTS) + '</p></div></section>')

def press():
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Alex Lim — LIMINAL MUSIC | Press Kit 3.1</title>'
            '<link rel="stylesheet" href="./liminal31.css"></head><body class="liminal31-press">'
            '<main class="l31-inner"><div class="l31-eyebrow">Electronic press kit · 16 December 2026</div>'
            '<h1>Alex Lim — LIMINAL MUSIC</h1><p>Beyond the Threshold</p>'
            '<h2>Artist profile</h2><p>LIMINAL MUSIC is a cinematic music project exploring consciousness, '
            'love, memory and human identity in the age of artificial intelligence. '
            'Alex Lim leads the creative direction, with AI-assisted music production.</p>'
            '<h2>Official releases</h2>' + tracks() + editorial() +
            '<h2>Credits and permissions</h2><p>' + esc(RIGHTS) + '</p>'
            '<h2>Official links</h2><p><a href="./">LIMINAL MUSIC website</a> · '
            f'<a href="{CHANNEL}">Alex Lim on YouTube</a></p>'
            '<p class="l31-note">Editorial review and collaboration enquiries are welcome. '
            'Print or save this page as a PDF using your browser.</p>'
            '<p><a class="l31-cta" href="./#liminal31">Back to the release catalogue</a></p>'
            '</main></body></html>')

def apply(root):
    index = root / "index.html"
    raw = index.read_bytes().decode("utf-8")
    assert raw.count("</head>") == 1 and raw.count("</body>") == 1, "Unexpected HTML structure"
    assert 'id="liminal31"' not in raw, "Release already applied"
    link = '<link rel="stylesheet" href="./liminal31.css">'
    fragment = section()
    patched = raw.replace("</head>", link + "</head>", 1).replace("</body>", fragment + "</body>", 1)
    assert patched.replace(link, "", 1).replace(fragment, "", 1) == raw, "Unexpected baseline changes"
    for filename in ("liminal31.css", "press-kit-3.1.html"):
        assert not (root / filename).exists(), "Refusing to overwrite existing asset"
    (root / "liminal31.css").write_text(CSS, encoding="utf-8")
    (root / "press-kit-3.1.html").write_text(press(), encoding="utf-8")
    index.write_bytes(patched.encode("utf-8"))
    print("PASS: additive 3.1 content; original index preserved; no original assets replaced")

def qa(root):
    from playwright.sync_api import expect, sync_playwright
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root.parent))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}/{root.name}/"
    results = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for width in (320, 390, 768, 1440):
                page = browser.new_page(viewport={"width": width, "height": 844})
                errors, bad = [], []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("response", lambda r: bad.append(r.url) if r.url.startswith(base) and r.status >= 400 else None)
                response = page.goto(base, wait_until="networkidle")
                assert response and response.ok, "Site failed to load"
                page.locator("h1").first.wait_for()
                panel = page.locator("#liminal31")
                assert panel.count() == 1 and panel.is_visible(), "Release panel missing"
                header = page.locator("header")
                listen = header.get_by_role("link", name=re.compile(r"^Listen$", re.I))
                assert listen.get_attribute("href") == "#liminal31"
                if listen.is_visible():
                    listen.click()
                    page.wait_for_url("**/#liminal31")
                    expect(panel.get_by_role("heading", name="Official listening catalogue")).to_be_in_viewport()

                menu = header.get_by_role("button", name="Open navigation")
                nav = header.get_by_role("navigation", name="Main navigation")
                def open_navigation():
                    if menu.is_visible():
                        menu.click()
                    expect(nav).to_be_visible()

                page.goto(base, wait_until="networkidle")
                open_navigation()
                nav.get_by_role("link", name=re.compile(r"^Music$", re.I)).click()
                page.wait_for_url("**/#liminal31")
                expect(panel.get_by_role("heading", name="Official listening catalogue")).to_be_in_viewport()

                panel.scroll_into_view_if_needed()
                assert panel.get_by_role("heading", name="Seek the Supermind", exact=True).is_visible()
                assert panel.locator("blockquote").inner_text() == "“" + QUOTE + "”"
                assert panel.get_by_text(ATTRIBUTION, exact=False).is_visible()
                assert panel.get_by_text(NOTICE, exact=True).is_visible()
                editorial_region = panel.get_by_role("region", name="Editorial Feedback")
                editorial_card = editorial_region.locator("figure")
                expect(editorial_card).to_have_count(1)
                expect(editorial_card.get_by_text("Living Bone", exact=True)).to_be_visible()
                expect(editorial_card.locator("figcaption")).to_contain_text(ATTRIBUTION)
                assert editorial_card.get_by_role("link", name="Radio Hybrid", exact=True).get_attribute("href") == RADIO
                expect(editorial_card.locator("img")).to_have_count(0)
                for _, title, video, _ in TRACKS:
                    assert panel.get_by_role("link", name=f"Listen to {title} on YouTube").get_attribute("href") == f"https://www.youtube.com/watch?v={video}"
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Homepage overflow"
                panel.get_by_role("link", name="Press Kit 3.1").click()
                page.wait_for_url("**/press-kit-3.1.html")
                page.goto(base, wait_until="networkidle")
                open_navigation()
                nav.get_by_role("link", name=re.compile(r"^Press$", re.I)).click()
                page.wait_for_url("**/press-kit-3.1.html")
                assert page.get_by_role("heading", name="Alex Lim — LIMINAL MUSIC", exact=True).is_visible()
                assert page.locator("blockquote").inner_text() == "“" + QUOTE + "”"
                assert page.get_by_text(ATTRIBUTION, exact=False).is_visible()
                assert page.get_by_text(NOTICE, exact=True).is_visible()
                for _, title, video, _ in TRACKS:
                    assert page.get_by_role("link", name=f"Listen to {title} on YouTube").get_attribute("href") == f"https://www.youtube.com/watch?v={video}"
                assert page.get_by_text(RIGHTS, exact=True).is_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Press kit overflow"
                page.get_by_role("link", name="Back to the release catalogue").click()
                page.wait_for_url("**/#liminal31")
                assert page.locator("#liminal31").is_visible()
                assert not errors and not bad, (errors, bad)
                results.append({"width":width, "homepage":True,"catalogue":True,"editorial":True,"press_kit":True,"return_link":True,"navigation":True,"overflow":False,"errors":errors,"bad_responses":bad})
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        (root.parent / "release31-qa.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--qa", action="store_true")
    args = parser.parse_args()
    (qa if args.qa else apply)(args.root.resolve())
