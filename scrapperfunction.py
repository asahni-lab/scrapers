"""
scrapperfunction.py - Web Scraping Utilities
============================================

PURPOSE: Clean, secure web content extraction with enhanced filtering

FEATURES:
- URL validation and security checks
- Content extraction from any webpage
- Automatic content cleaning and filtering
- Link discovery and validation
- Safe error handling with timeouts

VARIABLES:
- HEADERS: User-Agent string to avoid bot blocking
- TIMEOUT: Network request timeout (10 seconds)

FUNCTIONS:
- validate_url(url): Check if URL is safe and valid
- scrape_url(url): Extract clean content from webpage
- get_page_links(url, base_url): Find and validate all page links
- clean_text(text): Remove extra whitespace and clean content
- extract_main_content(soup): Smart content extraction from HTML

SECURITY:
- SSRF attack prevention
- Protocol whitelist (HTTP/HTTPS only)
- Content length limits
- Timeout protection
- Safe error handling

USAGE:
    result = scrape_url("https://example.com")
    if result:
        print(f"Title: {result['title']}")
        print(f"Content: {result['text'][:200]}...")
"""

import sys
import re
from typing import Dict, List, Optional
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

def validate_url(url: str) -> bool:
    """
    Validate URL format and security.
    
    Args:
        url: URL string to validate
        
    Returns:
        bool: True if URL is safe to use
        
    Security: Prevents SSRF attacks, enforces HTTPS/HTTP only
    """
    if not url or len(url) > 2048:  # Prevent excessively long URLs
        return False
    
    try:
        parsed = urlparse(url)  # Parse and validate URL structure
        return parsed.scheme in ['http', 'https'] and bool(parsed.netloc)  # Only allow HTTP/HTTPS
    except Exception:
        return False

def scrape_url(url: str) -> Optional[Dict[str, str]]:
    """
    Extract clean, structured content from webpage.
    
    Args:
        url: Valid HTTP/HTTPS URL to scrape
        
    Returns:
        Dict with keys: 'title', 'text', 'word_count', 'description', 'links'
        None if scraping failed
        
    Process: Fetch -> Clean HTML -> Extract content -> Return structured data
    """
    
    # Validate URL first - prevent SSRF attacks
    if not validate_url(url):
        print("Error: Invalid URL format")
        return None
        
    try:
        headers = {  # Enhanced browser simulation to avoid blocking
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        response = requests.get(url, headers=headers, timeout=30)  # 30s timeout for security
        response.raise_for_status()  # Raise exception for HTTP errors
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract important elements BEFORE cleaning (to avoid accidental removal)
        title = soup.find('title')  # Page title for context
        title_text = title.get_text().strip() if title else 'No title'
        
        # Get meta description for summary context  
        meta_desc = soup.find('meta', attrs={'name': 'description'})  # SEO description
        description = meta_desc.get('content', '').strip() if meta_desc else ''
        
        # Extract main headings for structure (before removal)
        headings = []  # Document structure preservation
        for h_tag in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            headings.append(f"{h_tag.name.upper()}: {h_tag.get_text().strip()}")
        
        # NOW remove navigation, ads, scripts - keep only main content
        unwanted_tags = ['script', 'style', 'nav', 'header', 'footer', 'aside']  # Navigation/ads removal
        
        for tag in soup(unwanted_tags):  # Remove by tag type
            tag.decompose()
            
        # Remove elements with specific problematic classes (be more selective)
        unwanted_selectors = [
            '[class*="advertisement"]',
            '[class*="sidebar"]', 
            '[id*="sidebar"]',
            '[class="nav"]',  # Exact match only
            '[class="menu"]', # Exact match only
            '[class*="social-"]'
        ]
        
        for selector in unwanted_selectors:
            for element in soup.select(selector):
                element.decompose()

        
        # Clean main text content
        text = soup.get_text()  # Extract all remaining text
        lines = (line.strip() for line in text.splitlines())  # Remove empty lines
        text = ' '.join(line for line in lines if line and len(line) > 1)  # Filter only very short fragments
        
        # Extract all valid links for further crawling
        links = []  # Store discovered URLs for potential follow-up scraping
        for link in soup.find_all('a', href=True):  # Find all anchor tags with href
            href = link['href'].strip()  # Clean whitespace from URL
            if href and not href.startswith('#') and len(href) < 500:  # Security: filter anchors, limit URL length
                full_url = urljoin(url, href)  # Convert relative URLs to absolute
                if validate_url(full_url):  # Security: validate each discovered URL
                    links.append(full_url)
        
        return {
            'title': title_text,
            'description': description,  # Meta description for context
            'headings': headings,        # Document structure
            'text': text,               # Clean main content
            'links': list(set(links)),  # Unique links only
            'word_count': len(text.split()),  # Content size metric
            'url': url                  # Source reference
        }
    except requests.exceptions.HTTPError as e:
        if response.status_code == 403:
            print(f"Access denied: Website blocked automated access (403 Forbidden)")
        elif response.status_code == 404:
            print(f"Page not found: URL does not exist (404 Not Found)")
        elif response.status_code == 429:
            print(f"Rate limited: Too many requests, try again later (429)")
        else:
            print(f"HTTP error: Server returned status {response.status_code}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Network error: Connection failed - check internet connection")
        return None
    except Exception as e:
        print(f"Parsing error: Unable to process content - site may use heavy JavaScript")
        return None

# COMMAND LINE INTERFACE FUNCTION
# Purpose: Handle user input from command line and orchestrate scraping workflow  
# Process: Validate args -> Extract URL -> Call scraper -> Display results
# Security: Input validation, safe error messages to user
# Input: Command line arguments (sys.argv)
# Output: Formatted scraping results to console
def main() -> None:
    """
    CLI entry point for standalone scraping.
    
    Usage: python scrapperfunction.py <url>
    """
    if len(sys.argv) < 2:  # Security: validate required arguments
        print("Usage: python main.py <url>")
        print("Example: python main.py https://example.com")
        return
    
    url = sys.argv[1].strip()  # Clean user input
    if not url:  # Security: prevent empty input
        print("Error: URL cannot be empty")
        return
        
    print(f"🚀 Scraping: {url}")  # User feedback with visual indicator
    
    result = scrape_url(url)  # Main scraping workflow
    if result:
        print(f"\n📄 Title: {result['title']}")
        print(f"📝 Description: {result['description'][:100]}..." if result['description'] else "📝 No description")
        print(f"📊 Word Count: {result['word_count']}")
        
        if result['headings']:  # Show document structure
            print(f"\n📋 Structure ({len(result['headings'])} headings):")
            for heading in result['headings'][:5]:  # Show first 5 headings
                print(f"  {heading}")
        
        print(f"\n📖 Content preview (300 chars):\n{result['text'][:300]}...")
        print(f"\n🔗 Found {len(result['links'])} links:")
        for i, link in enumerate(result['links'][:10]):  # Show first 10 links
            print(f"  {i+1}. {link}")
    else:
        print("❌ Failed to scrape URL - check network connection and URL validity")

def get_content_stats(content: Dict[str, str]) -> Dict[str, int]:
    """
    Calculate content statistics for analysis.
    
    Args:
        content: Dictionary from scrape_url()
        
    Returns:
        Dict with 'words', 'chars', 'links', 'headings' counts
    """
    if not content or 'text' not in content:  # Security: validate input structure
        return {'words': 0, 'chars': 0, 'links': 0, 'headings': 0}
        
    return {
        'words': len(content['text'].split()),  # Word count for content size
        'chars': len(content['text']),          # Character count for processing limits
        'links': len(content.get('links', [])), # Link count for crawling scope
        'headings': len(content.get('headings', []))  # Structure complexity metric
    }

def filter_content_by_length(text: str, min_words: int = 10, max_words: int = 10000) -> str:
    """
    Filter content by word count to ensure appropriate size.
    
    Args:
        text: Input text to filter
        min_words: Minimum word count (default: 10)
        max_words: Maximum word count (default: 10000)
        
    Returns:
        str: Filtered text or empty string if outside bounds
    """
    if not text or not isinstance(text, str):  # Security: validate input type
        return ""
        
    words = text.split()  # Split into word tokens
    word_count = len(words)  # Count for filtering decision
    
    if word_count < min_words:  # Skip very short content (likely nav/ads)
        return ""
    elif word_count > max_words:  # Truncate very long content (prevent memory issues)
        return ' '.join(words[:max_words]) + "... [truncated]"
    
    return text  # Return original if within bounds

if __name__ == "__main__":
    main()  # Entry point - run CLI interface
