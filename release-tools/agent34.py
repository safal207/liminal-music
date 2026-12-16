"""Generate the text-only, discoverable official agent catalogue. No scripts or rights grants."""
import html
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from release31 import TRACKS, QUOTE, ATTRIBUTION, NOTICE, RADIO, CHANNEL, RIGHTS

BASE = "https://safal207.github.io/liminal-music/"
SUMMARY = "LIMINAL MUSIC — Beyond the Threshold is a cinematic AI-assisted music project by Alex Lim exploring consciousness, love, memory and human identity in the age of artificial intelligence."
FAQ = [
    ("Who is Alex Lim?", "Alex Lim leads creative direction for LIMINAL MUSIC."),
    ("How is the music produced?", "Music is generated with Google Gemini (Lyria), under the creative direction of Alex Lim."),
    ("How many compositions are in the official catalogue?", "Three: Living Bone, I Choose Life, and Seek the Supermind. Visual editions are not additional compositions."),
    ("Is radio airplay confirmed?", "No. The Radio Hybrid quote records a preliminary personal editorial impression, not a formal endorsement or confirmation of airplay."),
    ("Can the recordings be licensed or reused?", RIGHTS),
    ("Where can partners enquire?", "See the official website, press kit and YouTube channel. Editorial review and collaboration enquiries are welcome."),
]
def e(s): return html.escape(str(s), quote=True)

def build(root, videos):
    tracks = [{"id": n, "title": title, "description": desc, "listen": "https://www.youtube.com/watch?v="+vid}
              for n,title,vid,desc in TRACKS]
    visual = [{"id": key,"title": title,"description": caption,"url": BASE+"video-gallery/"+filename,
               "duration_seconds":duration,"width":w,"height":h}
              for key,title,caption,filename,poster,duration,w,h,checksum in videos]
    for v in visual:
        if v["id"] == "living-square":
            v["subtitles"] = {"language":"en","url":BASE+"video-gallery/living-square.vtt","cue_count":35}
    data = {"schema_version":"1.0","name":"LIMINAL MUSIC","artist":"Alex Lim","tagline":"Beyond the Threshold",
            "description":SUMMARY,"language":"en","official_website":BASE,"channel":CHANNEL,
            "press_kit":BASE+"press-kit-3.1.html","tracks":tracks,"visual_editions":visual,
            "editorial_feedback":{"track":"Living Bone","quote":QUOTE,"attribution":ATTRIBUTION,"source":RADIO,"qualification":NOTICE},
            "rights_notice":RIGHTS,"faq":[{"question":q,"answer":a} for q,a in FAQ]}
    dest=root/"ai"
    dest.mkdir(exist_ok=False)
    (dest/"catalog.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    md = ["# LIMINAL MUSIC — Beyond the Threshold", "", "> "+SUMMARY, "", "## Official compositions"]
    for t in tracks: md += ["",f'- [{t["title"]}]({t["listen"]}): {t["description"]}']
    md += ["","## Visual editions","","These are visual editions of existing compositions, not new music releases."]
    for v in visual:
        md += ["",f'- [{v["title"]}]({v["url"]}): {v["description"]}.']
        if "subtitles" in v: md += [f'  - [English subtitles (35 cues)]({v["subtitles"]["url"]})']
    md += ["","## Editorial feedback", "",f'Living Bone: “{QUOTE}” — {ATTRIBUTION}',NOTICE, f'[Radio Hybrid]({RADIO})', "", "## Credits and permissions","",RIGHTS,"","## Frequently asked questions"]
    for q,a in FAQ: md += ["",f"### {q}","",a]
    md += ["","## Official sources","",f"- [Website]({BASE})",f"- [Press kit]({data['press_kit']})",f"- [YouTube channel]({CHANNEL})",f"- [JSON catalogue]({BASE}ai/catalog.json)"]
    full="\n".join(md)+"\n"
    (dest/"index.md").write_text(full,encoding="utf-8")
    (root/"llms-full.txt").write_text(full,encoding="utf-8")
    (root/"llms.txt").write_text(f"""# LIMINAL MUSIC

> {SUMMARY}

Three official compositions; visual editions are not new releases. English-language reference information for discovery and editorial review.

## Official reference
- [Text-only artist and release catalogue]({BASE}ai/): profile, compositions, visual editions, FAQ and permissions.
- [Markdown catalogue]({BASE}ai/index.md): same reference without HTML.
- [JSON catalogue]({BASE}ai/catalog.json): structured metadata.
- [Press kit]({BASE}press-kit-3.1.html): original editorial context.
- [Official website]({BASE}): music and video playback.
- [Official YouTube channel]({CHANNEL}): artist channel.

## Rights
{RIGHTS}
""",encoding="utf-8")
    body = f'<h1>LIMINAL MUSIC — Beyond the Threshold</h1><p>{e(SUMMARY)}</p><p>Official text-only reference for AI agents, search engines and human readers.</p><h2>Official compositions</h2>'
    for t in tracks: body += f'<article><h3>{e(t["title"])}</h3><p>{e(t["description"])}</p><p><a href="{e(t["listen"])}">Listen on YouTube</a></p></article>'
    body += '<h2>Visual editions</h2><p>Visual editions of existing compositions, not additional music releases.</p>'
    for v in visual:
        body += f'<article><h3>{e(v["title"])}</h3><p>{e(v["description"])}</p><p><a href="{e(v["url"])}">Video file</a></p>'
        if "subtitles" in v: body += f'<p><a href="{e(v["subtitles"]["url"])}">English WebVTT subtitles (35 cues)</a></p>'
        body += '</article>'
    body += f'<h2>Editorial feedback — Living Bone</h2><blockquote>{e(QUOTE)}</blockquote><p>{e(ATTRIBUTION)} <a href="{e(RADIO)}">Radio Hybrid</a></p><p>{e(NOTICE)}</p><h2>Credits and permissions</h2><p>{e(RIGHTS)}</p><h2>FAQ</h2>'
    for q,a in FAQ: body += f'<h3>{e(q)}</h3><p>{e(a)}</p>'
    body += f'<h2>Official sources</h2><ul><li><a href="{BASE}">Website</a></li><li><a href="{e(data["press_kit"])}">Press kit</a></li><li><a href="{e(CHANNEL)}">YouTube channel</a></li><li><a href="./index.md">Markdown</a></li><li><a href="./catalog.json">JSON catalogue</a></li><li><a href="../llms.txt">LLM index</a></li></ul>'
    (dest/"index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Alex Lim — LIMINAL MUSIC | Official text catalogue</title><meta name="description" content="{e(SUMMARY)}"><link rel="canonical" href="{BASE}ai/"><link rel="alternate" type="text/markdown" href="./index.md"><link rel="alternate" type="application/json" href="./catalog.json"><link rel="describedby" href="../llms.txt"><style>body{{font:17px/1.65 system-ui,sans-serif;max-width:76ch;margin:2rem auto;padding:0 1rem;overflow-wrap:anywhere}}a{{color:#0645ad}}h1,h2,h3{{line-height:1.3}}</style></head><body><main>{body}</main></body></html>',encoding="utf-8")
    # Keep any existing sitemap entries. Project Pages cannot control origin-root robots.txt.
    sitemap=root/"sitemap.xml"
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns)
    if sitemap.exists():
        tree=ET.parse(sitemap)
        top=tree.getroot()
        assert top.tag==f"{{{ns}}}urlset", "Unexpected sitemap format"
    else:
        top=ET.Element(f"{{{ns}}}urlset")
        tree=ET.ElementTree(top)
    present={el.text for el in top.iter(f"{{{ns}}}loc")}
    for url in (BASE,BASE+"press-kit-3.1.html",BASE+"ai/"):
        if url not in present:
            ET.SubElement(ET.SubElement(top,f"{{{ns}}}url"),f"{{{ns}}}loc").text=url
    tree.write(sitemap,encoding="utf-8",xml_declaration=True)
    print("PASS: text-only AI catalogue, Markdown, JSON, llms.txt and sitemap")
