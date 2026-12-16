# Examples

Three decks show what the skill builds. All pass its checks.

## The showcase: `showcase/`

`showcase-slides.html` is the deck the animation of the README is recorded from: two slides built
to show what the sample deck leaves out. In slide 1 one flow of retrieval-augmented generation
changes with each of four stages: the parts that stay glide to their new place, and the next stage
adds its own. In slide 2 a chart widens its scale from milliseconds and cents to seconds and
dollars when the LLMs arrive. `slide_texts.txt` holds the visible text of every beat.

| Check | Result on 2026-12-16 |
|---|---|
| `scripts/check_deck.py` | 2 slides, 8 beats, 9 presses, no problem |
| `scripts/walk_headless.py` | 10 checks forward, 9 backward, no problem |

Slide 1 names the paper that describes each stage: Gao et al., 2023
([the survey of RAG](https://arxiv.org/abs/2312.10997)), Gao et al., 2024
([Modular RAG](https://arxiv.org/abs/2407.21059)) and Singh et al., 2025
([Agentic RAG](https://arxiv.org/abs/2501.09136)). Every bottom line of a stage is on one of these
pages, named in the middle column. The limit of Modular RAG is the sentence the Agentic RAG paper
writes about the systems before it:

| On the slide | Page | The sentence on the page |
|---|---|---|
| retrieve the top-k chunks and pass them to the LLM as its context | survey, § II-A | "The system prioritizes and retrieves the top K chunks that demonstrate the greatest similarity to the query." · "These chunks are subsequently used as the expanded context in prompt." |
| limit of Naive RAG: irrelevant chunks, missing facts, hallucinations | survey, § II-A | "leading to the selection of misaligned or irrelevant chunks, and the missing of crucial information" · "In generating responses, the model may face the issue of hallucination" |
| Advanced RAG: rewrite before retrieval, rerank and compress after it | survey, § II-B | "Common methods include query rewriting query transformation, query expansion and other techniques" · "The main methods in post-retrieval process include rerank chunks and context compressing." |
| limit of Advanced RAG: still one chain | survey, Fig. 3 | "Advanced RAG proposes multiple optimization strategies around pre-retrieval and post-retrieval, with a process similar to the Naive RAG, still following a chain-like structure." |
| Modular RAG: independent modules, a route, extra sources | Modular RAG, abstract · survey, § II-C1 | "By decomposing complex RAG systems into independent modules and specialized operators, it facilitates a highly reconfigurable framework." · "Routing in the RAG system navigates through diverse data sources, selecting the optimal pathway for a query" |
| limit of Modular RAG: the workflow is fixed in advance | Agentic RAG, abstract | "traditional RAG systems are constrained by static workflows and lack the adaptability required for multi-step reasoning" |
| Agentic RAG: the agent decides when to retrieve, and when to stop | Agentic RAG, § 1 | "dynamically decide when to retrieve, how to reformulate queries, and when sufficient evidence has been collected." |
| limit of Agentic RAG: each extra step adds latency and cost | Agentic RAG, § 2.3.5 | "The use of multiple agents increases resource requirements for complex workflows." |

Slide 2 sets one System One model against seven LLMs. Jev is the only System One model plotted
because it is the only one whose maker publishes both figures. Its latency is the figure its maker
states; the latency of an LLM is measured by Artificial Analysis (time to first answer token, the
lowest reasoning effort the model offers, an average over five days). The two are not measured the
same way. Every page was read on 16 Dec 2026; prices and measured latency change often.

| On the slide | Source | On the page |
|---|---|---|
| Jev: 70–500 ms | [TypeSafe, Introducing System One models and Jev, 15 Sep 2026](https://typesafe.ai/blog/introducing-system-one-models-and-jev) | "End-to-end response time is 70ms-500ms for TypeSafe." |
| Jev: $0.042 per 1M input tokens, output free | the same page | "Input tokens: $0.042 / MTok ($42 per billion tokens)." · "Output tokens: FREE (too cheap to meter)." |
| GPT-6 Luna: 1.7 s · $0.10 | [Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-luna) · [OpenAI](https://developers.openai.com/api/docs/pricing) | non-reasoning 1.73 s · "$0.10" |
| GPT-6.2 Sol: 1.7 s · $2 | [Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-2-sol) · [OpenAI](https://developers.openai.com/api/docs/pricing) | low 1.72 s · "$2.00" |
| Gemini 4 Hydrogen: 6.4 s · $1.50 | [Artificial Analysis](https://artificialanalysis.ai/models/gemini-4-hydrogen) · [Google](https://aistudio.google.com/docs/pricing) | low 6.41 s · "$1.50" |
| Claude Haiku 5.5: 8.1 s · $0.10 | [Artificial Analysis](https://artificialanalysis.ai/models/claude-haiku-5-5) · [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) | low 8.10 s · "$0.10 / MTok" (a prompt up to 100K tokens) |
| Claude Opus 5.5: 6.1 s · $4 | [Artificial Analysis](https://artificialanalysis.ai/models/claude-opus-5-5) · [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) | low 6.14 s · "$4 / MTok" |
| Gemini 4 Carbon: 7.2 s · $4 | [Artificial Analysis](https://artificialanalysis.ai/models/gemini-4-carbon) · [Google](https://aistudio.google.com/docs/pricing) | low 7.17 s · "$4.00" |
| Gemini 4 Neon: 13.1 s · $3 | [Artificial Analysis](https://artificialanalysis.ai/models/gemini-4-neon) · [Google](https://aistudio.google.com/docs/pricing) | low 13.07 s · "$3.00" |
| 2.4× to 95× | from the prices above | 0.10 ÷ 0.042 = 2.4 · 4 ÷ 0.042 = 95 |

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
