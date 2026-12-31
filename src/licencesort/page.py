"""The demo page: typed licences with the telling lines marked, each with a luggage tag."""
from html import escape

CSS = """
*{box-sizing:border-box}body{margin:0;background:#e9e4da;color:#26221c;font:17px/1.6 'Gill Sans','Gill Sans Nova',Lato,'Trebuchet MS',sans-serif}
main{max-width:1040px;margin:auto;padding:48px 22px 72px}h1{font-size:clamp(32px,6vw,54px);line-height:1.08;margin:0 0 16px;font-weight:700}h2{font-size:27px;margin:60px 0 10px}p{max-width:68ch;margin:0 0 16px}
.lic{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:26px;margin:28px 0 40px;align-items:start}
pre{margin:0;background:#fffdf8;border:1px solid #cfc6b4;padding:22px 24px;font:14.5px/1.65 'Courier Prime','Courier New',Courier,monospace;white-space:pre-wrap;overflow-wrap:anywhere}mark{color:inherit;padding:1px 0}
.open mark{background:#bfe8b8}.share mark{background:#ffe27a}.limits mark{background:#ffc2b0}
.tag{background:#fff;border-radius:26px 26px 6px 6px;padding:42px 22px 18px;position:relative;border-top:10px solid}.tag:before{content:"";position:absolute;top:10px;left:50%;margin-left:-9px;width:18px;height:18px;border-radius:50%;background:#e9e4da;border:2px solid #b3a88f}
.open .tag{border-color:#3d8b37}.share .tag{border-color:#c79a00}.limits .tag{border-color:#c8492b}.tag b{display:block;font-size:22px;line-height:1.2;margin-bottom:6px}.tag p{font-size:15.5px;line-height:1.45;margin:0 0 10px}.tag ul{margin:0 0 10px;padding-left:18px;font-size:15px;line-height:1.45}
.bar{display:grid;grid-template-columns:150px 1fr 56px;gap:10px;align-items:center;margin:7px 0;max-width:640px}.bar i{height:20px;background:#a59a83;display:block}.bar.us i{background:#2f5d8a}.bar.us{font-weight:700}.bar span:last-child{text-align:right;font-variant-numeric:tabular-nums}h3{margin:26px 0 8px;font-size:18px}
.small{font-size:15px;color:#554d40}@media(max-width:760px){.lic{grid-template-columns:minmax(0,1fr)}.tag{order:-1}pre{padding:16px}.bar{grid-template-columns:118px 1fr 52px}}
"""
NAME = {"open": "Open use", "share back": "Share back", "limits": "Limits on use", "other": "Other agreement"}


def page(d: list[dict], got: list[dict], m: dict) -> str:
    cards = []
    for x, r in zip(d, got):
        text = escape(x["text"])
        for s, _ in r["why"]:
            text = text.replace(escape(s), f"<mark>{escape(s)}</mark>", 1)
        clues = "".join(f"<li>{escape(c)}</li>" for c in dict.fromkeys(c for _, cs in r["why"] for c in cs))
        cards.append(f'<section class="lic {r["broad"].split()[0]}"><pre>{text}</pre><div class="tag"><b>{NAME[r["broad"]]}</b><p>{escape(r["means"][0].upper() + r["means"][1:])}.</p><p>Most likely kind: <strong>{escape(r["kind"])}</strong>{"" if r["sure"] else ". <strong>Not sure:</strong> read it yourself"}.</p><ul>{clues}</ul></div></section>')
    s, o = m["score"], m["called_open"]
    pc = lambda v: f"{100 * v:.0f}%"
    bar = lambda n, v, us="": f'<div class="bar {us}"><span>{n}</span><i style="width:{100 * v:.1f}%"></i><span>{pc(v)}</span></div>'
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>licencesort: what kind of licence is this?</title><style>{CSS}</style><main>
<h1>What kind of licence is this?</h1>
<p>Software comes with legal small print. Well-known licences are easy to look up. licencesort reads the unusual ones, says what kind each seems to be, and marks the lines that show it.</p>
<h2>Four made-up licences, sorted</h2>{''.join(cards)}
<h2>How often is it right?</h2>
<p>Tested on {m['licences']} real licences from {m['families']} families it had never seen. A family is every licence from one owner, plus near copies.</p>
<h3>Open use, share back, limits or other</h3>{bar('Closest known', s['broad_nearest'])}{bar('licencesort', s['broad'], 'us')}{bar('When it is sure', s['broad_sure'], 'us')}
<h3>The exact kind, out of ten</h3>{bar('Closest known', s['kind_nearest'])}{bar('licencesort', s['kind'], 'us')}{bar('In its top two', s['top_two'], 'us')}
<p style="margin-top:22px">“Closest known” copies the kind of the most similar licence. licencesort is sure about {pc(s['sure'])} of the texts, and says “not sure” on the rest.</p>
<p><strong>The mistake to watch for:</strong> it called {o['all'][0]} licences open, and {o['all'][1]} of them really had limits on use. Among the {o['sure'][0]} it was sure about, that happened {o['sure'][1]} times.</p>
<p class="small">This is a first sorting, not legal advice. No language model runs here: it is a small set of word weights in plain Python. The right answers are the categories given by the maintainers of ScanCode LicenseDB. Data: ScanCode LicenseDB, copyright nexB Inc. and others, CC BY 4.0.</p>
</main></html>"""
