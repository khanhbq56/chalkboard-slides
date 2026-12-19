# Examples

Three decks show what the skill builds. All pass its checks.

## The showcase: `showcase/`

`showcase-slides.html` is the deck the animation of the README is recorded from: two slides of a
talk on retrieval-augmented generation and System One models, in English. In slide 1 one flow of
retrieval-augmented generation changes with each of its four stages: the parts that stay move to
their new place, and the next stage adds its own. In slide 2 ten System One models and twelve LLMs
of seven providers stand on a latency-by-price chart, and on the third beat the scale widens from
milliseconds and cents to seconds and dollars. `slide_texts.txt` holds the visible text of every
beat.

| Check | Result on 2026-12-20 |
|---|---|
| `scripts/check_deck.py` | 2 slides, 7 beats, 8 presses, no problem |
| `scripts/walk_headless.py` | 9 checks forward, 8 backward, no problem |

Slide 1 follows the four stages of RAG: Gao et al., 2023 (the survey of RAG,
[arXiv 2312.10997](https://arxiv.org/abs/2312.10997)), Gao et al., 2024 (Modular RAG,
[arXiv 2407.21059](https://arxiv.org/abs/2407.21059)) and Singh et al., 2025 (Agentic RAG,
[arXiv 2501.09136](https://arxiv.org/abs/2501.09136)). The years of each stage (2020–2023,
2023–2024, 2024–2025, 2025–2026) are the talk's own; each range opens with the paper the stage is
dated from: RAG, Lewis et al., 2020; the survey, 2023; Modular RAG, 2024; Agentic RAG, 2025. What
the slide says of each stage is on these pages:

| On the slide | Page | The sentence on the page |
|---|---|---|
| Naive RAG: the top-k chunks go into the context for the LLM to read | survey, § II-A | "The system prioritizes and retrieves the top K chunks that demonstrate the greatest similarity to the query." · "These chunks are subsequently used as the expanded context in prompt." |
| limit: a noisy context makes the LLM answer wrongly or invent (hallucination) | survey, § II-A | "In generating responses, the model may face the issue of hallucination" |
| Advanced RAG: rewrite before retrieval, rerank and compress after it | survey, § II-B | "Common methods include query rewriting query transformation, query expansion and other techniques" · "The main methods in post-retrieval process include rerank chunks and context compressing." |
| limit: still one fixed straight line | survey, Fig. 3 | "Advanced RAG proposes multiple optimization strategies around pre-retrieval and post-retrieval, with a process similar to the Naive RAG, still following a chain-like structure." |
| Modular RAG: plug-in modules; a route, a fixed rule and a loop; GraphRAG and web search | Modular RAG, abstract · survey, § II-C1 | "By decomposing complex RAG systems into independent modules and specialized operators, it facilitates a highly reconfigurable framework." · "Routing in the RAG system navigates through diverse data sources, selecting the optimal pathway for a query" |
| limit: the flow and the rules are wired in advance | Agentic RAG, abstract | "traditional RAG systems are constrained by static workflows and lack the adaptability required for multi-step reasoning" |
| Agentic RAG: the agent plans, picks its tools and decides when to stop; tool calling and the agent loop | Agentic RAG, § 1 | "dynamically decide when to retrieve, how to reformulate queries, and when sufficient evidence has been collected." |
| limit: 8–15 seconds per question | Microsoft, *Develop an Agentic RAG Solution on Azure* | Named in the talk's notes. On 20 Dec 2026 the page asked for a sign-in and could not be read again. |

Slide 2 plots the figures of DataCamp,
[Top 10 AI Decision Models in 2026](https://www.datacamp.com/blog/top-ai-decision-models) (Abid Ali
Awan, 26 Oct 2026), for the ten System One models. Two caveats are DataCamp's own: "Estimated
rates, not official paid API prices." and "Latencies are previously reported measurements from
different testing environments and are not directly comparable." The asterisk on the slide repeats
them. The twelve LLMs carry the list prices of their providers and the time to first token
measured by Artificial Analysis, with reasoning low or off, as on 6 Dec 2026; that figure is a
rolling average and reads differently on other days. The two ratios come from the points drawn:
3.6× = 0.79 s / 0.22 s and 83× = 18.21 s / 0.22 s; 2.4× = $0.10 / $0.042 and 95× = $4 / $0.042.

## The sample deck: `assets/template.html`

Seven slides on approving an expense claim: a title with a strip, three cards with their limits, a
flow that gains a part on each beat, a stage with one picture per press, a chart with its source
row, a schema with code, and a wrap-up with five clickable stations. Open it with a double-click;
it is also the file every new deck starts from.

| Check | Result on 2026-12-16 |
|---|---|
| `scripts/check_deck.py` | 7 slides, 15 beats, 21 presses, no problem |
| `scripts/walk_headless.py` | 22 checks forward, 21 backward, no problem |

## A deck built from one brief: `retry-backoff-jitter/`

`retry-backoff-jitter-slides.html` was built by an agent from the skill in one unattended run, as a
test of the skill: six slides, 11 beats, 16 presses, on retry with exponential backoff and jitter
for a backend team. It was built in Vietnamese and rewritten in English for version 1.1.0, with
the same figures and the same layout. `slide_texts.txt` holds the visible text of every beat, which
`scripts/check_script.py` takes as its input.

| Check | Result on 2026-12-16 |
|---|---|
| `scripts/check_deck.py` | 6 slides, 11 beats, 16 presses, no problem |
| `scripts/walk_headless.py` | 17 checks forward, 16 backward, no problem |

Every figure on it was checked again on its source page:

| On the slide | Source | The sentence on the page |
|---|---|---|
| 5 layers × 3 tries: load × 243 | [AWS Builders' Library, 2019](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | "a five-deep stack of service calls … three retries at each layer … the load on the database will increase 243x" |
| full jitter cut the call count by more than half, with 100 contending clients | [AWS Architecture Blog, 2015](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) | "In the case with 100 contending clients, we've reduced our call count by more than half." |
| `sleep = min(cap, base * 2 ** attempt)` and the two variants | the same post, its figures | the three formulas are copied from the figures of the post |
| call again at most 3 times | [Google SRE book, Handling Overload](https://sre.google/sre-book/handling-overload/) | "First, we implement a per-request retry budget of up to three attempts." |

The sequence 100, 200, 400, 800 ms and the parameters in the code are marked on the slides as
illustrations.

## Send one in

A deck built with the skill is welcome here: see [CONTRIBUTING.md](../CONTRIBUTING.md).
