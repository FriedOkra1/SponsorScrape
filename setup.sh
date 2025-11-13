# shell script to set up environment for the scraper 

echo "Setting up Ann Arbor Restaurant Scraper..."

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
else
    echo "Virtual environment already exists."
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Installing Playwright browsers..."
playwright install chromium

if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env and add your AgentQL API key if you want to use AgentQL scraper."
else
    echo ".env file already exists."
fi

echo ""
echo "Setup complete!"
