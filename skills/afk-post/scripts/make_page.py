#!/usr/bin/env python3
"""Turn a week of posts into one page that works on a phone, offline.

python3 make_page.py posts.json my-week.html

posts.json:
{
  "title": "Your week",
  "lang": "en",
  "posts": [
    {"name": "The late-night call", "when": "Tuesday, 7pm", "where": "Instagram",
     "say": "Words to read aloud, one line per shot.\nNext line.",
     "show": "Hands on the bench\nThe finished chair",
     "screen": "Words on screen, one line per shot",
     "caption": "The text to paste under it"}
  ],
  "extras": [{"name": "Reply when someone asks the price", "text": "..."}],
  "words": {"copy": "Copy", "copied": "Copied", "read": "Teleprompter", "stop": "Close",
            "posted": "Posted", "see": "We see", "screen": "On screen", "say": "You say",
            "paste": "Paste this", "slower": "Slower", "faster": "Faster", "go": "Start", "pause": "Pause"}
}
"say", "show", "screen" and "caption" are each optional, but a post needs "say" or "caption".
"words" is optional; translate it when the person doesn't write in English.
"""
import html
import json
import re
import sys

WORDS = {"copy": "Copy", "copied": "Copied", "read": "Teleprompter", "stop": "Close",
         "posted": "Posted", "see": "We see", "screen": "On screen", "say": "You say",
         "paste": "Paste this", "slower": "Slower", "faster": "Faster", "go": "Start",
         "pause": "Pause"}

STYLE = """
:root{color-scheme:light dark;--bg:#fbfaf7;--card:#fff;--ink:#1d1d1b;--soft:#66645e;--line:#dedbd2;--go:#1f6b4a;--goink:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#171715;--card:#22221f;--ink:#f1efe9;--soft:#aaa79e;--line:#3a3934;--go:#7fd0aa;--goink:#10231a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui,sans-serif}
main{max-width:640px;margin:auto;padding:20px 16px 60px}h1{font-size:26px;line-height:1.2;margin:0 0 16px}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:0 0 16px}
h2{font-size:19px;line-height:1.3;margin:0}.when{color:var(--soft);margin:2px 0 12px}
h3{font-size:14px;color:var(--soft);margin:14px 0 4px;font-weight:600}
.shot{border-top:1px solid var(--line);padding:10px 0}.shot p{margin:0 0 4px}.tag{color:var(--soft);font-size:15px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;margin:0}
.row{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px;align-items:center}
button{font:inherit;min-height:44px;padding:8px 16px;border-radius:8px;border:1px solid var(--line);background:transparent;color:inherit}
button.main{background:var(--go);color:var(--goink);border-color:var(--go)}
button:focus-visible,input:focus-visible{outline:3px solid var(--go);outline-offset:2px}
label{display:flex;gap:8px;align-items:center;min-height:44px}input{width:22px;height:22px}
#reader{position:fixed;inset:0;background:#000;color:#fff;display:none;flex-direction:column}
#reader.on{display:flex}#lines{flex:1;overflow-y:auto;padding:30vh 24px 60vh;font-size:34px;line-height:1.35}
#lines p{margin:0 0 .8em}#bar{display:flex;flex-wrap:wrap;gap:8px;padding:12px;background:#111;justify-content:center}
#bar button{color:#fff;border-color:#555}
"""

SCRIPT = """
const W=JSON.parse(document.getElementById('words').textContent);
const KEY='posted:'+document.title;
let done={};try{done=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
document.querySelectorAll('input[data-n]').forEach(b=>{b.checked=!!done[b.dataset.n];
 b.onchange=()=>{done[b.dataset.n]=b.checked;try{localStorage.setItem(KEY,JSON.stringify(done))}catch(e){}}});
async function copy(t){try{await navigator.clipboard.writeText(t);return true}catch(e){}
 const a=document.createElement('textarea');a.value=t;a.style.position='fixed';a.style.opacity='0';
 document.body.appendChild(a);a.select();let ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();return ok}
document.querySelectorAll('button[data-copy]').forEach(b=>b.onclick=async()=>{
 const ok=await copy(document.getElementById(b.dataset.copy).textContent);
 if(ok){b.textContent=W.copied;setTimeout(()=>b.textContent=W.copy,1500)}});
const R=document.getElementById('reader'),L=document.getElementById('lines'),G=document.getElementById('go');
let speed=45,running=false,last=0,pos=0;
function show(on){running=on;G.textContent=on?W.pause:W.go;last=0;if(on){pos=L.scrollTop;requestAnimationFrame(step)}}
function step(t){if(!running)return;if(last){pos+=speed*(t-last)/1000;L.scrollTop=pos}last=t;
 if(L.scrollTop+L.clientHeight>=L.scrollHeight-1){show(false);return}requestAnimationFrame(step)}
document.querySelectorAll('button[data-read]').forEach(b=>b.onclick=()=>{L.replaceChildren();
 JSON.parse(b.dataset.read).forEach(x=>{const p=document.createElement('p');p.textContent=x;L.appendChild(p)});
 R.classList.add('on');L.scrollTop=0;show(false);G.focus()});
G.onclick=()=>show(!running);
document.getElementById('slow').onclick=()=>speed=Math.max(15,speed-10);
document.getElementById('fast').onclick=()=>speed=Math.min(150,speed+10);
function shut(){show(false);R.classList.remove('on')}
document.getElementById('shut').onclick=shut;
document.addEventListener('keydown',e=>{if(e.key==='Escape')shut()});
"""


def lines(text):
    return [x.strip() for x in str(text or "").split("\n") if x.strip()]


def build(data):
    posts = data.get("posts") or []
    if not posts:
        raise ValueError("there are no posts")
    w = {**WORDS, **(data.get("words") or {})}
    e = lambda x: html.escape(str(x), quote=True)
    out = []
    for n, p in enumerate(posts, 1):
        name = re.sub(r"^\d+[.)]\s*", "", str(p.get("name") or "").strip())
        say, show, screen = (lines(p.get(k)) for k in ("say", "show", "screen"))
        caption = str(p.get("caption") or "").strip()
        if not name:
            raise ValueError(f"post {n} has no name")
        if not say and not caption:
            raise ValueError(f"post {n} has nothing to say or paste")
        for label, got in (("show", show), ("screen", screen)):
            if say and got and len(got) != len(say):
                raise ValueError(f"post {n}: {len(say)} lines to say but {len(got)} in {label}")
        when = ", ".join(str(p[k]) for k in ("when", "where") if p.get(k))
        out.append(f"<section><h2>{n}. {e(name)}</h2><p class=when>{e(when)}</p>")
        for i in range(max(len(say), len(show), len(screen))):
            out.append("<div class=shot>")
            if i < len(say):
                out.append(f"<p>{e(say[i])}</p>")
            if i < len(show):
                out.append(f"<p class=tag>{e(w['see'])}: {e(show[i])}</p>")
            if i < len(screen):
                out.append(f"<p class=tag>{e(w['screen'])}: {e(screen[i])}</p>")
            out.append("</div>")
        if caption:
            out.append(f"<h3>{e(w['paste'])}</h3><pre id=c{n}>{e(caption)}</pre>")
        out.append("<div class=row>")
        if say:
            out.append(f'<button class=main data-read="{e(json.dumps(say, ensure_ascii=False))}">{e(w["read"])}</button>')
        if caption:
            out.append(f"<button data-copy=c{n}>{e(w['copy'])}</button>")
        out.append(f"<label><input type=checkbox data-n={n}>{e(w['posted'])}</label></div></section>")
    for n, x in enumerate(data.get("extras") or [], 1):
        out.append(f"<section><h2>{e(x['name'])}</h2><pre id=x{n}>{e(x['text'])}</pre>"
                   f"<div class=row><button data-copy=x{n}>{e(w['copy'])}</button></div></section>")
    title = e(data.get("title") or "Your week")
    words = json.dumps(w, ensure_ascii=False).replace("<", "\\u003c")
    return (f'<!doctype html><html lang="{e(data.get("lang") or "en")}"><head><meta charset=utf-8>'
            '<meta name=viewport content="width=device-width,initial-scale=1">'
            f"<title>{title}</title><style>{STYLE}</style></head><body><main><h1>{title}</h1>{''.join(out)}</main>"
            f"<div id=reader><div id=lines></div><div id=bar><button id=go>{e(w['go'])}</button>"
            f"<button id=slow>{e(w['slower'])}</button><button id=fast>{e(w['faster'])}</button>"
            f"<button id=shut>{e(w['stop'])}</button></div></div>"
            f"<script id=words type=application/json>{words}</script><script>{SCRIPT}</script></body></html>")


def main():
    if len(sys.argv) != 3:
        sys.exit("use: make_page.py posts.json my-week.html")
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            page = build(json.load(f))
    except (OSError, ValueError, KeyError) as err:
        sys.exit(f"Can't make the page: {err}")
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(page)
    print("made", sys.argv[2])


if __name__ == "__main__":
    main()
