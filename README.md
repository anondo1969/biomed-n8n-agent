# BioMed n8n Agent

> Biomedical AI research assistant using n8n + OpenWebUI

## Features

- **PubMed Search** - Search 35M+ biomedical papers
- **Gene Lookup** - UniProt gene/protein information
- **Drug Info** - ChEMBL drug database queries
- **Chat Interface** - Natural language queries via OpenWebUI

## Quick Start

```bash
# 1. Clone and enter directory
git clone https://github.com/youruser/biomed-n8n-agent.git
cd biomed-n8n-agent

# 2. Set up environment
cp .env.example .env
# Edit .env - add your OPENAI_API_KEY

# 3. Start services
docker compose up -d

# 4. Access
# n8n: http://localhost:5678 (admin / BioMedAgent2025!)
# OpenWebUI: http://localhost:3000
```

## Project Structure

```
biomed-n8n-agent/
├── .env                    # Your config (don't commit!)
├── .env.example            # Template
├── .gitignore
├── docker-compose.yml
├── README.md
├── workflows/
│   ├── biomed-agent-workflow.json      # Main workflow
│   ├── pubmed-search-subworkflow.json  # PubMed tool
│   ├── gene-info-subworkflow.json      # Gene tool
│   └── drug-lookup-subworkflow.json    # Drug tool
├── openwebui/
│   └── n8n-pipe-function.py            # Chat integration
```

## Setup Steps

### 1. Configure Environment

Edit `.env`:
```bash
OPENAI_API_KEY=sk-proj-your-key-here
N8N_WEBHOOK_BEARER_TOKEN=generate-with-openssl-rand-hex-32
```

### 2. Start Services

```bash
docker compose up -d
docker compose ps  # Verify all running
```

### 3. Import Workflows in n8n

1. Open http://localhost:5678
2. Login: `admin` / `BioMedAgent2025!`
3. **Create OpenAI credential:**
   - Credentials → Add → OpenAI API → Enter key → Save
4. **Create webhook auth credential:**
   - Credentials → Add → Header Auth
   - Name: `Authorization`
   - Value: `Bearer YOUR_TOKEN` (from .env)
5. **Import workflows** (in this order):
   - `pubmed-search-subworkflow.json`
   - `gene-info-subworkflow.json`
   - `drug-lookup-subworkflow.json`
   - `biomed-agent-workflow.json`
6. **Open main workflow:**
   - Click "OpenAI Model" → Select your credential
   - Click "Webhook" → Select Header Auth credential
   - Click each Tool → Select matching subworkflow
7. **Save & Activate** (green toggle)

### 4. Set Up OpenWebUI

1. Open http://localhost:3000
2. Create admin account
3. Admin → Functions → Create
4. Paste `openwebui/n8n-pipe-function.py`
5. Save → Click Settings (gear icon)
6. Set:
   - `n8n_url`: `http://n8n:5678/webhook/biomed-agent`
   - `n8n_bearer_token`: Your token (from .env, no "Bearer" prefix)
7. Enable the function

### 5. Test

In OpenWebUI chat, select "🧬 BioMed Research Agent" and try:
```
What is the function of BRCA1?
```

## Token Alignment

**CRITICAL:** These must match:

| Location | Value |
|----------|-------|
| `.env` → `N8N_WEBHOOK_BEARER_TOKEN` | `abc123...` |
| n8n Header Auth credential → Value | `Bearer abc123...` |
| OpenWebUI pipe → `n8n_bearer_token` | `abc123...` |

## Example Queries

```
Search PubMed for CRISPR therapy papers from 2024
What genes are associated with Alzheimer's disease?
Tell me about metformin's mechanism of action
What is the function of TP53?
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| 401 Unauthorized | Check token alignment (see above) |
| 404 Not Found | Activate workflow in n8n (green toggle) |
| Connection Error | Use `http://n8n:5678` not `localhost` in pipe |
| No response | Check n8n logs: `docker compose logs n8n` |

## Commands

```bash
docker compose up -d      # Start
docker compose down       # Stop
docker compose logs -f    # View logs
docker compose restart    # Restart all
```

## Contact

**[Mahbub Ul Alam](https://www.linkedin.com/in/anondo/)** - SciLifeLab Data Centre (mahbub.ul.alam@scilifelab.se)

## License

MIT