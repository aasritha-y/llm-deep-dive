import pathlib, sys

SRC = pathlib.Path(__file__).parent / "src"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parent.parent / "docs"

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
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top pad"><a class="brand" href="index.html">LLM Deep Dive</a><nav class="route" aria-label="Chapters">{route}</nav></header>
<div class="hero pad" style="--c:{c}">
<h1>{h1}</h1>
<p class="lede">{lede}</p>
<div class="stagebar"><i></i>{stage}</div>
</div>
<main class="pad"><div class="line" style="--c:{c}">
"""

TAIL = """</div></main>
<nav class="nextprev pad" aria-label="Previous and next">{prev}{next}</nav>
<footer class="pad"><p>Source: Andrej Karpathy, <a href="https://www.youtube.com/watch?v=7xTGNNLPyMI">Deep Dive into LLMs like ChatGPT</a> (YouTube, 2025). A study summary, not a transcript. Boxes marked "Beyond the lecture" add material the video does not cover. Check the video for exact figures and wording.</p></footer>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js"></script>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/contrib/auto-render.min.js"></script>
<script>
document.addEventListener('DOMContentLoaded',()=>{{const go=()=>window.renderMathInElement?renderMathInElement(document.querySelector('main'),{{delimiters:[{{left:'\\\\[',right:'\\\\]',display:true}},{{left:'\\\\(',right:'\\\\)',display:false}}],throwOnError:false}}):setTimeout(go,50);go()}});
</script>
</body>
</html>
"""

for i, (key, short, c, stage, h1, lede) in enumerate(PAGES):
    route = "".join(
        f'<a href="{k}.html" style="--c:{cc}"{" aria-current=\"page\"" if k == key else ""}><i></i>{s}</a>'
        for k, s, cc, *_ in PAGES
    )
    prev = next_ = "<span></span>"
    if i > 0:
        p = PAGES[i - 1]
        prev = f'<a class="p" href="{p[0]}.html"><small>Previous</small><b>{p[1]}</b></a>'
    if i < len(PAGES) - 1:
        n = PAGES[i + 1]
        next_ = f'<a class="n" href="{n[0]}.html"><small>Next</small><b>{n[1]}</b></a>'
    body = (SRC / f"{key}.html").read_text()
    title = "LLM Deep Dive" if key == "index" else f"{short} | LLM Deep Dive"
    html = HEAD.format(title=title, route=route, c=c, h1=h1, lede=lede, stage=stage) + body + TAIL.format(prev=prev, next=next_)
    (OUT / f"{key}.html").write_text(html)
    print("wrote", key)
