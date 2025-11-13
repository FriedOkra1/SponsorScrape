from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import time
from typing import List, Dict, Optional

class PlaywrightRestaurantScraper:
    def __init__(self, max_pages=None):
        self.base_url = "https://www.annarbor.org/foodanddrink/"
        self.restaurants = []
        self.max_pages = max_pages
        
    def scrape_all_restaurants(self) -> List[Dict]:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            )
            page = context.new_page()
            
            print(f"Navigating to {self.base_url}")
            page.goto(self.base_url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(3)
            
            # Scrape from main listing page with pagination
            print("Starting to scrape restaurant listings...")
            self._scrape_with_pagination(page)
            
            browser.close()
            
        return self.restaurants
    
    def _scrape_with_pagination(self, page):
        """Scrape all pages with pagination"""
        page_num = 1
        total_expected = None
        
        while True:
            # Check if we've reached max_pages limit
            if self.max_pages and page_num > self.max_pages:
                print(f"Reached maximum page limit ({self.max_pages})")
                break
            
            # Get expected total from pagination info
            if total_expected is None:
                body_text = page.inner_text('body')
                import re
                page_info = re.findall(r'(\d+)\s*-\s*(\d+)\s*of\s*(\d+)', body_text)
                if page_info:
                    total_expected = int(page_info[0][2])
                    print(f"Target: {total_expected} total restaurants")
            
            print(f"\nScraping page {page_num}... (Total collected so far: {len(self.restaurants)})")
            restaurants_on_page = self._scrape_current_page(page)
            print(f"  Found {restaurants_on_page} restaurants on page {page_num}")
            print(f"  Total collected: {len(self.restaurants)}/{total_expected if total_expected else '?'}")
            
            # Check if we've collected all expected restaurants
            if total_expected and len(self.restaurants) >= total_expected:
                print(f"\n✓ Collected all {len(self.restaurants)} restaurants!")
                break
            
            # Try to go to next page
            if not self._go_to_next_page(page):
                print("No more pages to scrape")
                break
            
            # Additional wait for JavaScript to finish loading
            time.sleep(2)
            page_num += 1
    
    def _scrape_current_page(self, page) -> int:
        """Scrape all restaurants on the current page"""
        initial_count = len(self.restaurants)
        
        # Find all Quick View buttons on the page
        quick_view_buttons = page.query_selector_all('button:has-text("QUICK VIEW")')
        print(f"  Found {len(quick_view_buttons)} Quick View buttons")
        
        for idx, button in enumerate(quick_view_buttons, 1):
            print(f"    Extracting restaurant {idx}/{len(quick_view_buttons)}...")
            restaurant_data = self._click_and_extract_details(page, button)
            if restaurant_data:
                self.restaurants.append(restaurant_data)
                print(f"      ✓ {restaurant_data.get('name', 'Unknown')}")
            time.sleep(1)  # Brief pause between restaurants
        
        return len(self.restaurants) - initial_count
    
    def _click_and_extract_details(self, page, button) -> Optional[Dict]:
        """Click Quick View button and extract restaurant details from modal"""
        try:
            # Scroll and click the button
            button.scroll_into_view_if_needed()
            time.sleep(0.5)
            button.click()
            time.sleep(2)
            
            # Wait for the specific Quick View modal to appear
            modal = None
            try:
                # Try to find the quickview-detail modal
                modal = page.wait_for_selector('div.quickview-detail.open', timeout=5000)
            except:
                # Fallback to other modal selectors
                for selector in ['[role="dialog"]', '[class*="modal"]', '[class*="popup"]']:
                    try:
                        modal = page.query_selector(selector)
                        if modal and modal.is_visible():
                            break
                    except:
                        continue
            
            if not modal:
                print("      ✗ No modal found")
                page.keyboard.press('Escape')
                time.sleep(0.5)
                return None
            
            # Extract data from modal
            name = self._extract_text_from_selectors(modal, ['h1', 'h2', 'h3', '[class*="title"]', '[class*="name"]'])
            email = self._find_email_in_element(modal)
            phone = self._find_phone_in_element(modal)
            address = self._find_address_in_element(modal)
            website = self._find_website_in_element(modal)
            
            # Look for description in ABOUT section
            description = ''
            about_section = modal.query_selector('[class*="about"], [class*="description"]')
            if about_section:
                description = about_section.inner_text().strip()
            else:
                # Try to get description from paragraphs
                description = self._extract_text_from_selectors(modal, ['p', '[class*="desc"]'])
            
            # Close the modal
            try:
                # Try clicking close button
                close_btn = modal.query_selector('button:has-text("Close"), [aria-label="Close"], [class*="close"]')
                if close_btn:
                    close_btn.click()
                else:
                    page.keyboard.press('Escape')
                time.sleep(0.5)
            except:
                page.keyboard.press('Escape')
                time.sleep(0.5)
            
            return {
                'name': name,
                'email': email,
                'phone': phone,
                'address': address,
                'website': website,
                'description': description[:500] if description else '',
            }
            
        except Exception as e:
            print(f"      Error extracting details: {str(e)}")
            try:
                page.keyboard.press('Escape')
                time.sleep(0.5)
            except:
                pass
            return None
    
    def _extract_text_from_selectors(self, element, selectors: List[str]) -> str:
        for selector in selectors:
            try:
                elem = element.query_selector(selector)
                if elem:
                    text = elem.inner_text().strip()
                    if text:
                        return text
            except:
                continue
        return ""
    
    def _find_email_in_element(self, element) -> str:
        try:
            email_selectors = [
                'a[href^="mailto:"]',
                '[class*="email"]',
                '[data-email]',
            ]
            
            for selector in email_selectors:
                elem = element.query_selector(selector)
                if elem:
                    href = elem.get_attribute('href')
                    if href and 'mailto:' in href:
                        return href.replace('mailto:', '').strip()
                    text = elem.inner_text().strip()
                    if '@' in text:
                        return text
            
            text = element.inner_text()
            import re
            emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
            if emails:
                return emails[0]
                
        except:
            pass
        
        return ""
    
    def _find_phone_in_element(self, element) -> str:
        try:
            phone_selectors = [
                'a[href^="tel:"]',
                '[class*="phone"]',
                '[data-phone]',
            ]
            
            for selector in phone_selectors:
                elem = element.query_selector(selector)
                if elem:
                    href = elem.get_attribute('href')
                    if href and 'tel:' in href:
                        return href.replace('tel:', '').strip()
                    text = elem.inner_text().strip()
                    if any(char.isdigit() for char in text):
                        return text
            
            text = element.inner_text()
            import re
            phones = re.findall(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
            if phones:
                return phones[0]
                
        except:
            pass
        
        return ""
    
    def _find_address_in_element(self, element) -> str:
        try:
            # First try standard address selectors
            address_selectors = [
                '[class*="address"]',
                '[itemprop="address"]',
                '[data-address]',
            ]
            
            for selector in address_selectors:
                elem = element.query_selector(selector)
                if elem:
                    return elem.inner_text().strip()
            
            # Try to find address in modal text using regex
            text = element.inner_text()
            import re
            # Look for street addresses (numbers followed by street names)
            address_patterns = [
                r'\d+\s+[A-Z][a-z]+\s+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Circle|Court|Ct|Way|Place|Pl)[^,\n]*',
                r'\d+\s+[A-Z]\.?\s+[A-Z][a-z]+\s+[A-Z][a-z]+[^,\n]*',
            ]
            
            for pattern in address_patterns:
                matches = re.findall(pattern, text)
                if matches:
                    return matches[0].strip()
                    
        except:
            pass
        
        return ""
    
    def _find_website_in_element(self, element) -> str:
        try:
            # Look for "VISIT WEBSITE" link (may be relative URL through tracking system)
            website_link = element.query_selector('a:has-text("VISIT WEBSITE")')
            if website_link:
                href = website_link.get_attribute('href')
                if href:
                    # If it's a relative tracking URL, we need to follow it or extract the real URL
                    # For now, return the full URL by prepending base domain
                    if href.startswith('/'):
                        # It's a tracking URL - we'll need to click it or parse it
                        # For simplicity, let's try to parse the encoded redirect parameter
                        if '/plugins/crm/count/' in href:
                            try:
                                import base64
                                import json
                                import urllib.parse
                                # Extract the val parameter
                                if 'val=' in href:
                                    val_param = href.split('val=')[1]
                                    # Decode URL encoding
                                    decoded = urllib.parse.unquote(val_param)
                                    # Decode base64
                                    decoded_bytes = base64.b64decode(decoded)
                                    decoded_str = decoded_bytes.decode('utf-8')
                                    # Parse JSON
                                    data = json.loads(decoded_str)
                                    if 'redirect' in data:
                                        return data['redirect']
                            except:
                                pass
                        return f"https://www.annarbor.org{href}"
                    elif href.startswith('http'):
                        # Exclude social media and annarbor.org
                        if 'facebook.com' not in href and 'instagram.com' not in href and '/listing/' not in href:
                            return href
            
            # Try other website link patterns
            website_selectors = [
                'a[href*="http"]:has-text("Website")',
                'a[href*="http"]:has-text("Visit")',
                '[class*="website"] a',
            ]
            
            for selector in website_selectors:
                elem = element.query_selector(selector)
                if elem:
                    href = elem.get_attribute('href')
                    if href and 'annarbor.org' not in href and 'facebook.com' not in href and 'instagram.com' not in href:
                        return href
                    
        except:
            pass
        
        return ""
    
    def _go_to_next_page(self, page) -> bool:
        """Navigate to next page if available"""
        # First check if we're already on the last page
        body_text = page.inner_text('body')
        import re
        current_page_info = re.findall(r'(\d+)\s*-\s*(\d+)\s*of\s*(\d+)', body_text)
        
        if current_page_info:
            start, end, total = current_page_info[0]
            # If the end number equals or exceeds total, we're on the last page
            if int(end) >= int(total):
                print(f"  Reached last page ({end} of {total} restaurants)")
                return False
        
        # Look for "Next Page" link
        next_page_selectors = [
            'a:has-text("Next Page")',
            'button:has-text("Next Page")',
            'a:has-text("Next")',
            'button:has-text("Next")',
            '[aria-label="Next"]',
            '[class*="next"]',
        ]
        
        for selector in next_page_selectors:
            try:
                next_btn = page.query_selector(selector)
                if next_btn and next_btn.is_visible() and next_btn.is_enabled():
                    # Check if button is disabled
                    classes = next_btn.get_attribute('class') or ''
                    if 'disabled' in classes.lower():
                        print("  Next button is disabled - reached end")
                        return False
                    
                    next_btn.scroll_into_view_if_needed()
                    time.sleep(0.5)
                    next_btn.click()
                    
                    # Wait for page to change - check that pagination info has updated
                    max_wait = 10
                    wait_count = 0
                    while wait_count < max_wait:
                        time.sleep(1)
                        new_body_text = page.inner_text('body')
                        new_page_info = re.findall(r'(\d+)\s*-\s*(\d+)\s*of\s*(\d+)', new_body_text)
                        
                        # Check if page numbers have changed
                        if current_page_info and new_page_info:
                            if new_page_info[0][0] != current_page_info[0][0]:
                                print("  Navigated to next page")
                                return True
                        
                        wait_count += 1
                    
                    # If we waited max time but page didn't change, we're stuck
                    print("  Page didn't change after clicking - reached end")
                    return False
                    
            except Exception as e:
                print(f"  Error navigating to next page: {str(e)}")
                continue
        
        return False

def scrape_with_playwright(max_pages=None) -> List[Dict]:
    scraper = PlaywrightRestaurantScraper(max_pages=max_pages)
    return scraper.scrape_all_restaurants()

