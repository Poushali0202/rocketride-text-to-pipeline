# 🚀 RocketRide Text-to-Pipeline AI Agent

> **Transform natural language into fully deployed, live RocketRide AI pipelines — instantly.**

Built on top of the [RocketRide OSS engine](https://github.com/rocketride-org/rocketride-server), this agent lets anyone describe what they want in plain English and automatically architects, generates, and deploys a working RocketRide pipeline — complete with real-time visual flow animation in VS Code.

---

## ✨ What It Does

```
"Build a pipeline that takes chat input and generates jokes using OpenAI"
                              ↓
        [GPT-4o Pipeline Architect Agent]
                              ↓
         Generated .pipe file deployed to RocketRide Engine
                              ↓
    Input Node ──→ [LLM Node flashes BLUE] ──→ Output Node
```

1. **Describe** your pipeline in plain English
2. **Agent generates** a valid `.pipe` JSON file using GPT-4o
3. **Pipeline deploys** live to the RocketRide engine (Docker)
4. **Visual DAG** animates end-to-end in VS Code with FLOW/TRACE/TOKENS monitoring

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Streamlit UI / CLI                │
│         (app.py / run_pipeline.py)                  │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│           LangChain + GPT-4o Pipeline Architect     │
│                    (agent.py)                       │
│  • Parses user intent                               │
│  • Generates valid .pipe JSON schema                │
│  • Injects API keys + unique project GUID           │
│  • Ensures correct field ordering for VS Code       │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│         RocketRide Engine (Docker / On-Prem)        │
│              localhost:5565                         │
│  • chat node    → Accepts user input                │
│  • llm_openai   → Calls OpenAI API                  │
│  • response     → Returns answer                   │
└─────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Pipeline Architect** | LangChain + GPT-4o (`langchain-openai`) |
| **UI** | Streamlit |
| **CLI** | Python (`run_pipeline.py`) |
| **Pipeline Engine** | RocketRide OSS (Docker) |
| **Visualizer** | RocketRide VS Code Extension |
| **Container** | Docker Compose |
| **Auth/Secrets** | python-dotenv |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Docker Desktop
- VS Code with [RocketRide extension](https://marketplace.visualstudio.com/items?itemName=rocketride.rocketride)
- OpenAI API Key

### 1. Clone & Install
```bash
git clone https://github.com/YOUR_USERNAME/rocketride-text-to-pipeline.git
cd rocketride-text-to-pipeline
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 3. Start the RocketRide Engine
```bash
docker-compose up -d
```

### 4. Run the Streamlit UI
```bash
streamlit run app.py
```
Open `http://localhost:8501`, describe your pipeline, and download the generated `.pipe` file.

### 5. Deploy & Visualize
- Open the downloaded `.pipe` file in VS Code
- Click the **▶ Play** button in the RocketRide visualizer
- Click **Chat Now** and watch the pipeline animate live!

### 6. CLI Mode
```bash
# Run with any prompt directly
python run_pipeline.py "Tell me three jokes about space and AI"

# Or run interactively
python run_pipeline.py
```

---

## 📁 Project Structure

```
text-to-pipeline-agent/
├── agent.py              # GPT-4o pipeline architect (core logic)
├── app.py                # Streamlit UI
├── run_pipeline.py       # CLI executor + VS Code visualizer trigger
├── docker-compose.yml    # RocketRide engine container
├── .env.example          # Environment variable template
└── README.md
```

---

## 🔍 How the Agent Works

The agent (`agent.py`) uses a structured GPT-4o call to generate valid RocketRide pipeline JSON, then applies **industrial-strength post-processing**:

1. **Unique GUID** — generates a fresh `project_id` so VS Code tracks each run
2. **API Key Injection** — reads from `.env` and injects directly into node config
3. **Schema Ordering** — ensures `components` array is first (required by VS Code extension)

```python
# Example generated pipeline (simplified)
{
  "components": [
    { "id": "chat_1", "provider": "chat", ... },
    { "id": "llm_1",  "provider": "llm_openai", "config": { "openai-4o": { "apikey": "..." } } },
    { "id": "response_1", "provider": "response_answers", ... }
  ],
  "source": "chat_1",
  "project_id": "b39b93ae-764f-49e5-b374-9fcf0898692f"
}
```

---

## 🤝 OSS Contributions

As part of building this project, I identified and fixed bugs in the upstream RocketRide server:

- **PR #X** — [Brief description of fix]
- **PR #Y** — [Brief description of fix]

---

## 📄 License

MIT — built on top of [RocketRide OSS](https://github.com/rocketride-org/rocketride-server) (Apache 2.0)
