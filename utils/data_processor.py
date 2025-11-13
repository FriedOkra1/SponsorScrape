import re
from typing import List, Dict
from datetime import datetime

class RestaurantDataProcessor:
    def __init__(self):
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        self.phone_pattern = re.compile(r'[\d\(\)\-\.\s]{10,}')
        
    def process_restaurants(self, restaurants: List[Dict]) -> List[Dict]:
        processed = []
        
        for restaurant in restaurants:
            cleaned = self._clean_restaurant_data(restaurant)
            processed.append(cleaned)
        
        deduplicated = self._remove_duplicates(processed)
        
        for restaurant in deduplicated:
            restaurant['data_completeness_score'] = self._calculate_completeness(restaurant)
            restaurant['has_contact_form'] = self._check_contact_form(restaurant)
            restaurant['scraped_timestamp'] = datetime.now().isoformat()
        
        return deduplicated
    
    def _clean_restaurant_data(self, restaurant: Dict) -> Dict:
        cleaned = {}
        
        cleaned['name'] = self._clean_text(restaurant.get('name', ''))
        cleaned['email'] = self._clean_email(restaurant.get('email', ''))
        cleaned['phone'] = self._clean_phone(restaurant.get('phone', ''))
        cleaned['address'] = self._clean_address(restaurant.get('address', ''))
        cleaned['city_state_zip'] = self._extract_city_state_zip(restaurant.get('address', ''))
        cleaned['website'] = self._clean_url(restaurant.get('website', ''))
        cleaned['category'] = self._extract_category(restaurant.get('source_category', ''))
        cleaned['description'] = self._clean_text(restaurant.get('description', ''))
        
        return cleaned
    
    def _clean_text(self, text: str) -> str:
        if not text:
            return ''
        
        text = ' '.join(text.split())
        text = text.strip()
        
        return text
    
    def _clean_email(self, email: str) -> str:
        if not email:
            return ''
        
        email = email.lower().strip()
        email = email.replace('mailto:', '')
        
        match = self.email_pattern.search(email)
        if match:
            return match.group(0)
        
        return email if '@' in email else ''
    
    def _clean_phone(self, phone: str) -> str:
        if not phone:
            return ''
        
        phone = phone.replace('tel:', '')
        digits = re.sub(r'\D', '', phone)
        
        if len(digits) == 10:
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        elif len(digits) == 11 and digits[0] == '1':
            return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
        
        return phone.strip()
    
    def _clean_address(self, address: str) -> str:
        if not address:
            return ''
        
        address = self._clean_text(address)
        address = re.sub(r'\s+', ' ', address)
        
        return address
    
    def _extract_city_state_zip(self, address: str) -> str:
        if not address:
            return ''
        
        patterns = [
            r'([A-Za-z\s]+),\s*([A-Z]{2})\s*(\d{5})',
            r'([A-Za-z\s]+)\s+([A-Z]{2})\s+(\d{5})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, address)
            if match:
                city, state, zip_code = match.groups()
                return f"{city.strip()}, {state} {zip_code}"
        
        return ''
    
    def _clean_url(self, url: str) -> str:
        if not url:
            return ''
        
        url = url.strip()
        
        if url and not url.startswith('http'):
            url = f"https://{url}"
        
        return url
    
    def _extract_category(self, source_url: str) -> str:
        if not source_url:
            return 'General'
        
        category_map = {
            'bars': 'Bars & Breweries',
            'brewery': 'Bars & Breweries',
            'breweries': 'Bars & Breweries',
            'fine-dining': 'Fine Dining',
            'dining': 'Fine Dining',
            'coffee': 'Coffee Shops',
            'cafe': 'Coffee Shops',
            'vegan': 'Vegan & Vegetarian',
            'vegetarian': 'Vegan & Vegetarian',
            'international': 'International',
            'farmers': 'Farms & Markets',
            'market': 'Farms & Markets',
        }
        
        source_lower = source_url.lower()
        for key, value in category_map.items():
            if key in source_lower:
                return value
        
        return 'General'
    
    def _calculate_completeness(self, restaurant: Dict) -> float:
        fields = ['name', 'email', 'phone', 'address', 'website', 'description']
        filled_fields = sum(1 for field in fields if restaurant.get(field, ''))
        
        return round((filled_fields / len(fields)) * 100, 2)
    
    def _check_contact_form(self, restaurant: Dict) -> str:
        website = restaurant.get('website', '')
        if website:
            return 'Possible'
        return 'No'
    
    def _remove_duplicates(self, restaurants: List[Dict]) -> List[Dict]:
        seen_names = {}
        unique_restaurants = []
        
        for restaurant in restaurants:
            name = restaurant.get('name', '').lower().strip()
            
            if not name:
                continue
            
            if name in seen_names:
                existing = seen_names[name]
                
                if self._calculate_completeness(restaurant) > self._calculate_completeness(existing):
                    seen_names[name] = restaurant
            else:
                seen_names[name] = restaurant
        
        for restaurant in seen_names.values():
            unique_restaurants.append(restaurant)
        
        return sorted(unique_restaurants, key=lambda x: x.get('name', ''))

def process_restaurant_data(restaurants: List[Dict]) -> List[Dict]:
    processor = RestaurantDataProcessor()
    return processor.process_restaurants(restaurants)

