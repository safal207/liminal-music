"""Add 3.2 video gallery to the tested 3.1 build; no third-party player or rights grants."""
import argparse
import functools
import hashlib
import http.server
from pathlib import Path
import shutil
import threading
import json
import agent34

MEDIA = Path(__file__).resolve().parent / "media"
VIDEOS = (
    ("living-bone", "Living Bone", "Full music video · 2:58", "living-bone.mp4", "living-poster.jpg", 178.004, 960, 540, "4284bd8c2318ada2a3ec63a781041297f07aee9cf773147b1fe5dba18228ccf6"),
    ("seek-supermind", "Seek the Supermind", "Within Your Heart · 17-second teaser", "seek-teaser.mp4", "seek-poster.jpg", 17, 720, 1280, "45a5fa848e4e2e8c168fcad4a0e41e9014b343ac0867975577231f0171cfabde"),
    ("living-square", "Living Bone — Square Edition", "Square visual edition · 3:02 · English subtitles", "living-square.mp4", "living-square-poster.jpg", 181.933333, 1024, 1024, "9d10901031c652e171f4fc4cd51ecaa4ad8caa7227a7f81248a3341b5f78bec8"),
)
CAPTIONS = {"living-square": ("living-square.vtt", "c348e4d220d274201af90d3e414772cd6f708393e174d826506508fdb217cd6e")}
CSS = """
#liminal32 {box-sizing:border-box;width:100%;padding:clamp(24px,5vw,64px) clamp(16px,5vw,48px);background:#10141c;color:#edf2f7;font:16px/1.6 system-ui,sans-serif}
#liminal32 * {box-sizing:border-box}
#liminal32 .l32-inner {width:100%;max-width:1100px;margin:0 auto}
#liminal32 .l32-label {text-transform:uppercase;letter-spacing:.15em;font-size:.78rem;color:#b4c6df}
#liminal32 h2 {font-size:clamp(1.7rem,5vw,2.7rem);line-height:1.15;color:white;margin:12px 0}
#liminal32 h3 {color:white;font-size:1.25rem;margin:14px 0 4px}
#liminal32 .l32-grid {display:grid;grid-template-columns:minmax(0,1.8fr) minmax(0,1fr);gap:20px;align-items:start;margin:24px 0}
#liminal32 article:nth-child(3) {grid-column:1/-1;width:100%;max-width:560px;justify-self:center}
#liminal32 article {border:1px solid #49566b;background:#1a2230;border-radius:12px;padding:14px;min-width:0}
#liminal32 video {display:block;width:100%;height:auto;max-height:70vh;background:#090e17;border-radius:8px;object-fit:contain}
#liminal32 video:focus-visible {outline:3px solid white;outline-offset:3px}
#liminal32 .l32-note {color:#c3ccd9;font-size:.9rem}
#liminal32 a {color:#c3dfff;text-decoration:underline}
@media(max-width:680px){#liminal32 .l32-grid {grid-template-columns:minmax(0,1fr)} #liminal32 article:last-child video {max-height:65vh}}
""".strip()

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def apply(root):
    index = root / "index.html"
    raw = index.read_text(encoding="utf-8")
    assert raw.count("</head>") == raw.count("</body>") == 1
    assert 'id="liminal31"' in raw and 'id="liminal32"' not in raw
    target = root / "video-gallery"
    assert not target.exists()
    target.mkdir()
    parts = sorted(MEDIA.glob("living-bone.part*"))
    assert [p.name for p in parts] == [f"living-bone.part{i:02}" for i in range(12)]
    with (target / "living-bone.mp4").open("wb") as out:
        for part in parts:
            with part.open("rb") as src:
                shutil.copyfileobj(src, out)
    for name in ("seek-teaser.mp4","seek-poster.jpg","living-poster.jpg"):
        shutil.copyfile(MEDIA / name, target / name)
    import io
    import zipfile
    square_parts = sorted(MEDIA.glob("living-square.zip.part*"))
    assert [p.name for p in square_parts] == [f"living-square.zip.part{i:02}" for i in range(9)]
    archive = b"".join(p.read_bytes() for p in square_parts)
    assert hashlib.sha256(archive).hexdigest() == "c20498722ddbac97da00114b50b9555e3f8c8a6ee71f53021fa037581f673380"
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        names = ("living-square.mp4","living-square-poster.jpg","living-square.vtt")
        assert sorted(z.namelist()) == sorted(names)
        for name in names:
            (target / name).write_bytes(z.read(name))
    for _, _, _, filename, poster, _, _, _, checksum in VIDEOS:
        assert sha(target / filename) == checksum, f"Corrupt media: {filename}"
        assert (target / poster).read_bytes().startswith(b"\xff\xd8")
    assert sha(target / "living-square-poster.jpg") == "df142617db3a8a52a7670dbd999265330e1987c35654bcb0c5df1f6e68810fb5"
    for filename, checksum in CAPTIONS.values():
        assert sha(target / filename) == checksum and (target / filename).read_text(encoding="utf-8").startswith("WEBVTT")
    cards = []
    for key, title, caption, filename, poster, _, width, height, _ in VIDEOS:
        track = ""
        if key in CAPTIONS:
            track = f'<track kind="subtitles" src="./video-gallery/{CAPTIONS[key][0]}" srclang="en" label="English" default>'
        cards.append(f'<article><video id="{key}-player" controls playsinline preload="none" width="{width}" height="{height}" style="aspect-ratio:{width}/{height}" poster="./video-gallery/{poster}" aria-label="{title} — {caption}"><source src="./video-gallery/{filename}" type="video/mp4">{track}Your browser does not support MP4 video.</video><h3>{title}</h3><p class="l32-note">{caption}</p></article>')
    fragment = ('<section id="liminal32" data-release="3.3.0" lang="en" aria-labelledby="liminal32-title"><div class="l32-inner">'
                '<div class="l32-label">LIMINAL MUSIC · Visuals 3.3</div><h2 id="liminal32-title">Music videos &amp; teasers</h2>'
                '<p>Visual editions of the existing LIMINAL MUSIC compositions. No new music releases.</p>'
                '<div class="l32-grid">' + ''.join(cards) + '</div>'
                '<p class="l32-note">AI-assisted music and visuals. Creative direction: Alex Lim. '
                'Viewing only; no additional permission to broadcast, reuse or license the recordings is granted.</p>'
                '<p><a href="#liminal31">Back to the official catalogue</a> · <a href="./press-kit-3.1.html">Press Kit 3.1</a> · <a href="./ai/">Text catalogue for AI agents</a></p></div></section>')
    # Reserve the first viewport until React mounts; the appended static sections
    # must not flash above the application and then move below it.
    link = ('<style id="l32-layout-stability">body > #root:empty{min-height:100vh}</style>'
            '<noscript><style>body > #root:empty{min-height:0}</style></noscript>'
            '<link rel="stylesheet" href="./video-gallery/gallery.css">'
            '<link rel="describedby" href="./llms.txt">'
            '<link rel="alternate" type="text/markdown" href="./ai/index.md">')
    patched = raw.replace("</head>", link + "</head>", 1).replace("</body>", fragment + "</body>", 1)
    assert patched.replace(link,"",1).replace(fragment,"",1) == raw
    index.write_text(patched, encoding="utf-8")
    (target / "gallery.css").write_text(CSS,encoding="utf-8")
    agent34.build(root, VIDEOS)
    print("PASS: verified media SHA-256, intact 3.1 HTML, three gallery entries (not additional releases)")

def check(base, report):
    from playwright.sync_api import sync_playwright
    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        # Simulate the initial HTML before the JS bundle mounts. The catalogue
        # must already be below the viewport, preventing its initial flash.
        initial = browser.new_page(viewport={"width":390,"height":844})
        initial.route("**/*", lambda route: route.abort() if route.request.resource_type == "script" else route.continue_())
        response = initial.goto(base,wait_until="load")
        assert response and response.ok
        assert initial.locator("#root:empty").count() == 1
        assert initial.evaluate("document.querySelector('#liminal31').getBoundingClientRect().top >= innerHeight - 1"), "Catalogue flashes in first viewport before React mounts"
        initial.close()
        agent = browser.new_page(viewport={"width":390,"height":844}, java_script_enabled=False)
        response = agent.goto(base+"ai/",wait_until="load")
        assert response and response.ok
        assert agent.locator("h1").inner_text() == "LIMINAL MUSIC — Beyond the Threshold"
        assert agent.locator("script,img,video,audio,iframe").count()==0
        assert agent.locator("article").count()==6
        for key in ("llms.txt","llms-full.txt","ai/index.md","ai/catalog.json","sitemap.xml"):
            res=agent.request.get(base+key)
            assert res.ok and len(res.body())<32000,key
        data=agent.request.get(base+"ai/catalog.json").json()
        assert len(data["tracks"])==3 and len(data["visual_editions"])==3
        assert data["visual_editions"][2]["subtitles"]["cue_count"]==35
        assert "No additional permission" in data["rights_notice"]
        assert agent.request.get(base+"llms.txt").text().startswith("# LIMINAL MUSIC")
        assert agent.request.get(base+"ai/index.md").text().startswith("# LIMINAL MUSIC")
        assert agent34.BASE+"ai/" in agent.request.get(base+"sitemap.xml").text()
        agent.close()
        print("PASS: agent text catalogue and discovery resources; no JavaScript or embedded media")
        for width in (320,390,768,1440):
            page = browser.new_page(viewport={"width":width,"height":844})
            errors, bad = [], []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("response", lambda r: bad.append(r.url) if r.url.startswith(base) and r.status >= 400 else None)
            resp = page.goto(base,wait_until="domcontentloaded")
            assert resp and resp.ok
            page.locator("h1").first.wait_for()
            catalogue = page.locator("#liminal31")
            assert catalogue.locator(".l31-track").count() == 3
            assert catalogue.get_by_role("heading",name="Seek the Supermind",exact=True).is_visible()
            assert catalogue.locator("blockquote").inner_text() == "“It's a beautiful song, and I think it would fit Radio Hybrid well.”"
            assert catalogue.get_by_text("Dietmar | Radio Hybrid, 11 December 2026.",exact=False).is_visible()
            assert catalogue.get_by_text("Personal preliminary editorial impression; not a formal endorsement or confirmation of radio airplay.",exact=True).is_visible()
            gallery = page.locator("#liminal32")
            assert gallery.get_by_role("link",name="Text catalogue for AI agents").get_attribute("href")=="./ai/"
            assert gallery.locator("video").count() == 3 and gallery.is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            media = []
            for key, title, _, filename, poster, duration, w, h, _ in VIDEOS:
                video = gallery.locator(f"#{key}-player")
                video.scroll_into_view_if_needed()
                assert video.is_visible()
                assert video.get_attribute("preload") == "none"
                assert video.get_attribute("autoplay") is None
                assert video.get_attribute("controls") is not None
                assert video.locator("source").get_attribute("src") == "./video-gallery/"+filename
                poster_response = page.request.get(base+"video-gallery/"+poster)
                assert poster_response.ok and poster_response.headers.get("content-type","").startswith("image/")
                if key in CAPTIONS:
                    track = video.locator("track")
                    assert track.count() == 1 and track.get_attribute("src") == "./video-gallery/"+CAPTIONS[key][0]
                    assert track.get_attribute("srclang") == "en"
                    captions_response = page.request.get(base+"video-gallery/"+CAPTIONS[key][0])
                    assert captions_response.ok and captions_response.text().startswith("WEBVTT")
                # Verify real decoding and playback at a mobile and desktop viewport.
                if width in (390, 1440):
                    video.evaluate("(v) => {v.muted=true; v.load();}")
                    page.wait_for_function("(id) => { const v=document.getElementById(id); return v.readyState>=1 || !!v.error; }",arg=key+"-player",timeout=30000)
                    info = video.evaluate("(v)=>({duration:v.duration,width:v.videoWidth,height:v.videoHeight,error:v.error?.message??null})")
                    assert info["error"] is None and abs(info["duration"]-duration)<1 and info["width"]==w and info["height"]==h,info
                    if key in CAPTIONS:
                        video.evaluate("(v)=>{v.textTracks[0].mode='showing'}")
                        page.wait_for_function("(id)=>document.getElementById(id).textTracks[0].cues?.length>0",arg=key+"-player",timeout=20000)
                        info["subtitle_cues"] = video.evaluate("(v)=>v.textTracks[0].cues.length")
                    video.evaluate("(v)=>v.play()")
                    page.wait_for_function("(id)=>document.getElementById(id).currentTime>0.4",arg=key+"-player",timeout=20000)
                    video.evaluate("(v)=>v.pause()")
                    media.append({"title":title,"metadata":info,"playback":"PASS"})
            catalogue.get_by_role("link",name="Press Kit 3.1").click()
            page.wait_for_url("**/press-kit-3.1.html")
            assert page.locator(".l31-track").count()==3
            assert page.locator("blockquote").inner_text()=="“It's a beautiful song, and I think it would fit Radio Hybrid well.”"
            assert not errors and not bad,(errors,bad)
            results.append({"width":width,"status":resp.status,"catalogue":3,"editorial":True,"press_kit":True,"gallery":3,"overflow":False,"errors":errors,"media":media})
            page.close()
        browser.close()
    report.write_text(json.dumps(results,indent=2),encoding="utf-8")
    print(json.dumps(results,indent=2))

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",nargs="?",type=Path)
    p.add_argument("--qa",action="store_true")
    p.add_argument("--url")
    p.add_argument("--report",type=Path,default=Path("release32-qa.json"))
    a=p.parse_args()
    if a.url:
        check(a.url.rstrip("/")+"/",a.report)
    elif a.qa:
        root=a.root.resolve()
        server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root.parent)))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            check(f"http://127.0.0.1:{server.server_port}/{root.name}/",a.report)
        finally:
            server.shutdown()
            server.server_close()
    else:
        apply(a.root.resolve())
