# Ann Arbor Restaurant Scraper

Comprehensive web scraping solution to extract restaurant information from the Ann Arbor food and drink website, including restaurant names, email addresses, phone numbers, addresses, and websites.

## Features

- Dual scraping methods: AgentQL (AI-powered) and Playwright (traditional browser automation)
- Automatic pagination handling
- Quick View modal interaction for detailed information
- Data validation and deduplication
- Email extraction and validation
- Phone number normalization
- Comprehensive CSV export with metadata
- Detailed scraping reports

## Prerequisites

- Python 3.9 or higher
- pip package manager

## Installation

### 1. Clone or Download the Repository

```bash
cd /path/to/Scrape_for_Sponsor
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
```

### 3. Activate Virtual Environment

On macOS/Linux:
```bash
source venv/bin/activate
```

On Windows:
```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Install Playwright Browsers

```bash
playwright install chromium
```

### 6. Configure AgentQL (Optional)

If you want to use the AgentQL scraper:

1. Get your API key from the AgentQL Developer Portal: https://docs.agentql.com/quick-start
2. Create a `.env` file in the project root:

```bash
cp .env.example .env
```

3. Edit `.env` and add your API key:

```
AGENTQL_API_KEY=your_api_key_here
```

## Usage

### Basic Usage (Playwright Scraper)

```bash
python main.py
```

This will scrape all restaurants using the Playwright scraper and save results to `restaurants_TIMESTAMP.csv` in the current directory.

### Use AgentQL Scraper

```bash
python main.py --scraper agentql
```

### Use Both Scrapers

```bash
python main.py --scraper both
```

### Specify Output Directory

```bash
python main.py --output ./output
```

### Custom Filename

```bash
python main.py --filename my_restaurants.csv
```

### Complete Example

```bash
python main.py --scraper playwright --output ./data --filename annarbor_restaurants.csv
```

## Command Line Arguments

- `--scraper` : Choose scraper type (`agentql`, `playwright`, or `both`). Default: `playwright`
- `--output` : Output directory for CSV file. Default: current directory
- `--filename` : Custom filename for output CSV. Default: `restaurants_TIMESTAMP.csv`

## Output Format

The CSV file contains the following columns:

| Column | Description |
|--------|-------------|
| name | Restaurant name |
| email | Email address (empty if not available) |
| phone | Phone number (formatted) |
| address | Full street address |
| city_state_zip | City, State, and ZIP code |
| website | Restaurant website URL |
| category | Category (e.g., Bars & Breweries, Fine Dining) |
| description | Brief description |
| has_contact_form | Whether restaurant likely has contact form |
| data_completeness_score | Percentage of fields filled (0-100) |
| scraped_timestamp | When the data was scraped |

## Exploration Script

To explore the website structure before scraping:

```bash
python explore_site.py
```

This opens a browser window and helps identify page elements and structure.

## How It Works

### Playwright Scraper

1. Navigates to the Ann Arbor food and drink main page
2. Identifies all category pages (Bars & Breweries, Fine Dining, etc.)
3. For each category:
   - Finds all restaurant listings
   - Clicks "Quick View" button for each restaurant
   - Extracts detailed information from the modal
   - Handles pagination automatically
4. Processes and cleans all data
5. Removes duplicates
6. Exports to CSV

### AgentQL Scraper

1. Uses AI-powered query language to identify elements
2. Automatically adapts to page structure changes
3. More resilient to website updates
4. Similar workflow to Playwright but with semantic selectors

## Data Processing

The scraper includes comprehensive data processing:

- Email validation using regex patterns
- Phone number formatting to standard format
- Address parsing and normalization
- Duplicate detection and removal
- Data completeness scoring
- Category extraction from source URLs

## Troubleshooting

### AgentQL API Key Error

Make sure you have created a `.env` file with your AgentQL API key. If you don't have an API key, use the Playwright scraper instead.

### Browser Not Found Error

Run `playwright install chromium` to install the required browser.

### No Restaurants Found

The website structure may have changed. Try running `explore_site.py` to inspect the current structure, or open an issue on GitHub.

### Import Errors

Make sure you're in the virtual environment:
```bash
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate      # Windows
```

And all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Ethical Considerations

This scraper is designed for educational and research purposes. Please ensure you:

- Respect the website's `robots.txt` file
- Use reasonable rate limiting (built into the scraper)
- Do not overwhelm the server with requests
- Use the scraped data responsibly
- Comply with the website's terms of service
- Respect privacy and data protection laws

The scraper includes 1-2 second delays between requests to be respectful of the server.

## Project Structure

```
Scrape_for_Sponsor/
├── main.py                    # Main entry point
├── explore_site.py            # Website exploration tool
├── requirements.txt           # Python dependencies
├── .env.example              # Example environment file
├── .gitignore                # Git ignore rules
├── README.md                 # This file
├── scrapers/
│   ├── __init__.py
│   ├── agentql_scraper.py    # AgentQL-based scraper
│   └── playwright_scraper.py # Playwright-based scraper
└── utils/
    ├── __init__.py
    ├── data_processor.py     # Data cleaning and validation
    └── csv_exporter.py       # CSV export functionality
```

## Dependencies

- agentql: AI-powered web scraping query language
- playwright: Browser automation framework
- pandas: Data manipulation and CSV export
- python-dotenv: Environment variable management

## License

This project is provided as-is for educational purposes.

## Contributing

Contributions are welcome. Please ensure all code follows the project style guidelines:
- Clean, self-documenting code
- Descriptive variable and function names
- No emojis in code or output

## Support

For issues, questions, or contributions, please open an issue on the project repository.

