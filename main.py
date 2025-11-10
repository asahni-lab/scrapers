"""
main.py - AI Scrapers Launcher
==============================

PURPOSE: Interactive menu to launch AI-powered scraping tools

FEATURES:
- Menu-driven interface for all scraper programs
- Individual program launching via subprocess
- AI provider testing capability
- Clean error handling and user feedback

PROGRAMS:
1. Website Summarizer - Extract and summarize web content
2. TSG Generator - Create technical solutions guides
3. Crypto Tracker - Analyze crypto news for trading insights
4. Test AI Providers - Validate OpenAI/Ollama connectivity

FUNCTIONS:
- launch_program(script_name): Launch specific Python script
- show_menu(): Display interactive program menu
- test_ai_providers(): Test AI provider connectivity
- main(): Main program loop with menu handling

USAGE:
    python main.py
    uv run python main.py
"""

import sys
import subprocess

def launch_program(script_name: str):
    """
    Launch a Python script in subprocess.
    
    Args:
        script_name: Name of Python file to execute
        
    Returns:
        bool: True if program completed successfully
    """
    try:
        result = subprocess.run([sys.executable, script_name], 
                              cwd=".", 
                              check=False)
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Failed to launch {script_name}: {e}")
        return False

def show_menu():
    """Display interactive menu with all available scraper programs."""
    print("\n🚀 AI SCRAPERS LAUNCHER")
    print("=" * 40)
    print("Choose your AI-powered scraping tool:")
    print()
    print("1. 🌐 Website Summarizer")
    print("   └─ Extract and summarize any website")
    print()
    print("2. 🔧 TSG Generator") 
    print("   └─ Create technical troubleshooting guides")
    print()
    print("3. 💰 Crypto Tracker")
    print("   └─ Analyze crypto news for trading insights")
    print()
    print("4. ⚡ Test AI Providers")
    print("   └─ Check AI connectivity")
    print()
    print("5. 📋 Exit")
    print("=" * 40)

def test_ai_providers():
    """
    Test AI provider connectivity by launching website_summarizer in test mode.
    
    Returns:
        bool: True if test completed successfully
    """
    print("\n⚡ TESTING AI PROVIDERS")
    print("-" * 30)
    print("Launching Website Summarizer test mode...")
    
    # Pass arguments separately for subprocess
    try:
        result = subprocess.run([sys.executable, "website_summarizer.py", "--test"], 
                              cwd=".", 
                              check=False)
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Failed to launch test: {e}")
        return False

def main():
    """
    Main launcher with interactive menu loop.
    
    Displays menu, handles user selection, and launches chosen programs.
    Continues until user selects exit option.
    """
    print("🚀 AI SCRAPERS - Choose Your Tool")
    
    while True:
        show_menu()
        choice = input("\nSelect option (1-5): ").strip()
        
        if choice == "1":
            print("\n🌐 Launching Website Summarizer...")
            launch_program("website_summarizer.py")
            
        elif choice == "2":
            print("\n🔧 Launching TSG Generator...")
            launch_program("tsg_generator.py")
            
        elif choice == "3":
            print("\n💰 Launching Crypto Tracker...")
            launch_program("crypto_tracker.py")
            
        elif choice == "4":
            test_ai_providers()
            
        elif choice == "5":
            print("\n👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice. Please select 1-5.")
        
        input("\nPress Enter to return to menu...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Launcher interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
