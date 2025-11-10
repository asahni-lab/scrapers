"""
AI.py - AI Provider Management
==============================

PURPOSE: Unified interface for multiple AI providers (OpenAI, Ollama)

FEATURES:
- Auto-detect available Ollama models
- Interactive provider selection
- Text summarization with configurable length
- Provider testing and validation

VARIABLES:
- OPENAI_BASE_URL: OpenAI API endpoint
- OLLAMA_BASE_URL: Local Ollama server endpoint
- DEEPSEEK_BASE_URL: DeepSeek API endpoint
- GEMINI_BASE_URL: Google Gemini endpoint

FUNCTIONS:
- get_ollama_models() -> List[str]: Find installed Ollama models
- select_ai_provider() -> Tuple[str, str]: Interactive provider selection
- get_ai_provider(provider, model) -> AIProvider: Create AI instance
- test_ai_provider(provider) -> bool: Test provider connectivity

CLASS:
- AIProvider: Handles all AI operations with unified interface

USAGE:
    provider, model = select_ai_provider()
    ai = get_ai_provider(provider, model)
    summary = ai.summarize_text(text, max_words=200)
"""

import os
import subprocess
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables for API keys
load_dotenv()

# OLLAMA MODEL DETECTION
def get_ollama_models():
    """
    Find all installed Ollama models on the system.
    
    Returns:
        List[str]: Model names like ['llama3.2:latest', 'mistral:7b']
    """
    # Common Ollama installation paths
    ollama_paths = [
        'ollama',  # If in PATH
        os.path.expanduser('~\\AppData\\Local\\Programs\\Ollama\\ollama.exe'),  # User install
        'C:\\Program Files\\Ollama\\ollama.exe',  # System install
    ]
    
    for ollama_path in ollama_paths:
        try:
            result = subprocess.run([ollama_path, 'list'], 
                                  capture_output=True, 
                                  text=True, 
                                  timeout=10)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')[1:]  # Skip header
                models = []
                for line in lines:
                    if line.strip():
                        # Extract model name (first column)
                        model_name = line.split()[0]
                        if ':' in model_name:
                            models.append(model_name)
                        else:
                            models.append(f"{model_name}:latest")
                return models
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError, FileNotFoundError):
            continue
    
    return []

# AI PROVIDER SELECTION
def select_ai_provider():
    """
    Let user choose AI provider and model interactively.
    
    Returns:
        Tuple[str, str]: (provider_name, model_name)
    Example:
        ('openai', 'gpt-3.5-turbo') or ('ollama', 'llama3.2:latest')
    """
    print("Available AI Providers:")
    print("- openai (GPT-3.5-turbo)")
    
    # Check Ollama models
    ollama_models = get_ollama_models()
    if ollama_models:
        print("- ollama (local models):")
        for i, model in enumerate(ollama_models, 1):
            print(f"  {i}. {model}")
    else:
        print("- ollama (not available - install Ollama and run 'ollama pull <model>')")
    
    provider = input("\nSelect AI provider (openai/ollama) [openai]: ").strip().lower()
    if not provider:
        provider = "openai"
    
    # If user chose ollama and multiple models available, let them select
    selected_model = None
    if provider == "ollama" and len(ollama_models) > 1:
        print(f"\nAvailable Ollama models:")
        for i, model in enumerate(ollama_models, 1):
            print(f"{i}. {model}")
        
        while True:
            try:
                choice = input(f"Select model (1-{len(ollama_models)}) [1]: ").strip()
                if not choice:
                    choice = "1"
                model_index = int(choice) - 1
                if 0 <= model_index < len(ollama_models):
                    selected_model = ollama_models[model_index]
                    break
                else:
                    print(f"❌ Please enter a number between 1 and {len(ollama_models)}")
            except ValueError:
                print("❌ Please enter a valid number")
    elif provider == "ollama" and len(ollama_models) == 1:
        selected_model = ollama_models[0]
    
    return provider, selected_model

# PROVIDER ENDPOINTS
# Purpose: Define API endpoints for different LLM providers
OPENAI_BASE_URL = "https://api.openai.com/v1"          # Standard OpenAI
OLLAMA_BASE_URL = "http://localhost:11434/v1"          # Local Ollama server
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"      # DeepSeek API
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"  # Google Gemini

# AI PROVIDER CLASS
class AIProvider:
    """
    Unified interface for all AI providers (OpenAI, Ollama, etc.).
    
    Args:
        provider_name: 'openai', 'ollama', 'deepseek', or 'gemini'
        selected_model: Specific model name (optional)
    """
    
    def __init__(self, provider_name: str = "openai", selected_model: str = None):
        """Initialize AI provider with specified service and model."""
        self.provider_name = provider_name.lower()  # Normalize provider name
        self.client = None                          # OpenAI client instance
        self.model = ""                             # Model name for requests
        self.selected_model = selected_model        # User-selected model override
        self.setup_provider()                       # Configure provider settings
    
    def setup_provider(self):
        """Configure API client and model for the chosen provider."""
        
        if self.provider_name == "openai":
            api_key = os.getenv('OPENAI_API_KEY')           # Get OpenAI key
            self.client = OpenAI(api_key=api_key)           # Standard OpenAI client
            self.model = "gpt-3.5-turbo"                    # Default GPT model
            
        elif self.provider_name == "ollama":
            self.client = OpenAI(                           # Ollama via OpenAI client
                base_url=OLLAMA_BASE_URL,                   # Point to local Ollama
                api_key="dummy"                             # Ollama doesn't need real key
            )
            # Use selected model or default to first available
            if self.selected_model:
                self.model = self.selected_model
            else:
                available_models = get_ollama_models()
                self.model = available_models[0] if available_models else "llama3.2"
            
        elif self.provider_name == "deepseek":
            api_key = os.getenv('DEEPSEEK_API_KEY')         # Get DeepSeek key
            self.client = OpenAI(                           # DeepSeek via OpenAI client
                base_url=DEEPSEEK_BASE_URL,                 # Point to DeepSeek
                api_key=api_key
            )
            self.model = "deepseek-chat"                    # DeepSeek model
            
        elif self.provider_name == "gemini":
            api_key = os.getenv('GOOGLE_API_KEY')           # Get Google key
            self.client = OpenAI(                           # Gemini via OpenAI client
                base_url=GEMINI_BASE_URL,                   # Point to Gemini
                api_key=api_key
            )
            self.model = "gemini-1.5-flash"                 # Gemini model
    
    def summarize_text(self, text: str, max_words: int = 200) -> str:
        """
        Generate AI summary of input text.
        
        Args:
            text: Text to summarize (min 50 chars)
            max_words: Target summary length (default: 200)
            
        Returns:
            str: AI-generated summary or error message
        """
        
        if not self.client:                                 # Check if provider setup
            return "Error: AI provider not configured"
        
        if len(text) < 50:                                  # Skip very short text
            return "Text too short to summarize"
            
        if len(text) > 10000:                               # Truncate very long text
            text = text[:10000] + "..."
        
        try:
            # Create summarization prompt
            userprompt = f"Summarize this content in {max_words} words or less:\n\n{text}"
            systemprompt = "You are a professional summarizer."
            
            # Make API request using OpenAI client syntax
            response = self.client.chat.completions.create(
                model=self.model,                           # Use configured model
                messages=[
                    {"role": "system", "content": systemprompt },
                    {"role": "user", "content": userprompt}
                ],
                max_tokens=min(max_words * 2, 4000),       # Smart token limit (cap at 4000)
                temperature=0.7                             # Balanced creativity
            )
            
            # Extract and return summary
            summary = response.choices[0].message.content   # Get AI response
            return summary.strip()                          # Clean whitespace
            
        except Exception as e:
            return f"AI Error: Could not generate summary"  # Safe error message

    # URL FILTERING FUNCTION
    # Purpose: Use AI to filter relevant URLs from a list
    def filter_relevant_urls(self, urls: list, topic: str) -> list:
        """Filter URLs for relevance using AI"""
        
        if not self.client or not urls:                     # Validate inputs
            return []
        
        # Limit URLs to process (prevent token overflow)
        urls_to_check = urls[:10]                           # Max 10 URLs at once
        url_list = "\n".join([f"{i+1}. {url}" for i, url in enumerate(urls_to_check)])
        
        try:
            # Create filtering prompt
            prompt = f"""Topic: {topic}

URLs to evaluate:
{url_list}

Return only the numbers (1, 2, 3, etc.) of URLs relevant to the topic "{topic}".
Ignore navigation, social media, login, and unrelated links.
Answer with just numbers separated by commas."""

            # Make API request
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,                             # Short response needed
                temperature=0.3                             # More focused
            )
            
            # Parse response to get URL indices
            result = response.choices[0].message.content    # Get AI response
            relevant_indices = []                           # Store selected indices
            
            for part in result.split(','):                  # Parse comma-separated numbers
                try:
                    index = int(part.strip()) - 1           # Convert to 0-based index
                    if 0 <= index < len(urls_to_check):     # Validate index range
                        relevant_indices.append(index)
                except:
                    continue                                # Skip invalid numbers
            
            # Return filtered URLs
            return [urls_to_check[i] for i in relevant_indices]
            
        except Exception as e:
            return urls_to_check[:3]                        # Fallback: return first 3

    # CRYPTO SENTIMENT ANALYSIS FUNCTION
    # Purpose: Analyze cryptocurrency news for trading insights
    def analyze_crypto_sentiment(self, news_text: str, crypto_name: str) -> dict:
        """Analyze crypto news sentiment and provide trading recommendation"""
        
        if not self.client:                                 # Check provider setup
            return {"error": "AI provider not configured"}
        
        try:
            # Create analysis prompt
            prompt = f"""Analyze this {crypto_name} news for trading sentiment:

{news_text[:3000]}

Provide analysis in this format:
Sentiment: [Positive/Negative/Neutral]
Confidence: [1-10]
Recommendation: [BUY/SELL/HOLD]
Key Points: [3 bullet points]
Risk Level: [Low/Medium/High]"""

            # Make API request
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": f"You are a crypto analyst specializing in {crypto_name}."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,                             # Detailed response
                temperature=0.5                             # Balanced analysis
            )
            
            # Return analysis
            analysis = response.choices[0].message.content  # Get AI analysis
            return {"analysis": analysis.strip(), "crypto": crypto_name}
            
        except Exception as e:
            return {"error": "Analysis failed", "crypto": crypto_name}

def test_ai_provider(provider_name: str = "openai") -> bool:
    """
    Test if AI provider is working by attempting summarization.
    
    Args:
        provider_name: 'openai' or 'ollama' 
        
    Returns:
        bool: True if provider works, False if failed
    """
    try:
        ai = AIProvider(provider_name)                      # Initialize provider
        
        # Use longer test text to actually test AI summarization
        test_text = """
        Artificial Intelligence (AI) is a rapidly evolving field of computer science that focuses on creating 
        intelligent machines capable of performing tasks that typically require human intelligence. These tasks 
        include learning, reasoning, problem-solving, perception, and language understanding. AI systems can be 
        categorized into narrow AI, which is designed for specific tasks, and general AI, which would have 
        human-like cognitive abilities across various domains. Machine learning, a subset of AI, enables 
        computers to learn and improve from data without being explicitly programmed for every scenario.
        """
        
        test_summary = ai.summarize_text(test_text.strip(), max_words=30)
        
        if test_summary and "error" not in test_summary.lower() and "too short" not in test_summary.lower():
            print(f"✅ {provider_name.upper()} working: {test_summary[:50]}...")
            return True
        elif "too short" in test_summary.lower():
            print(f"✅ {provider_name.upper()} connected (text length check working)")
            return True
        else:
            print(f"❌ {provider_name.upper()} failed")
            return False
            
    except Exception as e:
        print(f"❌ {provider_name.upper()} error: Connection failed")
        return False

def get_ai_provider(provider: str = "openai", selected_model: str = None) -> AIProvider:
    """
    Create configured AI provider instance.
    
    Args:
        provider: 'openai', 'ollama', 'deepseek', or 'gemini'
        selected_model: Specific model name (optional)
        
    Returns:
        AIProvider: Ready-to-use AI instance
    """
    return AIProvider(provider, selected_model)            # Return ready-to-use provider