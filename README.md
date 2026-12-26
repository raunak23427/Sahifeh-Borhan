<div align="center">

<img src="./assets/sahifeh-borhan-hero-banner.png" width="100%" alt="Sahifeh Borhan (صحیفه برهان) — The Digital Living Soul of Nahj al-Balagha" />

<br />

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/LANG-ENGLISH-00FFCC?style=for-the-badge&labelColor=161B22" alt="English Documentation" /></a>
  <a href="README.fa.md"><img src="https://img.shields.io/badge/مستندات_فارسی-PERSIAN_DOCS-FFB84D?style=for-the-badge&labelColor=161B22" alt="مستندات فارسی صحیفه برهان" /></a>
  <a href="assets/video/sahifeh-borhan-intro.mp4"><img src="https://img.shields.io/badge/HD_VIDEO-WATCH_MP4-38BDF8?style=for-the-badge&labelColor=161B22" alt="Watch Full HD Intro Video" /></a>
  <a href="#nextjs-15-illuminated-sanctuary-studio"><img src="https://img.shields.io/badge/WEB_STUDIO-NEXT.JS_15-EAB308?style=for-the-badge&logo=nextdotjs&logoColor=EAB308&labelColor=161B22" alt="Next.js 15 Studio" /></a>
</p>

<!-- NATIONAL CULTURAL HERITAGE BANNER -->
<p>
  <img src="assets/diagrams/sahifeh-heritage-banner.svg" width="100%" alt="Sahifeh Borhan — National Cultural & Spiritual AI Initiative" />
</p>

<!-- INLINE AUTOPLAYING MOTION VIDEO SHOWCASE -->
<a href="assets/video/sahifeh-borhan-intro.mp4" title="Click to Watch Full HD 1280×720 Motion Video with Audio">
  <img src="assets/video/sahifeh-borhan-preview.webp" width="100%" alt="Sahifeh Borhan — Digital Living Soul of Nahj al-Balagha Animated Video" />
</a>

<p>
  <sub>▲ <strong>Live Motion Preview</strong> — <a href="assets/video/sahifeh-borhan-intro.mp4"><strong>Watch / Download Full HD 1280×720 MP4 (with Audio) ↗</strong></a> &nbsp;·&nbsp; <a href="README.fa.md"><strong>مطالعه مستندات کامل فارسی ↗</strong></a></sub>
</p>

<p>
  <img src="https://img.shields.io/badge/Architecture-7--Agent_Cognitive_Council-EAB308?style=flat-square&labelColor=161B22" alt="7-Agent Cognitive Council" />
  <img src="https://img.shields.io/badge/Providers-11_Local_%26_Cloud_LLMs-14B8A6?style=flat-square&labelColor=161B22" alt="11 Local and Cloud Providers" />
  <img src="https://img.shields.io/badge/Offline-Zero--Key_Knowledge_Graph-34D399?style=flat-square&labelColor=161B22" alt="Offline Knowledge Graph" />
  <img src="https://img.shields.io/badge/Tests-5%2F5_Passing-38BDF8?style=flat-square&labelColor=161B22" alt="5/5 Tests Passing" />
  <img src="https://img.shields.io/badge/License-MIT-FFB84D?style=flat-square&labelColor=161B22" alt="MIT License" />
</p>

<p>
  <strong><code>DEV BY: ARSHIAAI</code></strong> &nbsp;·&nbsp;
  <a href="https://github.com/arshiaseyedjalili"><strong>Arshia Seyedjalili ↗</strong></a> &nbsp;·&nbsp;
  <a href="https://arshiaseyedjalili.github.io/"><strong>3D AI Portfolio ↗</strong></a> &nbsp;·&nbsp;
  <a href="mailto:seyedjalili.ai@gmail.com"><strong>Contact</strong></a>
</p>

</div>

---

> ### A National Cultural & Spiritual AI Initiative — *The Digital Living Soul of Nahj al-Balagha*
>
> **Sahifeh Borhan (صحیفه برهان)** transforms *Nahj al-Balagha* from a static archive into a **living, multi-perspective, citation-grounded cognitive dialogue** (*نفس دیجیتال نهج‌البلاغه*). Rather than relying on a single generic prompt or locking users to one vendor API, Sahifeh Borhan orchestrates a **7-Agent Hierarchical Wisdom Council** grounded in authentic Arabic sermons (*خطبه*), letters (*نامه*), and wisdoms (*حکمت*), linguistic root analyses, and psychological/legal frameworks — **compatible with ANY local model or cloud API key**.

---

## System Architecture

<div align="center">
  <img src="assets/diagrams/sahifeh-architecture.svg" width="100%" alt="Sahifeh Borhan v2.0 7-Agent Council & Universal LLM Architecture" />
</div>

### The 7-Agent Hierarchical Cognitive Tree (`data/agent_structure.json`)

| ID | Agent Role (Persian) | Agent Role (English) | Nahj al-Balagha Grounding |
| :---: | :--- | :--- | :--- |
| **1** | **مدیر کل حکمت** | Grand Wisdom Synthesizer | Integrates all child branches & Quranic/Nahj synthesis |
| **2** | **روانشناس (طبیب روح)** | Spiritual Psychologist | Sermon 176 (*refreshment of hearts*), Wisdom 45 (*Psychological Capital*) |
| **3** | **حقوقدان (نگهبان حریم حق)** | Islamic Jurist & Justice Scholar | Sermon 15 (*proportional justice*), Letter 31 (*social harmony*) |
| **4** | **کارشناس کودک‌پروری** | Child Upbringing & Tarbiyah | Letter 31 (*«یَا بُنَيَّ» — heart-first tarbiyah*), Wisdom 39 |
| **5** | **زوج‌درمانگر** | Marriage & Family Counselor | Sermon 182 (*affection & mercy*), Letter 45 |
| **6** | **حقوق کودک** | Child Rights Advocate | Sermon 14 (*parental responsibility*), Letter 37 |
| **7** | **حقوق زنان** | Women's Dignity & Rights Scholar | Sermon 109 (*financial & personal dignity*), Letter 60 |

---

## Universal Any-Provider Local & Cloud LLM Engine

Connect **any** local inference engine or cloud API key via `.env`, CLI flags, or live inside the **Next.js 15 Studio Runtime Vault** (zero hardcoded keys, zero vendor lock-in):

| Provider ID | Type | Protocol | Default Endpoint / Model | API Key? |
| :--- | :---: | :---: | :--- | :---: |
| `ollama` | **LOCAL** | Native Ollama | `http://localhost:11434` · `qwen2.5:14b` | None |
| `lmstudio` | **LOCAL** | OpenAI-Compat | `http://localhost:1234/v1` · `local-model` | None |
| `vllm` | **LOCAL** | OpenAI-Compat | `http://localhost:8000/v1` · `Qwen/Qwen2.5-14B-Instruct` | Optional |
| `offline` | **LOCAL** | Deterministic Graph | `local://sahifeh-knowledge-graph` · `sahifeh-bm25-council-v2` | None |
| `gemini` | CLOUD | Native Gemini | `generativelanguage.googleapis.com/v1beta` · `gemini-2.5-flash` | Required |
| `openai` | CLOUD | Native OpenAI | `api.openai.com/v1` · `gpt-4o-mini` | Required |
| `anthropic` | CLOUD | Native Anthropic | `api.anthropic.com/v1` · `claude-3-7-sonnet-latest` | Required |
| `openrouter` | CLOUD | OpenAI-Compat | `openrouter.ai/api/v1` · 200+ models | Required |
| `deepseek` | CLOUD | OpenAI-Compat | `api.deepseek.com/v1` · `deepseek-chat` | Required |
| `groq` | CLOUD | OpenAI-Compat | `api.groq.com/openai/v1` · `llama-3.3-70b-versatile` | Required |
| `custom` | HYBRID | OpenAI-Compat | **ANY** custom proxy / Iranian gateway (AvalAI, Liara, GapGPT, Metis) | Optional |

---

### Stream a council answer

POST the same JSON as `/api/chat` to `/api/council/stream`. For example, with a local
Ollama model configured on the server, run

```sh
curl -N http://localhost:8051/api/council/stream \
  -H 'Content-Type: application/json' \
  -d '{"message":"What is justice?","provider_config":{"provider":"ollama"}}'
```

Each server-sent event contains a JSON object. Append each `delta` as received,
including whitespace. A successful stream ends with `{"done":true}`. An `error`
event means the answer is incomplete. Only the final synthesis streams. Set
`multi_step` to `false` to skip the initial specialist calls.

Ollama and OpenAI-compatible providers stream incrementally. Offline mode,
Gemini and Anthropic return one complete chunk. Use `/api/chat` for the full
response including citations and routing details.

## Next.js 15 Illuminated Sanctuary Studio

<div align="center">
  <img src="assets/sahifeh-borhan-studio-ui.png" width="100%" alt="Sahifeh Borhan v2.0 Next.js 15 Illuminated Sanctuary Studio" />
  <p><sub>▲ Live capture of <strong>Sahifeh Borhan Next.js 15 Studio</strong> — Midnight Emerald &amp; Tazhib Gold sanctuary with a 1-click Universal Local/Cloud API-Key Vault, interactive 7-Agent Cognitive Tree trace, Tone Switcher (Classical / Youth), and Arabic+Persian Nahj al-Balagha citation cards.</sub></p>
</div>

---

## Quickstart — CLI & Full-Stack Studio

```bash
git clone https://github.com/arshiaseyedjalili/Sahifeh-Borhan.git
cd Sahifeh-Borhan
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[web,dev]"

# List all 11 supported local & cloud LLM providers and the 7-Agent Cognitive Tree
sahifeh providers
sahifeh tree

# 1. Run 100% OFFLINE (zero API key, zero internet — deterministic Nahj al-Balagha Knowledge Graph)
sahifeh ask "در تربیت فرزند و آرامش دل، نهج‌البلاغه چه راهکاری دارد؟" --provider offline --tone classical

# 2. Connect to Local Ollama (Qwen 2.5 / Aya Expanse / Gemma 3 / Llama 3.3)
sahifeh ask "چگونه آرامش روحی در زندگی پیدا کنیم؟" --provider ollama --model qwen2.5:14b --tone youth

# 3. Connect ANY Cloud or Custom Gateway API Key (Gemini / OpenAI / Claude / OpenRouter / AvalAI)
sahifeh ask "حقوق و کرامت زنان در نهج‌البلاغه چیست؟" --provider gemini --api-key "$GEMINI_API_KEY"
sahifeh ask "عدالت اداری در نهج‌البلاغه" --provider custom --base-url https://api.avalai.ir/v1 --api-key "$KEY" --model gpt-4o-mini

# 4. Launch FastAPI Backend (port 8051) + Next.js 15 Illuminated Sanctuary Studio (port 3030)
sahifeh serve --port 8051
cd web && npm install && npm run dev
```

---

## Author & Attribution

Engineered by **[Arshia Seyedjalili (`ArshiaAi`)](https://github.com/arshiaseyedjalili)** — AI Engineer & Researcher · *Iran's AI Boy (پسر هوش مصنوعی ایران)*.  
Licensed under the [MIT License](LICENSE).
