# AI-Powered Multi-Project Suite

## Overview
This repository explores how to leverage AI models—both local models (using Ollama) and frontier models (e.g., OpenAI GPT)—for practical, real-world use cases.

**The goal is to:**
- Experiment with LLM models and explore their capabilities
- Apply Python architecture best practices and web scraping libraries  
- Build projects that progress from basic to advanced AI applications
- Learn minimal, secure coding practices with maximum impact

## Clean, Minimal Architecture
**Total: 10 essential files, ~1,500 lines of clean, documented code**
```
scrapers/
├── main.py                  # 🚀 Simple launcher for all programs
├── website_summarizer.py    # 🌐 Web content summarization with AI
├── tsg_generator.py         # 📚 Technical Solutions Guide generator  
├── crypto_tracker.py       # 💰 Cryptocurrency analysis with APIs
├── AI.py                    # 🤖 Centralized AI provider management
├── scrapperfunction.py      # 🔧 Common web scraping functions
├── README.md                # 📖 Documentation
├── RULES.md                 # ⚖️  Non-negotiable development standards
├── pyproject.toml           # 📦 UV dependency management
└── .venv/                   # 🔒 Isolated Python environment
```

## Completed Projects ✅
All three AI-powered scraping programs are now complete and functional:

### 1. Web Page Summarizer ✅
**Purpose:** Automatically summarize content from any URL  
**Features:** Dynamic AI model selection, user-configurable summary length (50-2000 words), content extraction, file saving  
**Usage:** `uv run python website_summarizer.py`

### 2. TSG Generator ✅
**Purpose:** Generate Technical Solutions Guides from domain resources  
**Features:** Multi-page crawling, problem-based content filtering, markdown output  
**Usage:** `uv run python tsg_generator.py`

### 3. CryptoTrader Assistant ✅
**Purpose:** Analyze cryptocurrency news for trading insights  
**Features:** API integration (CoinGecko, CryptoCompare), sentiment scoring, trading recommendations  
**Data Sources:** Real-time crypto APIs + fallback web scraping  
**Usage:** `uv run python crypto_tracker.py`

## Key Features
- **Centralized AI Management:** All programs use shared AI provider selection from `AI.py`
- **Dynamic Model Detection:** Automatically detects installed Ollama models
- **Multi-provider Support:** Seamlessly switch between OpenAI and Ollama models
- **Enhanced Web Scraping:** Fixed content extraction, works with Wikipedia, Stack Overflow, Medium, GitHub
- **Smart Error Handling:** Specific messages for blocked sites, helpful troubleshooting guidance
- **Security Focused:** Input validation, environment variables, safe error handling
- **Modular Design:** Common functions centralized in `AI.py` and `scrapperfunction.py`  
**Implementation:** Specialized scraping for crypto news sites + sentiment analysis
**Next steps** - Integrate with email/ trading tool API 

### 4. Advanced AI Integration (Future)
- Combine local models (Ollama) and frontier models (OpenAI API) for hybrid workflows or choose individual ones
- Track token usage for cost optimization  
- Implement intelligent model selection based on task complexity
- Show all available models/ token cost/ pros and cons/ parameters

## Development Principles
- **Minimal Surface Area:** Edit existing files first, justify new files
- **Security by Default:** Environment variables, input validation, safe error handling
- **Efficiency:** Standard library first, composable functions, no over-engineering
- **Inline Clarity:** Every line commented, type hints, self-documenting code

## Quick Start
```bash
# Launch main menu (choose from 3 AI scrapers)
uv run python main.py

# Run individual programs directly:
uv run python website_summarizer.py    # Website summarization (works with Wikipedia!)
uv run python tsg_generator.py         # Technical solutions guides  
uv run python crypto_tracker.py        # Crypto news analysis

# Test AI providers (OpenAI + Ollama)
uv run python website_summarizer.py --test

# Check dependencies
uv pip list
```

## Next Steps
1. Add AI summarization to existing scraper (Project #1)
2. Implement intelligent link filtering (Project #2) 
3. Add crypto news source integration (Project #3)
4. Explore hybrid local/cloud AI workflows

Each project builds on the minimal foundation, adding AI capabilities incrementally while maintaining clean, secure, efficient code.