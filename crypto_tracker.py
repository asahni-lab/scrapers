# CRYPTO TRACKER ASSISTANT
# Purpose: Track cryptocurrency news and provide trading insights
# Usage: python crypto_tracker.py

import sys
import re
import os
import requests
import json
from datetime import datetime
from urllib.parse import urlparse
from scrapperfunction import scrape_url, validate_url
from AI import get_ai_provider, select_ai_provider



# Crypto API endpoints (Much more reliable than scraping)
CRYPTO_API_SOURCES = {
    "coingecko": {
        "name": "CoinGecko",
        "base_url": "https://api.coingecko.com/api/v3",
        "news_endpoint": "/news",
        "free_tier": "50 calls/minute",
        "description": "Comprehensive crypto data and news"
    },
    "cryptocompare": {
        "name": "CryptoCompare", 
        "base_url": "https://min-api.cryptocompare.com",
        "news_endpoint": "/data/v2/news/",
        "free_tier": "100,000 calls/month",
        "description": "High-quality news aggregation"
    },
    "newsapi": {
        "name": "NewsAPI.org",
        "base_url": "https://newsapi.org/v2",
        "news_endpoint": "/everything",
        "free_tier": "1,000 requests/day", 
        "description": "Mainstream news sources with crypto filter"
    },
    "coinmarketcap": {
        "name": "CoinMarketCap",
        "base_url": "https://pro-api.coinmarketcap.com/v1",
        "news_endpoint": "/content/latest",
        "free_tier": "333 calls/day",
        "description": "Most trusted crypto data source"
    }
}

# Fallback scraper sources (if APIs are unavailable)
SCRAPER_FALLBACK_SOURCES = {
    "medium_crypto": "https://medium.com/tag/cryptocurrency",
    "hackernoon": "https://hackernoon.com/tagged/cryptocurrency",
    "reddit_crypto": "https://www.reddit.com/r/CryptoCurrency/hot/"
}

def fetch_crypto_news_api(crypto_name: str, source: str = "coingecko", limit: int = 5) -> list:
    """Fetch crypto news from API sources"""
    
    if source not in CRYPTO_API_SOURCES:
        print(f"❌ Unknown API source: {source}")
        return []
    
    api_info = CRYPTO_API_SOURCES[source]
    print(f"📡 Fetching news from {api_info['name']} API...")
    
    try:
        if source == "coingecko":
            # CoinGecko news API (no auth required)
            url = f"{api_info['base_url']}{api_info['news_endpoint']}"
            headers = {'User-Agent': 'CryptoTracker/1.0'}
            params = {'page': 1}  # Add required page parameter
            response = requests.get(url, headers=headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                news_items = []
                for item in data.get('data', [])[:limit]:
                    news_items.append({
                        'title': item.get('title', ''),
                        'content': item.get('description', ''),
                        'url': item.get('url', ''),
                        'published': item.get('created_at', ''),
                        'source': 'CoinGecko'
                    })
                return news_items
            
        elif source == "cryptocompare":
            # CryptoCompare news API (no auth required for basic)
            url = f"{api_info['base_url']}{api_info['news_endpoint']}"
            params = {'lang': 'EN', 'sortOrder': 'latest'}
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                news_items = []
                for item in data.get('Data', [])[:limit]:
                    news_items.append({
                        'title': item.get('title', ''),
                        'content': item.get('body', ''),
                        'url': item.get('url', ''),
                        'published': item.get('published_on', ''),
                        'source': 'CryptoCompare'
                    })
                return news_items
                
        # For NewsAPI and CoinMarketCap, we'd need API keys
        # So we'll show how to set them up but use fallback for now
        else:
            print(f"💡 {api_info['name']} requires API key setup")
            print(f"   Free tier: {api_info['free_tier']}")
            print("   Using fallback scraper sources...")
            return []
            
    except requests.exceptions.RequestException as e:
        print(f"❌ API request failed: Connection error")
        return []
    except json.JSONDecodeError:
        print(f"❌ API response invalid: Could not parse JSON")
        return []
    except Exception as e:
        print(f"❌ API error: {str(e)}")
        return []
    
    return []

def analyze_crypto_news(news_content: str, crypto_name: str, provider: str, selected_model: str = None) -> dict:
    """Analyze cryptocurrency news for trading insights"""
    print(f"🤖 Analyzing {crypto_name} sentiment with {provider.upper()}...")
    
    analysis_prompt = f"""Analyze this cryptocurrency news content for {crypto_name} trading insights:

CRYPTO: {crypto_name}
NEWS CONTENT: {news_content[:4000]}

Provide detailed analysis in this exact format:

SENTIMENT: [Bullish/Bearish/Neutral]
CONFIDENCE: [1-10 scale]
RECOMMENDATION: [STRONG BUY/BUY/HOLD/SELL/STRONG SELL]
RISK LEVEL: [Low/Medium/High/Extreme]

KEY FACTORS:
• [Factor 1 - positive/negative impact]
• [Factor 2 - positive/negative impact]  
• [Factor 3 - positive/negative impact]

PRICE IMPACT: [Expected short-term price movement and reasoning]

TRADING STRATEGY: [Specific actionable advice for traders]

TIMELINE: [Short-term (1-7 days) / Medium-term (1-4 weeks) outlook]

Be specific about why you reached these conclusions based on the news content."""

    try:
        ai = get_ai_provider(provider, selected_model)
        
        response = ai.client.chat.completions.create(
            model=ai.model,
            messages=[
                {"role": "system", "content": f"You are a professional cryptocurrency analyst specializing in {crypto_name} market analysis."},
                {"role": "user", "content": analysis_prompt}
            ],
            max_tokens=600,
            temperature=0.4  # Lower temperature for more consistent analysis
        )
        
        analysis_text = response.choices[0].message.content
        
        # Parse the analysis into structured data
        analysis_dict = {
            "crypto": crypto_name,
            "full_analysis": analysis_text,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Extract key metrics using regex
        try:
            sentiment_match = re.search(r'SENTIMENT:\s*([^\n]+)', analysis_text, re.IGNORECASE)
            analysis_dict["sentiment"] = sentiment_match.group(1).strip() if sentiment_match else "Unknown"
            
            confidence_match = re.search(r'CONFIDENCE:\s*([^\n]+)', analysis_text, re.IGNORECASE)
            analysis_dict["confidence"] = confidence_match.group(1).strip() if confidence_match else "Unknown"
            
            recommendation_match = re.search(r'RECOMMENDATION:\s*([^\n]+)', analysis_text, re.IGNORECASE)
            analysis_dict["recommendation"] = recommendation_match.group(1).strip() if recommendation_match else "Unknown"
            
            risk_match = re.search(r'RISK LEVEL:\s*([^\n]+)', analysis_text, re.IGNORECASE)
            analysis_dict["risk_level"] = risk_match.group(1).strip() if risk_match else "Unknown"
        except:
            pass  # Keep full analysis even if parsing fails
        
        return analysis_dict
        
    except Exception as e:
        return {
            "error": f"Analysis failed: {str(e)}",
            "crypto": crypto_name,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

def get_crypto_news_sources(crypto_name: str, use_api: bool = True) -> list:
    """Get crypto news from APIs (preferred) or fallback to scraper sources"""
    
    if use_api:
        # Try to fetch from APIs first
        print("🔄 Trying API sources (more reliable)...")
        
        # Try CoinGecko first (no API key required)
        news_items = fetch_crypto_news_api(crypto_name, "coingecko", limit=3)
        if news_items:
            return [item['content'] for item in news_items if item['content']]
        
        # Try CryptoCompare as backup
        news_items = fetch_crypto_news_api(crypto_name, "cryptocompare", limit=3)
        if news_items:
            return [item['content'] for item in news_items if item['content']]
        
        print("⚠️  APIs unavailable, falling back to web scraping...")
    
    # Fallback to scraper-friendly sources
    sources = []
    crypto_lower = crypto_name.lower()
    
    # Use fallback scraper sources
    sources.extend([
        "https://medium.com/tag/cryptocurrency",
        "https://hackernoon.com/tagged/cryptocurrency"
    ])
    
    # Add crypto-specific sources
    if "bitcoin" in crypto_lower or "btc" in crypto_lower:
        sources.extend([
            "https://medium.com/tag/bitcoin",
            "https://hackernoon.com/tagged/bitcoin"
        ])
    elif "ethereum" in crypto_lower or "eth" in crypto_lower:
        sources.extend([
            "https://medium.com/tag/ethereum", 
            "https://hackernoon.com/tagged/ethereum"
        ])
    
    return sources[:3]  # Return top 3 scraper sources

def track_multiple_sources(crypto_name: str, provider: str, selected_model: str = None, max_sources: int = 3) -> list:
    """Track crypto across multiple sources (APIs + scraping)"""
    print(f"📰 Tracking {crypto_name} across multiple sources...")
    analyses = []
    
    # Method 1: Try API sources first (more reliable)
    print("\n🔄 Step 1: Fetching from crypto APIs...")
    api_news = []
    
    # Try CoinGecko API
    coingecko_news = fetch_crypto_news_api(crypto_name, "coingecko", limit=2)
    if coingecko_news:
        api_news.extend(coingecko_news[:2])
        
    # Try CryptoCompare API  
    cryptocompare_news = fetch_crypto_news_api(crypto_name, "cryptocompare", limit=2)
    if cryptocompare_news:
        api_news.extend(cryptocompare_news[:2])
    
    # Analyze API news
    for i, news_item in enumerate(api_news[:max_sources], 1):
        if news_item['content']:
            print(f"\n� API Source {i}: {news_item['source']}")
            print(f"📰 Title: {news_item['title'][:60]}...")
            
            analysis = analyze_crypto_news(news_item['content'], crypto_name, provider, selected_model)
            analysis['source_url'] = news_item.get('url', 'API Source')
            analysis['source_title'] = news_item['title']
            analysis['source_type'] = 'API'
            analyses.append(analysis)
            print(f"✅ Analyzed API content")
    
    # Method 2: If we need more sources, try web scraping
    if len(analyses) < max_sources:
        remaining = max_sources - len(analyses)
        print(f"\n🔄 Step 2: Scraping additional sources ({remaining} needed)...")
        
        scraper_sources = get_crypto_news_sources(crypto_name, use_api=False)
        
        for i, source_url in enumerate(scraper_sources[:remaining], 1):
            print(f"\n📄 Scraper Source {i}: {urlparse(source_url).netloc}")
            
            scrape_result = scrape_url(source_url)
            if scrape_result and scrape_result['word_count'] > 200:
                print(f"✅ Content extracted: {scrape_result['word_count']} words")
                
                analysis = analyze_crypto_news(scrape_result['text'], crypto_name, provider, selected_model)
                analysis['source_url'] = source_url
                analysis['source_title'] = scrape_result['title']
                analysis['source_type'] = 'Scraped'
                analyses.append(analysis)
            else:
                print(f"❌ Skipped - site blocked or insufficient content")
    
    if not analyses:
        print("❌ No sources provided sufficient content for analysis")
        print("💡 Try using individual article URLs or check API status")
    
    return analyses

def display_analysis_summary(analyses: list, crypto_name: str):
    """Display a summary of all analyses"""
    if not analyses:
        print("❌ No analyses to display")
        return
    
    print("\n" + "=" * 80)
    print(f"📊 {crypto_name.upper()} TRADING ANALYSIS SUMMARY")
    print("=" * 80)
    
    # Count sentiment distribution
    sentiments = []
    recommendations = []
    
    for analysis in analyses:
        if "sentiment" in analysis:
            sentiments.append(analysis["sentiment"])
        if "recommendation" in analysis:
            recommendations.append(analysis["recommendation"])
    
    # Display overall consensus
    if sentiments:
        print(f"📈 SENTIMENT CONSENSUS: {', '.join(sentiments)}")
    if recommendations:
        print(f"💼 RECOMMENDATION CONSENSUS: {', '.join(recommendations)}")
    
    print(f"📅 Analysis Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📊 Sources Analyzed: {len(analyses)}")
    
    # Display each analysis
    for i, analysis in enumerate(analyses, 1):
        print(f"\n" + "-" * 60)
        print(f"SOURCE {i}: {urlparse(analysis.get('source_url', 'Unknown')).netloc.upper()}")
        print("-" * 60)
        
        if 'error' in analysis:
            print(f"❌ {analysis['error']}")
        else:
            print(analysis['full_analysis'])
    
    print("=" * 80)

def main():
    """Crypto Tracker Assistant - Analyze cryptocurrency news and trends"""
    print("💰 CRYPTO TRACKER ASSISTANT")
    print("=" * 50)
    print("Track cryptocurrency news and get AI-powered trading insights")
    print()
    print("📡 Data Sources:")
    print("   • CoinGecko API (50 calls/min free)")
    print("   • CryptoCompare API (100k calls/month free)")
    print("   • Fallback: Medium, HackerNoon scraping")
    print("   • Manual: Individual article URLs")
    print()
    
    # Get cryptocurrency name
    crypto_name = input("Enter cryptocurrency name (e.g., Bitcoin, Ethereum, Dogecoin): ").strip()
    if not crypto_name:
        print("❌ Cryptocurrency name required")
        return
    
    print(f"\n🎯 Tracking: {crypto_name.upper()}")
    
    # Choose analysis method
    print("\nAnalysis Options:")
    print("1. Analyze specific news URL")
    print("2. Auto-track from APIs + multiple sources (recommended)")
    
    choice = input("Select option (1-2) [2]: ").strip()
    
    # Choose AI provider using centralized function
    provider, selected_model = select_ai_provider()
    
    print(f"\n🔄 STARTING CRYPTO ANALYSIS...")
    print(f"🎯 Crypto: {crypto_name.upper()}")
    print(f"🤖 AI Provider: {provider.upper()}")
    if selected_model:
        print(f"🧠 Model: {selected_model}")
    print("-" * 50)
    
    if choice == "1":
        # Single URL analysis
        news_url = input("\nEnter crypto news URL: ").strip()
        if not validate_url(news_url):
            print("❌ Invalid URL format")
            return
        
        print(f"📄 Analyzing: {news_url}")
        
        scrape_result = scrape_url(news_url)
        if not scrape_result:
            print("❌ Failed to scrape news content")
            print("💡 Common issues:")
            print("   • Many crypto news sites block automated access")
            print("   • Try individual article URLs instead of home pages")
            print("   • Reddit crypto discussions often work better")
            print("   • Look for sites that allow scraping")
            print("\n🔄 Alternative sources:")
            print("   • Reddit: r/cryptocurrency, r/bitcoin posts")
            print("   • Medium articles about crypto")
            print("   • Academic papers or research sites")
            return
        
        print(f"✅ Content extracted: {scrape_result['word_count']} words")
        
        analysis = analyze_crypto_news(scrape_result['text'], crypto_name, provider, selected_model)
        
        if 'error' in analysis:
            print(f"❌ Analysis failed: {analysis['error']}")
            return
        
        # Display single analysis
        print("\n" + "=" * 80)
        print(f"📋 {crypto_name.upper()} NEWS ANALYSIS")
        print("=" * 80)
        print(f"📰 Source: {news_url}")
        print(f"📰 Title: {scrape_result['title']}")
        print("-" * 80)
        print(analysis['full_analysis'])
        print("=" * 80)
        
        analyses = [analysis]
        
    else:
        # Multiple sources analysis
        max_sources = 2  # Limit to prevent too many API calls
        analyses = track_multiple_sources(crypto_name, provider, selected_model, max_sources)
        
        if not analyses:
            print("❌ No analyses completed successfully")
            return
        
        display_analysis_summary(analyses, crypto_name)
    
    # Save analysis to file
    save_choice = input("\n💾 Save analysis to file? (y/n): ").strip().lower()
    if save_choice in ['y', 'yes']:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"crypto_analysis_{crypto_name.lower()}_{timestamp}.md"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"# {crypto_name.upper()} Crypto Analysis\n\n")
                f.write(f"**Analysis Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(f"**AI Provider:** {provider.upper()}\n\n")
                f.write(f"**Sources Analyzed:** {len(analyses)}\n\n")
                f.write("---\n\n")
                
                for i, analysis in enumerate(analyses, 1):
                    f.write(f"## Analysis {i}\n\n")
                    if 'source_url' in analysis:
                        f.write(f"**Source:** {analysis['source_url']}\n\n")
                    if 'source_title' in analysis:
                        f.write(f"**Title:** {analysis['source_title']}\n\n")
                    
                    if 'error' in analysis:
                        f.write(f"**Error:** {analysis['error']}\n\n")
                    else:
                        f.write(analysis['full_analysis'])
                        f.write("\n\n")
                    
                    f.write("---\n\n")
            
            print(f"✅ Analysis saved to: {filename}")
        except Exception as e:
            print(f"❌ Failed to save file: {str(e)}")
    
    # Display disclaimer
    print("\n⚠️  DISCLAIMER:")
    print("This analysis is for informational purposes only.")
    print("Cryptocurrency investments carry significant risks.")
    print("Always do your own research before making trading decisions.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Crypto Tracker interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)