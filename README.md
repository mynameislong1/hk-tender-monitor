
# AI Procurement & Tender Monitor (HK Edition)

An automated workflow tool powered by LLM APIs to aggregate, parse, and summarize public institutional procurement notices and tender specifications in real time.

## Key Features
- **Automated Scraping**: Scheduled Dockerized crawler targeting public school and NGO tender portals.
- **LLM Spec Extraction**: Uses structured JSON prompting to extract hardware requirements, submission deadlines, and compliance checklists.
- **Instant Dashboard**: Lightweight web interface for rapid filtering and supplier margin estimation.

## Tech Stack
- Python 3.11 / Playwright / FastAPI
- Docker & Containerized Cron Jobs
- LLM Structured Outputs (Grok / OpenAI compatible endpoints)
