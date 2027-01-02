#!/usr/bin/env python3
"""Writes every page of getopenthumb.com. Run it from this folder: python3 build.py

The words for the feature pages live in this file. The diary, privacy and 404 pages keep their
own words between <main> and </main>; this only refreshes the header and footer around them."""
import html, json, pathlib, re

V = "6"
ROOT = pathlib.Path(__file__).parent
CUES = json.loads((ROOT / "audio/cues.json").read_text())
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSdSu2fDvBdELVkYpnv1FsP7Asqjum_5kDo0Yf93szemLbvY4g/formResponse"
MENU = [("people", "People"), ("projects", "Projects"), ("tasks", "Tasks"), ("voice", "Voice"), ("listening", "Listening"), ("sensors", "Sensors"), ("battery", "Battery"), ("setup", "Setup")]


def head(title, desc, path, extra=""):
    url = f"https://getopenthumb.com/{path}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="https://getopenthumb.com/img/share4.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A man’s hand slides a slim black phone into his pocket.">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1b1b1d">{extra}
<link rel="icon" href="/img/mark.svg" type="image/svg+xml"><link rel="icon" href="/img/favicon2.png" type="image/png"><link rel="apple-touch-icon" href="/img/apple2.png">
<link rel="preload" href="/fonts/figtree.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css?v={V}">
<script>document.documentElement.classList.add("js")</script>
<script defer src="/site.js?v={V}"></script>
<script defer src="/analytics.js?v=3"></script>
</head>"""


def header(here):
    links = "".join(f'<a href="/{p}/"{" aria-current=page" if p == here else ""}>{n}</a>' for p, n in MENU)
    return f"""<header class="wrap top">
  <a class="brand" href="/"><img src="/img/mark.svg" width="30" height="30" alt="">OpenThumb</a>
  <nav class="wide" aria-label="Main">{links}</nav>
  <details class="menu"><summary>Menu</summary><nav aria-label="Menu">{links}</nav></details>
</header>"""


def join(n, where):
    return f"""<form class="join" action="{FORM}" method="post" target="_blank">
  <input type="hidden" name="entry.1096117255" value="I want one ({where} page, no answer yet)">
  <input type="hidden" name="entry.2018671413" value="Sent from getopenthumb.com">
  <label for="mail{n}">Your email</label>
  <div class="line"><input id="mail{n}" type="email" name="entry.495024765" autocomplete="email" required maxlength="200" placeholder="you@example.com"><button class="btn" type="submit">I want one</button></div>
  <p class="err" role="alert" hidden></p>
  <p class="note">Coming soon. No money now. I’ll email you when it’s ready.</p>
</form>"""


def picture(name, alt):
    return f"""<picture><source media="(max-width:1023px)" srcset="/img/{name}-phone.webp"><img class="art" src="/img/{name}.webp" width="1920" height="1087" fetchpriority="high" alt="{alt}"></picture>"""


def play(clip, label, note):
    c = CUES[clip]
    cues = html.escape(json.dumps(c["cues"], ensure_ascii=False, separators=(",", ":")))
    return f"""<div class="playrow">
  <button class="play" type="button" id="play" aria-describedby="play-note"><span class="tip" aria-hidden="true"></span><span class="lab">{label}</span></button>
  <p id="play-note">{note}</p>
</div>
<audio id="audio" preload="none" src="/audio/{clip}.mp3" data-title="{c['title']}" data-cues="{cues}"></audio>
<noscript><audio controls preload="none" src="/audio/{clip}.mp3"></audio></noscript>"""


def talk(lines, cls=""):
    out = "".join(f'<p class="{w}" data-a="{i}">{t}</p>' for w, i, t in lines)
    return f'<section class="talk {cls}" aria-label="What it sounds like"><div class="wrap m">{out}</div></section>'


FOOT = """<footer>
  <div class="wrap">
    <nav aria-label="Footer">""" + "".join(f'<a href="/{p}/">{n}</a>' for p, n in MENU) + """<a href="/diary/">What works today</a><a href="/privacy/">Privacy</a></nav>
    <p>OpenThumb is a project by <a href="https://amplifylabsai.com/">Amplify Labs AI</a>, built on <a href="https://omamobile.org">Omamobile</a>. Thank you to <a href="https://github.com/derekross">Derek Ross</a>, who leads it, to <a href="https://github.com/adrienlacombe">Adrien Lacombe</a> for work on this Pixel, and to everyone who contributes. OpenClaw is its own project and has nothing to do with this one.</p>
  </div>
</footer>
</body>
</html>
"""
BAR = '<div class="bar" id="bar" hidden><button type="button" id="toggle">Pause</button><p id="caption"></p></div>'


def last(where, title="Want it in your pocket?", extra=""):
    return f'<section class="last" id="ask"><div class="wrap"><div><h2>{title}</h2>{join(2, where)}</div>{extra}</div></section>'


def page(path, title, desc, hero, body, nxt=None, end=None):
    more = ""
    if nxt:
        more = f'<a class="next" href="/{nxt[0]}/"><span class="wrap"><span>{nxt[1]}</span><strong>{nxt[2]}</strong></span></a>'
    doc = head(title, desc, f"{path}/" if path else "") + f"""
<body>
<a class="skip" href="#main">Skip to content</a>
{hero}
{body}
{end if end is not None else last(path)}
{more}
</main>
{BAR}
{FOOT}"""
    f = ROOT / path / "index.html"
    f.parent.mkdir(exist_ok=True)
    f.write_text(doc)


def hero(here, h1, lead, inner="", art="", cls=""):
    return f"""<main id="main">
<div class="hero {cls}">
{art}
{header(here)}
<div class="wrap pitch"><h1>{h1}</h1><p class="lead">{lead}</p>{inner}</div>
</div>"""


# ---------------------------------------------------------------- home
SAYS = [
    ("people", "People", "“That’s Hank by the door. His daughter just started at Michigan State.”"),
    ("projects", "Projects", "“The permit came through. Lansing is waiting on you to pick a color.”"),
    ("tasks", "Tasks", "“You’ve got ten things today. I can do six of them.”"),
    ("voice", "Voice", "“Move my two o’clock, tell the crew, and get me a table at six.”"),
    ("listening", "Listening", "“You told Ray he’d have the quote by Friday. I wrote it up.”"),
    ("sensors", "Sensors", "“The air pressure is dropping fast. Want the roof crew at noon?”"),
    ("battery", "Battery", "Always on. Not always working."),
    ("setup", "Setup", "It shows up ready."),
]
DAY = [
    ("Waking up", "", [("a", "a1", "Morning. You slept five hours. Want me to push your 8 o’clock?"), ("p", "p1", "Please."), ("b", "a1b", "Done. You’ve got an hour.")]),
    ("In the car", "", [("a", "a2", "Hey, Sam’s calling. Want me to say you’re ten minutes away?"), ("p", "p2", "Yeah."), ("b", "a2b", "Sam says bring coffee.")]),
    ("Walking out of lunch", "", [("a", "a3", "You told Nina you’d send the contract today. It’s ready. Should I send it?"), ("p", "p3", "Do it."), ("b", "a3b", "Sent.")]),
    ("Heading home", "night", [("a", "a4", "Your mom called twice. Want me to call her back?"), ("p", "p4", "Yeah, put her on."), ("b", "a4b", "Calling her now.")]),
    ("Next morning", "dawn", [("a", "a5", 'Morning. So, you wished I could track your projects. <span data-a="a5b">I built that last night.</span>'), ("p", "p5", "Wait, you did what?"), ("b", "a5c", "You’re welcome.")]),
]
day = "".join(f'<li class="m {c}"><div class="wrap"><p class="where">{w}</p>' + "".join(f'<p class="{k}" data-a="{i}">{t}</p>' for k, i, t in ls) + "</div></li>" for w, c, ls in DAY)
says = "".join(f'<li><a href="/{p}/"><span>{n}</span><strong>{q}</strong></a></li>' for p, n, q in SAYS)

page("", "OpenThumb: the phone that works the way you want",
     "On an iPhone or an Android, you get what they give you. Tell OpenThumb what’s bugging you and it changes. Hear a day with it in under a minute.",
     hero("", "<span>Your computer works the way you want.</span> <span>Why doesn’t your phone?</span>",
          "On an iPhone or an Android, you get what they give you. Don’t like it? Wait a few years. Tell OpenThumb what’s bugging you and it changes.",
          join(1, "home"), picture("hero", "A man slides a slim black phone into his pocket. He wears a steel watch and a black sweater, and a thin line of red light runs down the edge of the phone.")),
     f"""<section class="day" id="day" aria-labelledby="day-title">
  <div class="wrap start"><h2 id="day-title">Put it in your pocket and just talk.</h2><p class="lead">It knows your day, speaks up first and gets it done. Put in your earbuds, press play and try it.</p>
  {play("day", "Play the day", "56 seconds, sound on. A preview of a day with OpenThumb. Or just keep scrolling and read it.")}</div>
  <ol class="moments">{day}</ol>
</section>
<section class="says"><div class="wrap"><h2>What you’ll hear it say</h2><ul>{says}</ul></div></section>
<section class="split office"><div class="wrap">
  <div><h2>Your computer’s perfect. Leave it alone.</h2><p class="lead">OpenThumb is a separate phone. Nothing changes at home, and the big jobs can still go there.</p></div>
  <img src="/img/office.webp" srcset="/img/office-phone.webp 900w, /img/office.webp 1920w" sizes="(max-width:1023px) 100vw, 55vw" width="1920" height="1087" loading="lazy" alt="A dark home office at night. The chair is empty, the door is open, and a small computer on the desk still has its red light on.">
</div></section>
<section class="you"><div class="wrap"><h2>You put OpenClaw to work while everyone else was still reading about it.</h2><p class="lead">That’s who I want to have this phone first.</p></div></section>
<section class="own"><div class="wrap"><h2>It knows a lot about you. So it belongs to you.</h2>
  <div><p class="lead">You decide what it hears and what it remembers. The big stuff waits for your thumb.</p>
  <p>It’s a Linux phone, built on Omamobile, which is open source. <a href="https://github.com/omamobile/omamobile">Read the code</a>, change it, break it, fix it. You know how this goes.</p></div></div></section>""",
     end=last("home", extra="""<div class="me"><img src="/img/dave.webp" alt="Dave Silva Smith" width="280" height="280" loading="lazy"><h3>I’m Dave. My computer works great. My phone drives me nuts.</h3>
  <p>I’m stuck on an iPhone I hate. People I talk to on Android don’t like theirs either, and they’re stuck too.</p>
  <p>Every day something about it annoys me, and I can’t do a thing about it. I waited four years for photo sync to work the way I wanted. Me and probably millions of other people. That’s ridiculous.</p>
  <p>So I’m building a phone I can change.</p>
  <p>I ran the <a href="https://luma.com/cdp5mznv">OpenClaw meetup in Lansing, Michigan</a> in March 2026. If you were there, hi again.</p></div>"""))

# ---------------------------------------------------------------- people
HEAR = "Hear it"
page("people", "People: walk in knowing everybody | OpenThumb", "OpenThumb keeps track of the people in your life, so you never type a note into a CRM again.",
     hero("people", "Walk in knowing everybody.", "It keeps track of the people in your life, so you never type a note into a CRM again.",
          play("people", HEAR, "11 seconds, sound on."), picture("people", "Seen from behind, a man in a dark jacket walks into a busy evening reception with a small black earbud in his ear.")),
     talk([("a", "c1", "That’s Hank by the door. You met in March. His daughter just started at Michigan State."), ("p", "c2", "What’s her name?"), ("a", "c3", "Ellie. And you still owe him a call back.")]) +
     """<section class="split steel"><div class="wrap"><div><h2>You never fill in a form.</h2><p class="lead">You hang up. It already knows who called, what you promised and when you’re supposed to call back.</p></div>
<div class="card"><h3>Hank Dolan</h3><dl><dt>You met</dt><dd>In March, at the trade show</dd><dt>His family</dt><dd>Ellie just started at Michigan State</dd><dt>You owe him</dt><dd class="hot">A call back</dd><dt>He owes you</dt><dd>An answer on the second building</dd><dt>Last talked</dt><dd>Eleven days ago</dd></dl></div></div></section>
<section class="asks"><div class="wrap"><h2>Ask it anything about anybody.</h2><ul><li>“Who haven’t I talked to since summer that I’d miss?”</li><li>“Who do I know at the bank?”</li><li>“Who introduced me to Tess?”</li><li>“What did I promise Ray?”</li></ul></div></section>
<section class="own"><div class="wrap"><h2>By person. Not by app.</h2><div><p class="lead">Every call, text, voicemail and meeting with Hank lives under Hank.</p><p>So you can stop trying to remember which app he said it in.</p></div></div></section>""",
     ("projects", "Next: Projects", "Know what moved while you were out."))

# ---------------------------------------------------------------- projects
page("projects", "Projects: know what moved while you were out | OpenThumb", "Ask OpenThumb what’s going on and get the short version: what moved, what’s stuck and what needs you.",
     hero("projects", "Know what moved while you were out.", "Ask what’s going on and get the short version. No dashboard. No meeting about the meeting.",
          play("projects", HEAR, "10 seconds, sound on."), picture("office", "A dark home office at night with an empty chair, an open door and a small computer still running.")),
     talk([("p", "j1", "What moved today?"), ("a", "j2", "The permit came through. The Lansing job is waiting on you to pick a color."), ("p", "j3", "Black."), ("a", "j4", "Done. They start Monday.")]) +
     """<section class="board steel"><div class="wrap"><h2>The Lansing job, right now</h2><div class="cols">
<div><h3>Moved</h3><p>The permit came through.</p><p>The bank has the paperwork.</p></div>
<div><h3>Stuck</h3><p>The supplier hasn’t confirmed Thursday. I’ve called twice.</p></div>
<div class="need"><h3>Needs you</h3><p id="color-ask">Pick a color.</p><div class="pick" data-reply="color-ask"><button type="button" data-say="Black it is. They start Monday.">Black</button><button type="button" data-say="Bronze. Bold. They start Monday.">Bronze</button></div></div></div></div></section>
<section class="own"><div class="wrap"><h2>It works the night shift.</h2><div><p class="lead">You talk to the phone. Your computer at home does the long jobs while you sleep.</p><p>By breakfast you’ve got an answer, not a status update.</p></div></div></section>
<section class="you"><div class="wrap"><h2>And it won’t bluff.</h2><p class="lead">If the supplier hasn’t confirmed, it says so. Every update tells you who said it and when.</p></div></section>""",
     ("tasks", "Next: Tasks", "Ten things today. It can do six."))

# ---------------------------------------------------------------- tasks
MINE = [("Call Tess", "Dialing. I’ll put her through.", 1), ("Sign the lease", "That one needs your thumb. Thirty seconds.", 0), ("Get the kids at three", "They want you, not me.", 0), ("The gym", "Nice try.", 0)]
ITS = ["Send Nina the contract", "Chase the supplier", "Book the flight to Denver", "Get three quotes on the truck", "Answer the insurance company", "Move the two o’clock"]
its = "".join(f"<li>{t}</li>" for t in ITS)
mine = "".join(f'<li><span>{t}</span><button type="button" class="hand" data-say="{r}" data-takes="{k}">You do it</button></li>' for t, r, k in MINE)
page("tasks", "Tasks: ten things today, and it can do six | OpenThumb", "OpenThumb writes your list, does its half and keeps the rest in front of you.",
     hero("tasks", "Ten things today. It can do six.", "It writes the list, does its half and keeps the rest in front of you.", play("tasks", HEAR, "14 seconds, sound on."), cls="plain") +
     f"""<section class="punch steel"><div class="wrap cols two"><div><h2>Its half</h2><ul class="its" id="its">{its}</ul></div><div><h2>Yours</h2><ul class="mine">{mine}</ul><p class="reply" id="reply" role="status"></p></div></div></section>""",
     talk([("a", "k1", "You’ve got ten things today. I can do six of them."), ("p", "k2", "Which four are mine?"), ("a", "k3", "Call Tess. Sign the lease. Get the kids at three. And the gym."), ("p", "k4", "Nice try."), ("a", "k5", "It’s still on the list.")]) +
     """<section class="own"><div class="wrap"><h2>It hears the promise, too.</h2><div><p class="lead">Tell somebody they’ll have it Friday, and it’s on Friday’s list before you hang up.</p><p><a href="/listening/">How it listens</a></p></div></div></section>
<section class="you"><div class="wrap"><h2>Waiting on somebody else? That’s not your list.</h2><p class="lead">It chases them. You hear about it when they answer.</p></div></section>""",
     ("voice", "Next: Voice", "Say it once. Then forget it."))

# ---------------------------------------------------------------- voice
page("voice", "Voice first: say it once, then forget it | OpenThumb", "Everything on OpenThumb works by talking. The screen is for when you want to look.",
     hero("voice", "Say it once. Then forget it.", "Everything on this phone works by talking. The screen is for when you want to look.", play("voice", HEAR, "13 seconds, sound on."), cls="plain"),
     talk([("p", "v1", "Move my two o’clock, tell the crew, and get me a table near the airport at six."), ("a", "v2", "Your two o’clock is Thursday now. The crew knows. Six was gone, so I got you six thirty."), ("p", "v3", "Perfect.")], "steel") +
     """<section class="own"><div class="wrap"><h2>Three jobs. One breath.</h2><div><p class="lead">Say it the way you’d say it to a good assistant.</p><p>Change your mind halfway through. Cut it off. It keeps up.</p></div></div></section>
<section class="own"><div class="wrap"><h2>“Which Alex? Your lawyer or your brother?”</h2><div><p class="lead">It asks when it should.</p><p>One good question beats one bad guess.</p></div></div></section>
<section class="own"><div class="wrap"><h2>“Done.”</h2><div><p class="lead">That’s the whole speech.</p></div></div></section>
<section class="you"><div class="wrap"><h2>It talks first.</h2><p class="lead">Traffic’s bad, so leave now. Ray answered, and here’s what he said. If nothing needs you, it’s quiet.</p></div></section>""",
     ("listening", "Next: Listening", "You said Friday. It was listening."))

# ---------------------------------------------------------------- listening
EARS = [("Promises you make", "“You told Ray Friday. The quote’s ready.”"), ("Names", "“The guy you just met is Curt. His wife is Lorna.”"), ("Ideas in the truck", "“You had a good one at the light on Saginaw. I wrote it down.”"), ("How you come across", "“You’ve cut Tess off four times. Let her finish.”"), ("Snoring", "“Forty minutes. It stopped when you rolled over.”"), ("Your house at night", "“The sump pump has been running for an hour.”")]
ears = "".join(f'<li><button type="button" class="ear" aria-pressed="true"><span class="sw" aria-hidden="true"></span><span class="n">{n}</span><span class="q">{q}</span></button></li>' for n, q in EARS)
page("listening", "Listening: you said Friday, and it was listening | OpenThumb", "Leave OpenThumb on and it catches the things you’d forget, from promises to snoring. You pick what it listens for.",
     hero("listening", "You said Friday. It was listening.", "Leave it on and it catches the things you’d forget, plus a few you’d rather not know.",
          play("listening", HEAR, "14 seconds, sound on."), picture("listening", "A dark bedroom at night. A black phone lies face down on the nightstand next to a steel watch while a man sleeps behind it.")),
     talk([("a", "l1", "You told Ray he’d have the quote by Friday. I wrote it up while you finished lunch."), ("p", "l2", "Send it."), ("a", "l3", "Sent. Also, you snored for forty minutes last night."), ("p", "l4", "No, I didn’t."), ("a", "l5", "I kept count.")]) +
     f"""<section class="ears steel"><div class="wrap"><h2>You’re the boss of its ears.</h2><p class="lead">Turn on what you want. Off means off.</p><ul>{ears}</ul><p class="reply" id="ear-reply" role="status"></p></div></section>
<section class="own"><div class="wrap"><h2>Keep the note. Skip the recording.</h2><div><p class="lead">It writes down what matters, like Ray and Friday, and lets the rest go.</p><p>Want the whole conversation? Turn that on yourself, and tell the other person. Some states say you have to.</p></div></div></section>""",
     ("sensors", "Next: Sensors", "Four cameras. Three mics. Eight lights."))

# ---------------------------------------------------------------- sensors
PARTS = [
    ("cam", "Three cameras on the back", "50 MP wide, 48 MP ultrawide, 48 MP 5x zoom", "Walk the job site and talk. The estimate is written by the time you’re back in the truck."),
    ("front", "One on the front", "42 MP with autofocus", "It sees you look over, so it stops talking and shows you."),
    ("face", "Faces", "The cameras, plus the people you’ve saved", "“That’s Hank by the door.”"),
    ("light", "Eight colored lights", "HiLight, next to the flash", "Every one is yours to set. Red means your kid’s school. Nobody else gets a light."),
    ("mic", "Three microphones", "All around the phone", "You said Friday. It wrote down Friday. You snored. It wrote that down too."),
    ("baro", "Barometer", "Feels the air pressure change", "“The pressure is dropping fast. Want me to move the roof crew up to noon?”"),
    ("move", "Motion sensors", "Accelerometer and gyroscope", "“You fell asleep in the chair. I told Tess you’d call at nine.”"),
    ("mag", "Compass", "Magnetometer", "Slide it along the wall and it finds the screws behind the paint."),
    ("gps", "Location", "Dual-band GPS, GLONASS and Galileo", "“You’re two blocks from Ray’s office. He still owes you an answer.”"),
    ("uwb", "Ultra-wideband", "Knows how far away things are", "Walk into the shop and the lights, the music and the morning’s numbers come on."),
    ("nfc", "NFC", "Reads a tag when you tap it", "Tap your desk. Your phone goes quiet, your computer wakes up and today’s list is on the screen."),
    ("prox", "Light and proximity", "Knows when it’s covered", "In your pocket, it talks. Face down on the table, it doesn’t."),
    ("thumb", "Fingerprint reader", "Under the glass", "Nothing over $500 goes out without your thumb."),
    ("chip", "The brains", "Tensor G6, Titan M3 security chip, up to 16 GB of memory", "The quick stuff runs right here. The big jobs go to your computer at home."),
]
parts = "".join(f'<li data-part="{k}"><h3>{n}</h3><p class="spec">{s}</p><p class="idea">{i}</p></li>' for k, n, s, i in PARTS)
DRAW = """<svg class="draw" viewBox="0 0 320 660" role="img" aria-label="Line drawing of the back of the phone. The part you’re reading about lights up.">
<rect x="8" y="8" width="304" height="644" rx="50" class="body"/><g data-p="cam face"><rect x="26" y="78" width="268" height="84" rx="42"/><circle cx="72" cy="120" r="26"/><circle cx="134" cy="120" r="26"/><circle cx="196" cy="120" r="26"/><circle cx="72" cy="120" r="9"/><circle cx="134" cy="120" r="9"/><circle cx="196" cy="120" r="9"/></g>
<g data-p="light"><circle cx="258" cy="120" r="17"/><circle cx="258" cy="107" r="2.6"/><circle cx="267" cy="111" r="2.6"/><circle cx="271" cy="120" r="2.6"/><circle cx="267" cy="129" r="2.6"/><circle cx="258" cy="133" r="2.6"/><circle cx="249" cy="129" r="2.6"/><circle cx="245" cy="120" r="2.6"/><circle cx="249" cy="111" r="2.6"/></g>
<g data-p="front face prox"><circle cx="160" cy="40" r="9"/><circle cx="184" cy="40" r="3"/></g><g data-p="mic"><circle cx="100" cy="640" r="4"/><circle cx="220" cy="20" r="4"/><circle cx="226" cy="96" r="4"/></g>
<g data-p="uwb"><path d="M52 206a34 34 0 0 1 34-14M44 214a50 50 0 0 1 48-34"/><circle cx="66" cy="216" r="5"/></g><g data-p="gps"><circle cx="258" cy="206" r="15"/><path d="M258 184v12M258 216v12M236 206h12M268 206h12"/></g>
<g data-p="chip"><rect x="98" y="194" width="124" height="86" rx="10"/><rect x="120" y="214" width="80" height="46" rx="4"/></g><g data-p="baro"><circle cx="62" cy="262" r="12"/><path d="M62 262l6-7"/></g><g data-p="move"><rect x="244" y="250" width="26" height="26" rx="4"/><path d="M257 244v-8M276 263h8"/></g><g data-p="mag"><path d="M52 304l10-18 10 18-10 6z"/></g>
<g data-p="nfc"><circle cx="160" cy="420" r="78"/><circle cx="160" cy="420" r="66"/><circle cx="160" cy="420" r="54"/></g><g data-p="thumb"><path d="M142 578v-16a18 18 0 0 1 36 0v20M149 584v-22a11 11 0 0 1 22 0v24M156 588v-26a4 4 0 0 1 8 0v28"/></g></svg>"""
page("sensors", "Sensors: four cameras, three mics, eight lights | OpenThumb", "Everything inside the phone, and what an assistant could do with it. What would you do?",
     hero("sensors", "Four cameras. Three mics. Eight lights. A barometer.", "OpenThumb starts with a Pixel 11 Pro XL, and every part of it is yours to use. Here’s what’s inside and what I’d do with it.",
          play("sensors", HEAR, "12 seconds, sound on."), picture("sensors", "Close up of the back of a black phone: three camera lenses in a glass bar, one ringed in red light."), cls="glass"),
     talk([("a", "s1", "The air pressure is dropping fast. Want me to move the roof crew up to noon?"), ("p", "s2", "Do it."), ("a", "s3", "Done. And you’re two blocks from Ray’s office. He still owes you an answer.")]) +
     f"""<section class="parts"><div class="wrap">{DRAW}<div><h2>What’s inside</h2><ol>{parts}</ol></div></div></section>
<section class="asks steel"><div class="wrap"><h2>Then add what you already own.</h2><ul><li>Your Oura ring: “You slept four hours. I moved the hard meeting to Thursday.”</li><li>Your earbuds: it talks, and nobody else hears it.</li><li>Your house: “You left the garage open. Want me to close it?”</li></ul></div></section>""",
     ("battery", "Next: Battery", "Always on. Not always working."),
     end=f"""<section class="last idea-ask" id="ask"><div class="wrap"><div><h2>What would you do with all that?</h2><p class="lead">Give me your best one. I read every idea, and the good ones go on my list.</p></div>
<form class="idea" action="{FORM}" method="post" target="_blank"><input type="hidden" name="entry.2018671413" value="Sent from getopenthumb.com">
<label for="idea">Your idea</label><textarea id="idea" name="entry.1096117255" rows="4" maxlength="1000" required placeholder="Listen to my truck and tell me when it sounds wrong."></textarea>
<label for="mail2">Your email</label><input id="mail2" type="email" name="entry.495024765" autocomplete="email" required maxlength="200" placeholder="you@example.com">
<button class="btn" type="submit">Send it to Dave</button><p class="err" role="alert" hidden></p><p class="note">This also puts you on the list for a phone. Coming soon. No money now.</p></form></div></section>""")

# ---------------------------------------------------------------- battery
page("battery", "Battery: always on, not always working | OpenThumb", "How OpenThumb can listen all day without being dead by dinner.",
     hero("battery", "Always on. Not always working.", "Listening all day shouldn’t mean dead by dinner.", cls="plain"),
     """<section class="trio steel"><div class="wrap cols"><div><h2>One small chip stays up.</h2><p>It keeps an ear out while the rest of the phone sleeps.</p></div><div><h2>The big jobs run at home.</h2><p>Your computer is plugged into a wall. Let it do the sweating.</p></div><div><h2>You pick what runs.</h2><p>Don’t need something? Shut it off, or take it out. It’s your phone.</p></div></div></section>
<section class="nums"><div class="wrap"><dl><div><dt>mAh battery</dt><dd>5,115</dd></div><div><dt>charged in about 30 minutes, on a 45-watt charger</dt><dd>75%</dd></div><div><dt>watts without a cable</dt><dd>25</dd></div></dl><p class="lead">Google says this phone goes 30-plus hours with Google’s software. That’s the number I’m chasing.</p></div></section>
<section class="you"><div class="wrap"><h2>I already caught one thief.</h2><p class="lead">The phone kept redrawing a screen that hadn’t changed. In one-minute tests, the fix took the processor from 92% busy to 1%. <a href="/diary/">It’s in the build diary.</a></p></div></section>""",
     ("setup", "Next: Setup", "It shows up ready."))

# ---------------------------------------------------------------- setup
page("setup", "Setup: it shows up ready | OpenThumb", "I set the phone up with your calendar, your people and your computer at home. You start talking.",
     hero("setup", "It shows up ready.", "You didn’t get into this to spend your weekends fixing it. I set the phone up. You start talking.",
          join(1, "setup"), picture("setup", "A man’s hand lifts the lid of a plain black box. Inside is a slim black phone with a small red pull tab.")),
     """<section class="steps steel"><div class="wrap"><ol><li><h2>We talk.</h2><p>You tell me what you want off your plate. That’s the first thing it learns.</p></li><li><h2>I set it up.</h2><p>Your calendar, your people, your projects and your computer at home, all connected before it ships.</p></li><li><h2>You put it in your pocket.</h2><p>Say good morning. It’ll take it from there.</p></li></ol></div></section>
<section class="own"><div class="wrap"><h2>Rather do it yourself?</h2><div><p class="lead">Good. It’s built on Omamobile, and that’s all open.</p><p><a href="https://github.com/omamobile/omamobile">Read the code</a>, change it, break it, fix it. I’ll cheer.</p></div></div></section>
<section class="you"><div class="wrap"><h2>I’m starting with a few.</h2><p class="lead">I’m setting up the first phones by hand, so there won’t be many.</p></div></section>""",
     ("diary", "What works today", "The build diary"))

# ---------------------------------------------------------------- pages that keep their own words
for path in ("diary/index.html", "diary/week-3/index.html", "diary/week-4/index.html", "privacy/index.html", "404.html"):
    f = ROOT / path
    s = f.read_text()
    main = re.search(r"<main.*?</main>", s, re.S)[0]
    main = re.sub(r"^<main[^>]*>", '<main id="main" class="wrap">', main)
    title = re.search(r"<title>(.*?)</title>", s, re.S)[1]
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    desc = html.unescape(m[1]) if m else "OpenThumb"
    extra = '\n<meta name="robots" content="noindex">' if path == "404.html" else ""
    # Diary entries retain their page-specific styles and signup script version.
    if path.startswith("diary/week-"):
        extra += "".join(re.findall(r"<style>.*?</style>", s, re.S))
    page_head = head(title, desc, path.replace("index.html", ""), extra)
    if path.startswith("diary/week-"):
        page_head = page_head.replace("/site.js?v=6", "/site.js?v=7")
    f.write_text(page_head + f'\n<body class="page">\n<a class="skip" href="#main">Skip to content</a>\n{header("")}\n{main}\n{FOOT}')
urls = "".join(f"<url><loc>https://getopenthumb.com/{p}</loc></url>" for p in [""] + [f"{p}/" for p, _ in MENU] + ["diary/", "diary/week-3/", "diary/week-4/", "privacy/"])
(ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
print("built", 1 + len(MENU), "pages plus diary, privacy and 404")
