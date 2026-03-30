# AI Web Scraper

LLM-powered web scraper that takes a natural language query, searches Google for relevant pages, fetches them with Playwright (using proxy and user-agent rotation), and uses an LLM to extract structured tabular data.

## Features

- Natural language queries (describe the data you want)
- LLM-generated Google search queries
- Playwright-based page fetching with JS rendering
- Proxy rotation (public lists, custom file, or custom API)
- User-agent rotation (20+ browser strings)
- LLM-powered structured data extraction
- Automatic deduplication
- JSON and CSV output
- CLI and web dashboard interfaces

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/youruser/ai-web-scraper.git
cd ai-web-scraper
pip install -e ".[dev]"
playwright install chromium
```

### 2. Configure

Copy the example environment file and add your OpenRouter API key:

```bash
cp .env.example .env
```

Edit `.env` and set your key:

```
OPENROUTER_API_KEY=your_key_here
```

Get a free API key at [openrouter.ai/keys](https://openrouter.ai/keys).

### 3. Run

**CLI mode:**

```bash
ai-scraper scrape "top 50 SaaS companies with name, website, and pricing"
```

**Web mode:**

```bash
ai-scraper serve
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

## Configuration

All configuration is via environment variables (or `.env` file):

| Variable | Default | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | (required) | Your OpenRouter API key |
| `OPENROUTER_MODEL` | `meta-llama/llama-3.1-8b-instruct:free` | LLM model to use |
| `PROXY_MODE` | `public` | Proxy source: `public`, `custom_list`, `custom_service` |
| `PROXY_CUSTOM_LIST_PATH` | - | Path to file with one proxy per line |
| `PROXY_CUSTOM_SERVICE_URL` | - | URL of proxy API service |
| `PROXY_ROTATION_STRATEGY` | `round_robin` | Proxy rotation: `round_robin` or `random` |

## Output

Results are saved to the `results/` directory as both JSON and CSV files, named by query ID.

## Running Tests

```bash
pytest
```
