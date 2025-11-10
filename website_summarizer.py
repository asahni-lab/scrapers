# WEBSITE SUMMARIZER
# Purpose: Scrape any website and generate AI-powered summaries
# Usage: python website_summarizer.py

import sys
from datetime import datetime
from scrapperfunction import scrape_url, validate_url
from AI import get_ai_provider, select_ai_provider, test_ai_provider, get_ollama_models

def main():
    """Website Summarizer - Extract and summarize web content"""
    print("🌐 WEBSITE SUMMARIZER")
    print("=" * 40)
    print("Extract and summarize content from any website using AI")
    print()
    
    # Get target URL from user
    while True:
        url = input("Enter website URL to summarize: ").strip()
        if not url:
            print("❌ Please enter a valid URL")
            continue
        if not validate_url(url):
            print("❌ Invalid URL format. Please include http:// or https://")
            continue
        break
    
    # Choose AI provider using centralized function
    provider, selected_model = select_ai_provider()
    
    # Set summary length with better guidance
    print(f"\n📝 Summary Length Configuration")
    print("   💡 Recommended: 200 words (good balance of detail and brevity)")
    print("   📏 Range: 50-2000 words")
    print("   🎯 Quick guide:")
    print("      • 100-150 words: Brief overview")
    print("      • 200-300 words: Standard summary (recommended)")
    print("      • 400-600 words: Detailed analysis")
    print("      • 800+ words: Comprehensive breakdown")
    
    while True:
        try:
            user_input = input("\nEnter desired summary length [200]: ").strip()
            max_words = int(user_input) if user_input else 200
            if max_words < 50:
                print("❌ Minimum summary length is 50 words for meaningful content")
                continue
            elif max_words > 2000:
                print("❌ Maximum summary length is 2000 words to ensure quality")
                continue
            break
        except ValueError:
            print("❌ Please enter a valid number or press Enter for default (200)")
    
    print(f"\n🔄 PROCESSING...")
    print(f"📍 URL: {url}")
    print(f"🤖 AI Provider: {provider.upper()}")
    if selected_model:
        print(f"🧠 Model: {selected_model}")
    print(f"📝 Target Length: {max_words} words")
    print("-" * 40)
    
    # Step 1: Scrape website content
    print("1️⃣ Scraping website content...")
    scrape_result = scrape_url(url)
    
    if not scrape_result:
        print("❌ Failed to scrape website.")
        print("💡 Common issues:")
        print("   • Website blocks automated access (try a different URL)")
        print("   • Page requires JavaScript (documentation sites often do this)")
        print("   • Network connectivity issues")
        print("   • URL may be incorrect or expired")
        print("\n🔄 Try these alternatives:")
        print("   • Blog posts and news articles work best")
        print("   • Wikipedia, Medium, and most content sites work well")
        print("   • Avoid platform docs, admin panels, or auth-required pages")
        print("\n📋 Test URLs that work:")
        print("   • https://example.com")
        print("   • https://httpbin.org/html")
        print("   • Most Wikipedia articles")
        print("   • Most blog posts and news articles")
        return
    
    # Display scraping results
    print(f"✅ Content extracted successfully")
    print(f"   📊 Word count: {scrape_result['word_count']:,} words")
    print(f"   📰 Title: {scrape_result['title'][:60]}{'...' if len(scrape_result['title']) > 60 else ''}")
    if scrape_result['description']:
        print(f"   📄 Description: {scrape_result['description'][:80]}{'...' if len(scrape_result['description']) > 80 else ''}")
    
    # Step 2: Generate AI summary
    print("\n2️⃣ Generating AI summary...")
    try:
        ai = get_ai_provider(provider, selected_model)
        
        summary = ai.summarize_text(scrape_result["text"], max_words=max_words)
        
        if "error" in summary.lower() or "failed" in summary.lower():
            print(f"❌ AI summarization failed with {provider.upper()}")
            print("💡 Try a different AI provider or check your API keys")
            return
        
        # Display final results
        print("✅ Summary generated successfully")
        print("\n" + "=" * 60)
        print(f"📋 WEBSITE SUMMARY ({provider.upper()})")
        print("=" * 60)
        print(f"🌐 Source: {url}")
        print(f"📰 Title: {scrape_result['title']}")
        print(f"📊 Original: {scrape_result['word_count']:,} words → Summary: ~{len(summary.split())} words")
        print("-" * 60)
        print(summary)
        print("=" * 60)
        
        # Ask if user wants to save summary
        save_choice = input("\n💾 Save summary to file? (y/n): ").strip().lower()
        if save_choice in ['y', 'yes']:
            # Generate filename from URL and current time
            import re
            
            # Clean URL for filename
            clean_url = re.sub(r'[^\w\-_\.]', '_', url.replace('https://', '').replace('http://', ''))[:50]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"summary_{clean_url}_{timestamp}.txt"
            
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"Website Summary\n")
                    f.write(f"=" * 50 + "\n")
                    f.write(f"Source URL: {url}\n")
                    f.write(f"Title: {scrape_result['title']}\n")
                    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"AI Provider: {provider.upper()}\n")
                    f.write(f"Original Length: {scrape_result['word_count']:,} words\n")
                    f.write(f"Summary Length: ~{len(summary.split())} words\n")
                    f.write(f"\n" + "-" * 50 + "\n")
                    f.write(summary)
                
                print(f"✅ Summary saved to: {filename}")
            except Exception as e:
                print(f"❌ Failed to save file: {str(e)}")
        
    except Exception as e:
        print(f"❌ Unexpected error during AI processing: {str(e)}")
        print("💡 Check your API keys and network connection")

def test_providers():
    """Test all available AI providers"""
    print("\n⚡ TESTING AI PROVIDERS")
    print("-" * 30)
    
    # Only test providers that are actually available
    providers_to_test = ["openai"]
    
    # Check if Ollama models are available
    ollama_models = get_ollama_models()
    if ollama_models:
        providers_to_test.append("ollama")
        print(f"📋 Found Ollama models: {', '.join(ollama_models)}")
    
    for provider in providers_to_test:
        print(f"\n🔄 Testing {provider.upper()}...")
        if test_ai_provider(provider):
            print(f"✅ {provider.upper()} is working")
        else:
            print(f"❌ {provider.upper()} failed - check API keys/connection")

if __name__ == "__main__":
    try:
        if len(sys.argv) > 1 and sys.argv[1] == "--test":
            test_providers()
        else:
            main()
    except KeyboardInterrupt:
        print("\n\n👋 Summarizer interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)