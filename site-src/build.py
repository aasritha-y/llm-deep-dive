import html, pathlib, re, shutil, sys

HERE = pathlib.Path(__file__).parent
SRC = HERE / "src"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "docs"

PAGES = [
    ("index", "Overview", "var(--ink)", "The whole route",
     "How ChatGPT-style models are trained",
     "A study guide to Andrej Karpathy's lecture Deep Dive into LLMs like ChatGPT, with most of the depth spent on post-training: how a raw text predictor becomes an assistant."),
    ("pretraining", "Pretraining", "var(--red)", "Stage 1: pretraining",
     "Pretraining in brief",
     "The base model is trained to predict the next token over trillions of tokens of web text. This page covers just enough of it to make post-training make sense."),
    ("post-training", "What post-training is", "var(--blue)", "Stage 2: post-training",
     "What post-training is, and what it is not",
     "Everything after pretraining that turns a document simulator into an assistant. It costs a small fraction of pretraining's compute, yet it decides nearly all of the behaviour you see."),
    ("sft", "Supervised fine-tuning", "var(--blue)", "Stage 2a: supervised fine-tuning",
     "Supervised fine-tuning",
     "Swap the internet for a dataset of ideal conversations and keep training. The model learns the format, the persona and how to follow instructions."),
    ("limits", "Hallucination and limits", "var(--blue)", "Stage 2a: consequences of fine-tuning",
     "Hallucination, tools and the model's blind spots",
     "What fine-tuning leaves behind: confident guesses, no persistent self, a fixed amount of thinking per token, and blindness to individual letters. Plus the fixes for each."),
    ("rl", "Reinforcement learning", "var(--amber)", "Stage 2b: reinforcement learning",
     "Reinforcement learning on checkable problems",
     "The model practises on problems with known answers and is pushed toward whatever reasoning got there. This is where thinking models come from."),
    ("rlhf", "RLHF and preferences", "var(--amber)", "Stage 2c: learning from preferences",
     "RLHF, reward models and DPO",
     "For tasks with no answer key, such as jokes or summaries, people rank answers, a reward model learns their taste, and the model is tuned against it."),
    ("methods", "Which weights change", "var(--blue)", "Under the hood",
     "Which weights change: full fine-tuning, LoRA and friends",
     "Every post-training stage updates weights. This page covers how many and which ones, and what that costs in memory and in forgetting."),
    ("summary", "Putting it together", "var(--green)", "Using the result",
     "Putting it together",
     "What happens when you press enter, the three mental models to keep, how to pick the right model, and a glossary."),
]

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Open+Sans:ital,wght@0,400;0,600;1,400&family=Source+Code+Pro:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top"><div class="topin"><a class="brand" href="index.html">LLM Deep Dive</a><span class="sub">A study guide to post-training</span></div></header>
<div class="hero"><div class="heroin">
<h1>{h1}</h1>
<p class="lede">{lede}</p>
<p class="meta">{meta}</p>
</div></div>
<div class="layout">
<details class="side" open><summary>Contents</summary>
<h2 class="sidehead">Chapters</h2>
<ol class="chapters">{chapters}</ol>
{onpage}
</details>
<article class="post">
"""

TAIL = """<nav class="nextprev" aria-label="Previous and next">{prev}{next}</nav>
</article>
</div>
<footer><div class="footin"><p>Based on Andrej Karpathy's lecture <a href="https://www.youtube.com/watch?v=7xTGNNLPyMI">Deep Dive into LLMs like ChatGPT</a> (YouTube, 2025). A study summary, not a transcript. Boxes marked "Beyond the lecture" add material the video does not cover. Check the video for exact figures and wording.</p></div></footer>
<script>
if(matchMedia('(max-width:999px)').matches)document.querySelector('.side').removeAttribute('open');
</script>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js"></script>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/contrib/auto-render.min.js"></script>
<script>
document.addEventListener('DOMContentLoaded',()=>{{const go=()=>window.renderMathInElement?renderMathInElement(document.querySelector('.post'),{{delimiters:[{{left:'\\\\[',right:'\\\\]',display:true}},{{left:'\\\\(',right:'\\\\)',display:false}}],throwOnError:false}}):setTimeout(go,50);go()}});
</script>
</body>
</html>
"""


CURRENT = ' aria-current="page"'


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48]


def add_ids(body):
    heads = []

    def repl(m):
        text = re.sub(r"<[^>]+>", "", m.group(1))
        sid = slug(html.unescape(text))
        heads.append((sid, text))
        return f'<h2 id="{sid}">{m.group(1)}</h2>'

    return re.sub(r"<h2>(.*?)</h2>", repl, body), heads


def minutes(body):
    words = len(re.sub(r"<[^>]+>|\\\(.*?\\\)|\\\[.*?\\\]", " ", body, flags=re.S).split())
    return max(1, round(words / 220))


for i, (key, short, c, stage, h1, lede) in enumerate(PAGES):
    body, heads = add_ids((SRC / f"{key}.html").read_text())
    chapters = "".join(
        f'<li><a href="{k}.html" style="--c:{cc}"{CURRENT if k == key else ""}><i></i>{s}</a></li>'
        for k, s, cc, *_ in PAGES
    )
    onpage = ""
    if len(heads) > 1:
        onpage = '<nav class="onpage" aria-label="On this page"><h2 class="sidehead">On this page</h2><ul>' + "".join(
            f'<li><a href="#{sid}">{t}</a></li>' for sid, t in heads) + "</ul></nav>"
    prev = next_ = "<span></span>"
    if i > 0:
        p = PAGES[i - 1]
        prev = f'<a class="p" href="{p[0]}.html"><small>Previous</small><b>{p[1]}</b></a>'
    if i < len(PAGES) - 1:
        n = PAGES[i + 1]
        next_ = f'<a class="n" href="{n[0]}.html"><small>Next</small><b>{n[1]}</b></a>'
    meta = f"{stage}. Chapter {i + 1} of {len(PAGES)}, about {minutes(body)} min read."
    title = "LLM Deep Dive" if key == "index" else f"{short} | LLM Deep Dive"
    page = HEAD.format(title=title, h1=h1, lede=lede, meta=meta, chapters=chapters, onpage=onpage) + body + TAIL.format(prev=prev, next=next_)
    (OUT / f"{key}.html").write_text(page)
    print("wrote", key)

shutil.copy(HERE / "style.css", OUT / "style.css")
print("copied style.css")
