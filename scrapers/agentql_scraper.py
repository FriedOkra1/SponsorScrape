import agentql
from playwright.sync_api import sync_playwright
import time
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class AgentQLRestaurantScraper:
    def __init__(self, max_pages=None):
        self.base_url = "https://www.annarbor.org/foodanddrink/"
        self.api_key = os.getenv("AGENTQL_API_KEY")
        self.restaurants = []
        self.max_pages = max_pages
        
    def scrape_all_restaurants(self) -> List[Dict]:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = agentql.wrap(browser.new_page())
            
            print(f"Navigating to {self.base_url}")
            page.goto(self.base_url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(3)
            
            # Scrape restaurants from main listing page with pagination
            self._scrape_main_page(page)
            
            browser.close()
            
        return self.restaurants
    
    def _scrape_main_page(self, page):
        print("Starting to scrape restaurant listings...")
        page_num = 1
        total_expected = None
        
        while True:
            # Check if we've reached max_pages limit
            if self.max_pages and page_num > self.max_pages:
                print(f"Reached maximum page limit ({self.max_pages})")
                break
            
            # Get expected total from pagination info
            if total_expected is None:
                try:
                    body_text = page.inner_text('body')
                    import re
                    page_info = re.findall(r'(\d+)\s*-\s*(\d+)\s*of\s*(\d+)', body_text)
                    if page_info:
                        total_expected = int(page_info[0][2])
                        print(f"Target: {total_expected} total restaurants")
                except:
                    pass
            
            print(f"\nScraping page {page_num}... (Total collected so far: {len(self.restaurants)})")
            restaurants_on_page = self._scrape_restaurants_from_page(page)
            print(f"  Found {restaurants_on_page} restaurants on page {page_num}")
            print(f"  Total collected: {len(self.restaurants)}/{total_expected if total_expected else '?'}")
            
            # Check if we've collected all expected restaurants
            if total_expected and len(self.restaurants) >= total_expected:
                print(f"\n✓ Collected all {len(self.restaurants)} restaurants!")
                break
            
            # Check if there's a next page
            if not self._has_next_page(page):
                print("No more pages to scrape")
                break
            
            # Go to next page
            self._go_to_next_page(page)
            time.sleep(3)
            page_num += 1
    
    def _scrape_restaurants_from_page(self, page) -> int:
        """Scrape all restaurants on current page by clicking Quick View buttons"""
        quick_view_query = """
        {
            quick_view_buttons[]
        }
        """
        
        count = 0
        try:
            # Query for all Quick View buttons on the page
            response = page.query_data(quick_view_query)
            
            if response and hasattr(response, 'quick_view_buttons'):
                buttons = response.quick_view_buttons
                print(f"  Found {len(buttons)} Quick View buttons")
                
                for idx, button in enumerate(buttons, 1):
                    print(f"    Extracting restaurant {idx}/{len(buttons)}...")
                    restaurant_data = self._extract_restaurant_details(page, button)
                    if restaurant_data:
                        self.restaurants.append(restaurant_data)
                        count += 1
                        print(f"      ✓ {restaurant_data.get('name', 'Unknown')}")
                    time.sleep(1)  # Brief pause between restaurants
            else:
                print("  No Quick View buttons found")
        
        except Exception as e:
            print(f"  Error scraping page: {str(e)}")
        
        return count
    
    def _extract_restaurant_details(self, page, button) -> Optional[Dict]:
        """Click Quick View button and extract restaurant details from modal"""
        try:
            # Click the Quick View button
            button.click()
            time.sleep(2)
            
            # Query for modal content
            modal_query = """
            {
                modal {
                    name
                    phone
                    email
                    address
                    website_link
                    description
                }
            }
            """
            
            try:
                details = page.query_data(modal_query)
                
                restaurant_info = {
                    'name': getattr(details.modal, 'name', '') if details and hasattr(details, 'modal') else '',
                    'email': getattr(details.modal, 'email', '') if details and hasattr(details, 'modal') else '',
                    'phone': getattr(details.modal, 'phone', '') if details and hasattr(details, 'modal') else '',
                    'address': getattr(details.modal, 'address', '') if details and hasattr(details, 'modal') else '',
                    'website': getattr(details.modal, 'website_link', '') if details and hasattr(details, 'modal') else '',
                    'description': getattr(details.modal, 'description', '') if details and hasattr(details, 'modal') else '',
                }
                
                # Close modal by pressing Escape
                page.keyboard.press('Escape')
                time.sleep(0.5)
                
                return restaurant_info
                
            except Exception as e:
                print(f"      Error extracting modal details: {str(e)}")
                # Try to close modal
                page.keyboard.press('Escape')
                time.sleep(0.5)
                return None
        
        except Exception as e:
            print(f"      Error clicking Quick View: {str(e)}")
            return None
    
    def _has_next_page(self, page) -> bool:
        # First check if we're on the last page
        try:
            body_text = page.inner_text('body')
            import re
            page_info = re.findall(r'(\d+)\s*-\s*(\d+)\s*of\s*(\d+)', body_text)
            
            if page_info:
                start, end, total = page_info[0]
                # If the end number equals or exceeds total, we're on the last page
                if int(end) >= int(total):
                    print(f"Reached last page ({end} of {total} restaurants)")
                    return False
        except:
            pass
        
        # Check for next button
        pagination_query = """
        {
            next_page_button
        }
        """
        
        try:
            response = page.query_data(pagination_query)
            return response and hasattr(response, 'next_page_button')
        except:
            return False
    
    def _go_to_next_page(self, page):
        pagination_query = """
        {
            next_page_button
        }
        """
        
        try:
            response = page.query_data(pagination_query)
            if response and hasattr(response, 'next_page_button'):
                response.next_page_button.click()
                print("Navigated to next page")
                # Wait for new page to load
                time.sleep(3)
        except Exception as e:
            print(f"Failed to navigate to next page: {str(e)}")

def scrape_with_agentql(max_pages=None) -> List[Dict]:
    scraper = AgentQLRestaurantScraper(max_pages=max_pages)
    return scraper.scrape_all_restaurants()

