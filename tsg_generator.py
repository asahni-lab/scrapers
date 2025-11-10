# TSG GENERATOR (Technical Solutions Guide)
# Purpose: Crawl domain resources and generate troubleshooting guides
# Usage: python tsg_generator.py

import sys
import re
from datetime import datetime
from urllib.parse import urljoin, urlparse
from scrapperfunction import scrape_url, validate_url
from AI import get_ai_provider, select_ai_provider



def find_related_urls(base_url: str, search_terms: list, max_pages: int = 5) -> list:
    """Find URLs related to the problem from the base domain"""
    print(f"🔍 Searching for related content on {urlparse(base_url).netloc}...")
    
    # Start with base URL
    scrape_result = scrape_url(base_url)
    if not scrape_result:
        print("❌ Could not access base URL")
        print("💡 Common issues:")
        print("   • Website blocks automated access")
        print("   • Invalid URL or site is down")
        print("   • Try a different domain or specific page URL")
        return []
    
    # Extract all links from base page
    all_links = scrape_result.get('links', [])
    base_domain = urlparse(base_url).netloc
    
    # Filter links to same domain
    domain_links = []
    for link in all_links:
        try:
            link_domain = urlparse(link).netloc
            if link_domain == base_domain or link_domain == '':
                domain_links.append(link)
        except:
            continue
    
    # Score links based on search terms
    relevant_links = []
    search_terms_lower = [term.lower() for term in search_terms]
    
    for link in domain_links[:20]:  # Limit to prevent too many requests
        link_score = 0
        link_lower = link.lower()
        
        # Score based on URL content
        for term in search_terms_lower:
            if term in link_lower:
                link_score += 2
        
        # Add some randomization to get variety
        if link_score > 0 or len(relevant_links) < 3:
            relevant_links.append((link, link_score))
    
    # Sort by score and return top results
    relevant_links.sort(key=lambda x: x[1], reverse=True)
    return [link[0] for link in relevant_links[:max_pages]]

def extract_technical_content(urls: list, problem_description: str) -> str:
    """Extract and combine technical content from multiple URLs"""
    combined_content = []
    successful_scrapes = 0
    
    for i, url in enumerate(urls, 1):
        print(f"📄 Processing page {i}/{len(urls)}: {url[:60]}{'...' if len(url) > 60 else ''}")
        
        scrape_result = scrape_url(url)
        if scrape_result and scrape_result['word_count'] > 100:
            # Add source and content
            combined_content.append(f"--- SOURCE: {url} ---")
            combined_content.append(f"TITLE: {scrape_result['title']}")
            if scrape_result['headings']:
                combined_content.append("HEADINGS:")
                combined_content.extend(scrape_result['headings'][:5])  # Top 5 headings
            combined_content.append("CONTENT:")
            combined_content.append(scrape_result['text'][:2000])  # First 2000 chars
            combined_content.append("--- END SOURCE ---\n")
            successful_scrapes += 1
            print(f"✅ Extracted {scrape_result['word_count']} words")
        else:
            print(f"❌ Skipped - blocked or insufficient content")
        
        if successful_scrapes >= 3:  # Limit content to prevent token overflow
            break
    
    if not combined_content:
        print("❌ No content extracted from any source")
        print("💡 Troubleshooting tips:")
        print("   • Check if the domain allows automated access")
        print("   • Try specific article/documentation URLs instead of home pages")
        print("   • Some knowledge bases (Stack Overflow, GitHub) work better")
        return ""
    
    return "\n".join(combined_content)

def generate_tsg(problem_description: str, technical_content: str, provider: str, selected_model: str = None) -> str:
    """Generate Technical Solutions Guide using AI"""
    print(f"🤖 Generating TSG with {provider.upper()}...")
    
    tsg_prompt = f"""Create a comprehensive Technical Solutions Guide (TSG) for the following problem:

PROBLEM: {problem_description}

AVAILABLE TECHNICAL RESOURCES:
{technical_content[:8000]}

Create a professional TSG with this structure:
1. PROBLEM DESCRIPTION (2-3 sentences)
2. SYMPTOMS (bullet points of what users might see)
3. ROOT CAUSES (possible technical reasons)
4. SOLUTION STEPS (numbered, actionable steps)
5. VERIFICATION (how to confirm fix worked)
6. ADDITIONAL RESOURCES (references to source materials)

Format as clear, technical documentation suitable for IT professionals.
Focus on actionable steps and practical solutions."""

    try:
        ai = get_ai_provider(provider, selected_model)
        
        response = ai.client.chat.completions.create(
            model=ai.model,
            messages=[
                {"role": "system", "content": "You are a technical documentation specialist creating troubleshooting guides."},
                {"role": "user", "content": tsg_prompt}
            ],
            max_tokens=800,
            temperature=0.5
        )
        
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating TSG: {str(e)}"

def main():
    """TSG Generator - Create technical troubleshooting guides"""
    print("🔧 TSG GENERATOR")
    print("=" * 40)
    print("Generate Technical Solutions Guides from domain resources")
    print()
    
    # Get problem description
    print("1️⃣ PROBLEM DESCRIPTION")
    problem = input("Describe the technical problem/issue: ").strip()
    if not problem:
        print("❌ Problem description required")
        return
    
    # Get base domain/URL for research
    print("\n2️⃣ RESOURCE DOMAIN")
    base_url = input("Enter base URL/domain to search for solutions: ").strip()
    if not validate_url(base_url):
        print("❌ Invalid URL format")
        return
    
    # Extract search terms from problem description
    print("\n3️⃣ SEARCH TERMS")
    print(f"Auto-detected terms from description: {problem[:100]}...")
    additional_terms = input("Add specific search terms (comma-separated) [optional]: ").strip()
    
    # Combine problem words with additional terms
    search_terms = problem.split()
    if additional_terms:
        search_terms.extend([term.strip() for term in additional_terms.split(',')])
    
    # Remove common words and keep relevant technical terms
    technical_terms = [term for term in search_terms 
                      if len(term) > 3 and term.lower() not in 
                      ['the', 'and', 'for', 'with', 'this', 'that', 'have', 'from', 'they', 'been', 'were']][:5]
    
    print(f"🔍 Using search terms: {', '.join(technical_terms)}")
    
    # Choose AI provider using centralized function
    print("\n4️⃣ AI PROVIDER")
    provider, selected_model = select_ai_provider()
    
    print(f"\n🔄 PROCESSING TSG GENERATION...")
    print(f"🎯 Problem: {problem[:80]}{'...' if len(problem) > 80 else ''}")
    print(f"🌐 Domain: {urlparse(base_url).netloc}")
    print(f"🤖 AI: {provider.upper()}")
    if selected_model:
        print(f"🧠 Model: {selected_model}")
    print("-" * 40)
    
    # Step 1: Find related URLs
    related_urls = find_related_urls(base_url, technical_terms)
    
    if not related_urls:
        print("❌ No relevant content found on the domain")
        print("💡 Try a different domain or check if the site is accessible")
        return
    
    print(f"✅ Found {len(related_urls)} relevant pages")
    
    # Step 2: Extract technical content
    print("\n📚 Extracting technical content...")
    technical_content = extract_technical_content(related_urls, problem)
    
    if not technical_content:
        print("❌ No technical content could be extracted")
        return
    
    print(f"✅ Extracted content from multiple sources")
    
    # Step 3: Generate TSG
    tsg_content = generate_tsg(problem, technical_content, provider, selected_model)
    
    if "error" in tsg_content.lower():
        print(f"❌ TSG generation failed: {tsg_content}")
        return
    
    # Display results
    print("\n" + "=" * 80)
    print("📋 TECHNICAL SOLUTIONS GUIDE")
    print("=" * 80)
    print(f"Problem: {problem}")
    print(f"Generated: {provider.upper()} AI")
    print(f"Sources: {len(related_urls)} domain pages")
    print("-" * 80)
    print(tsg_content)
    print("=" * 80)
    
    # Save TSG to file
    save_choice = input("\n💾 Save TSG to file? (y/n): ").strip().lower()
    if save_choice in ['y', 'yes']:        
        # Generate filename
        clean_problem = re.sub(r'[^\w\-_\.]', '_', problem)[:50]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"TSG_{clean_problem}_{timestamp}.md"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"# Technical Solutions Guide\n\n")
                f.write(f"**Problem:** {problem}\n\n")
                f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(f"**AI Provider:** {provider.upper()}\n\n")
                f.write(f"**Source Domain:** {urlparse(base_url).netloc}\n\n")
                f.write(f"**Research Pages:** {len(related_urls)}\n\n")
                f.write("---\n\n")
                f.write(tsg_content)
                f.write("\n\n---\n\n")
                f.write("## Source URLs\n\n")
                for i, url in enumerate(related_urls, 1):
                    f.write(f"{i}. {url}\n")
            
            print(f"✅ TSG saved to: {filename}")
        except Exception as e:
            print(f"❌ Failed to save file: {str(e)}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 TSG Generator interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)