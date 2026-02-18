# AI Business Agent

A ready-to-deploy AI chat agent for small businesses, powered by Claude API and FastAPI.

Give any local business a bilingual AI assistant that answers customer questions 24/7 — about hours, services, pricing, and more — with full business context baked into every response.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│  Embeddable Chat Widget (widget.js)                 │
│  Drop a <script> tag on any website                 │
└───────────────────┬─────────────────────────────────┘
                    │ POST /api/chat
                    ▼
┌─────────────────────────────────────────────────────┐
│  FastAPI Server (app.py)                            │
│  5 routes: health, config, chat, prompt-preview     │
└───────────────────┬─────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────┐
│  Prompt Assembly Pipeline (services/claude_chat.py) │
│                                                     │
│  7 layers assembled in order:                       │
│  1. Base prompt        (prompts/base.txt)           │
│  2. Tone instructions  (config → friendly/formal)   │
│  3. Escalation rules   (config → trigger list)      │
│  4. Prohibited topics  (config → topic list)        │
│  5. Vertical prompt    (prompts/{vertical}.txt)     │
│  6. Custom additions   (config → free text)         │
│  7. Business context   (config → hours/services)    │
└───────────────────┬─────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────┐
│  Claude API (Anthropic)                             │
│  Bilingual responses with full business knowledge   │
└─────────────────────────────────────────────────────┘
```

## Features

- **Bilingual by default** — Detects customer language and responds in English or Spanish
- **7-layer prompt pipeline** — Customize tone, escalation rules, prohibited topics, and more through config alone
- **Embeddable widget** — One `<script>` tag adds AI chat to any website
- **Vertical templates** — Prompt templates for different business types (service, retail, etc.)
- **Zero-database architecture** — All config stored in flat JSON files
- **Prompt preview** — Debug endpoint shows the fully assembled system prompt

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/ai-business-agent.git
cd ai-business-agent
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
```

### 3. Customize your business

Edit `data/config.json` with your business details:

```json
{
  "business_name": "Your Business Name",
  "owner_name": "Your Name",
  "phone": "+15551234567",
  "address": "123 Main St, Anytown, USA",
  "primary_language": "en",
  "vertical": "service",
  "tone": "friendly",
  "hours": {
    "mon": "9:00 AM - 5:00 PM",
    "sat": "10:00 AM - 2:00 PM",
    "sun": "Closed"
  },
  "services": [
    {"name": "Consultation", "description": "Free initial consultation"}
  ],
  "escalation_triggers": ["complaint", "refund", "legal"],
  "prohibited_topics": ["competitor pricing"]
}
```

### 4. Run

```bash
uvicorn app:app --reload --port 8000
```

Visit `http://localhost:8000` to verify the server is running.

### 5. Embed the widget

Add this to any website's HTML:

```html
<script src="http://localhost:8000/widget/widget.js"
        data-color="#1B5E20"
        data-accent="#F9A825"
        data-position="bottom-right"
        data-lang="en"
        data-api-url="http://localhost:8000">
</script>
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Health check |
| `GET` | `/health` | Health status |
| `GET` | `/api/config` | Get business configuration |
| `POST` | `/api/config` | Update business configuration |
| `POST` | `/api/chat` | Send a message to the AI agent |
| `GET` | `/api/prompt-preview` | View the assembled system prompt |

### Chat Request

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What are your hours?", "history": []}'
```

### Chat Response

```json
{
  "response": "We're open Monday through Friday, 9 AM to 5 PM, and Saturday 10 AM to 2 PM. We're closed on Sundays. Is there anything else I can help you with?"
}
```

## Configuration Reference

| Field | Type | Description |
|-------|------|-------------|
| `business_name` | string | Displayed name of the business |
| `owner_name` | string | Owner's name (used in escalation) |
| `phone` | string | Business phone number |
| `address` | string | Physical address |
| `primary_language` | `"en"` \| `"es"` | Default language for responses |
| `vertical` | string | Business type — loads `prompts/{vertical}.txt` |
| `tone` | `"friendly"` \| `"professional"` \| `"formal"` | Conversation tone |
| `hours` | object | Day-of-week → hours string mapping |
| `services` | array | List of services (name + description) |
| `unique_selling_points` | array | Business differentiators |
| `escalation_triggers` | array | Keywords that trigger "call the owner" |
| `prohibited_topics` | array | Topics the AI will decline to discuss |
| `system_prompt_additions` | string | Free-text additions to the system prompt |

## Adding a New Vertical

1. Create `prompts/your-vertical.txt` with industry-specific guidelines
2. Set `"vertical": "your-vertical"` in `data/config.json`
3. The prompt pipeline automatically loads and appends it

Example verticals: `service`, `bodega`, `restaurant`, `salon`, `auto-repair`

## Widget Customization

| Attribute | Default | Description |
|-----------|---------|-------------|
| `data-color` | `#1B5E20` | Primary color (header, bubble) |
| `data-accent` | `#F9A825` | Accent color (send button) |
| `data-position` | `bottom-right` | `bottom-right` or `bottom-left` |
| `data-lang` | `en` | Widget UI language (`en` or `es`) |
| `data-api-url` | `http://localhost:8000` | Backend API URL |
| `data-greeting` | Auto | Custom greeting message |

## Project Structure

```
ai-business-agent/
├── app.py                    # FastAPI application (5 routes)
├── services/
│   ├── claude_chat.py        # 7-layer prompt assembly + Claude API
│   └── data_store.py         # Flat-file JSON read/write helpers
├── prompts/
│   ├── base.txt              # Base system prompt template
│   └── service.txt           # Service business vertical prompt
├── data/
│   └── config.json           # Business configuration
├── widget/
│   └── widget.js             # Embeddable chat widget
├── templates/
│   └── starter/
│       └── index.html        # Starter website template
├── requirements.txt
├── .env.example
└── .gitignore
```

## Tech Stack

- **Backend:** Python 3.10+, FastAPI, Uvicorn
- **AI:** Anthropic Claude API (claude-sonnet-4-20250514)
- **Frontend:** Vanilla JavaScript (no build step)
- **Storage:** Flat-file JSON (no database required)

## License

MIT
