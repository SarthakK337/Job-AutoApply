import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("Installing core requirements...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def install_playwright_browsers():
    """Install Playwright browsers"""
    print("Installing Playwright browsers...")
    subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium", "--with-deps"])

def create_env_file():
    """Create .env file if it doesn't exist"""
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write("""# Gemini API Configuration
GEMINI_API_KEY=AIzaSyAf9409HgxovmioSdvchRU7WD5tenNYYW0

# Optional: Browser Configuration  
BROWSER_PATH=""
BROWSER_USER_DATA=""

# Optional: Default User Data
DEFAULT_FIRST_NAME=""
DEFAULT_LAST_NAME=""
DEFAULT_EMAIL=""
DEFAULT_PHONE=""
DEFAULT_COMPANY=""
""")
        print("✅ Created .env file. Please add your Gemini API key.")

def main():
    print("🚀 Setting up Auto Form Filler with Resume AI...")
    
    print("\n1️⃣ Installing Python requirements...")
    # install_requirements()
    
    print("\n2️⃣ Installing Playwright browsers...")
    # install_playwright_browsers()
    
    print("\n3️⃣ Creating environment file...")
    create_env_file()
    
    print("\n✅ Setup complete!")
    print("\n📋 Next steps:")
    print("1. Edit .env file and add your Gemini API key")
    print("2. Run: python autoform_filler.py")
    print("3. Open http://127.0.0.1:7788 in your browser")
    print("4. Upload your resume and start filling forms!")

if __name__ == "__main__":
    main()
