import argparse
import sys
import os
from typing import List, Dict 

from scrapers.agentql_scraper import scrape_with_agentql
from scrapers.playwright_scraper import scrape_with_playwright
from utils.data_processor import process_restaurant_data
from utils.csv_exporter import export_restaurants_to_csv

def main():
    parser = argparse.ArgumentParser(
        description='Scrape restaurant data from Ann Arbor food and drink website'
    )
    
    parser.add_argument(
        '--scraper',
        choices=['agentql', 'playwright', 'both'],
        default='playwright',
        help='Choose which scraper to use (default: playwright)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='.',
        help='Output directory for CSV file (default: current directory)'
    )
    
    parser.add_argument(
        '--filename',
        type=str,
        default=None,
        help='Custom filename for output CSV (default: restaurants_TIMESTAMP.csv)'
    )
    
    parser.add_argument(
        '--max-pages',
        type=int,
        default=None,
        help='Maximum number of pages to scrape (default: all pages until all restaurants collected)'
    )
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("ANN ARBOR RESTAURANT SCRAPER")
    print("="*60)
    
    if args.max_pages:
        print(f"Max pages limit: {args.max_pages}")
    else:
        print("Will scrape until all restaurants are collected")
    
    restaurants = []
    
    if args.scraper == 'agentql' or args.scraper == 'both':
        print("\nStarting AgentQL scraper...")
        try:
            agentql_results = scrape_with_agentql(max_pages=args.max_pages)
            restaurants.extend(agentql_results)
            print(f"AgentQL scraper completed: {len(agentql_results)} restaurants found")
        except Exception as e:
            print(f"AgentQL scraper failed: {str(e)}")
            if args.scraper == 'agentql':
                print("\nFalling back to Playwright scraper...")
                args.scraper = 'playwright'
    
    if args.scraper == 'playwright' or args.scraper == 'both':
        print("\nStarting Playwright scraper...")
        try:
            playwright_results = scrape_with_playwright(max_pages=args.max_pages)
            restaurants.extend(playwright_results)
            print(f"Playwright scraper completed: {len(playwright_results)} restaurants found")
        except Exception as e:
            print(f"Playwright scraper failed: {str(e)}")
            if not restaurants:
                print("\nNo restaurants scraped. Exiting.")
                sys.exit(1)
    
    if not restaurants:
        print("\nNo restaurants found. Exiting.")
        sys.exit(1)
    
    print(f"\nTotal raw results: {len(restaurants)}")
    
    print("\nProcessing and cleaning data...")
    processed_restaurants = process_restaurant_data(restaurants)
    print(f"After processing: {len(processed_restaurants)} unique restaurants")
    
    print("\nExporting to CSV...")
    output_path = export_restaurants_to_csv(
        processed_restaurants,
        output_dir=args.output,
        filename=args.filename
    )
    
    print(f"\nSuccessfully exported to: {output_path}")
    print("\nScraping completed successfully!")

if __name__ == "__main__":
    main()

