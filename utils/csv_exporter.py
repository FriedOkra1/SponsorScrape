import pandas as pd
from typing import List, Dict
from datetime import datetime
import os

class CSVExporter:
    def __init__(self, output_dir: str = "."):
        self.output_dir = output_dir
        self.columns = [
            'name',
            'email',
            'phone',
            'address',
            'city_state_zip',
            'website',
            'category',
            'description',
            'has_contact_form',
            'data_completeness_score',
            'scraped_timestamp'
        ]
    
    def export_to_csv(self, restaurants: List[Dict], filename: str = None) -> str:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"restaurants_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        df = pd.DataFrame(restaurants)
        
        for col in self.columns:
            if col not in df.columns:
                df[col] = ''
        
        df = df[self.columns]
        
        df = df.fillna('')
        
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        
        return filepath
    
    def generate_summary_report(self, restaurants: List[Dict]) -> Dict:
        if not restaurants:
            return {
                'total_restaurants': 0,
                'restaurants_with_email': 0,
                'restaurants_without_email': 0,
                'restaurants_with_phone': 0,
                'restaurants_with_website': 0,
                'average_completeness': 0,
                'categories': {}
            }
        
        df = pd.DataFrame(restaurants)
        
        report = {
            'total_restaurants': len(df),
            'restaurants_with_email': len(df[df['email'] != '']),
            'restaurants_without_email': len(df[df['email'] == '']),
            'restaurants_with_phone': len(df[df['phone'] != '']),
            'restaurants_with_website': len(df[df['website'] != '']),
            'average_completeness': df['data_completeness_score'].mean() if 'data_completeness_score' in df.columns else 0,
        }
        
        if 'category' in df.columns:
            report['categories'] = df['category'].value_counts().to_dict()
        else:
            report['categories'] = {}
        
        return report
    
    def print_summary(self, report: Dict):
        print("\n" + "="*60)
        print("SCRAPING SUMMARY REPORT")
        print("="*60)
        print(f"\nTotal Restaurants: {report['total_restaurants']}")
        print(f"Restaurants with Email: {report['restaurants_with_email']}")
        print(f"Restaurants without Email: {report['restaurants_without_email']}")
        print(f"Restaurants with Phone: {report['restaurants_with_phone']}")
        print(f"Restaurants with Website: {report['restaurants_with_website']}")
        print(f"Average Data Completeness: {report['average_completeness']:.2f}%")
        
        if report['categories']:
            print("\nRestaurants by Category:")
            for category, count in sorted(report['categories'].items()):
                print(f"  {category}: {count}")
        
        print("="*60 + "\n")

def export_restaurants_to_csv(restaurants: List[Dict], output_dir: str = ".", filename: str = None) -> str:
    exporter = CSVExporter(output_dir)
    filepath = exporter.export_to_csv(restaurants, filename)
    
    report = exporter.generate_summary_report(restaurants)
    exporter.print_summary(report)
    
    return filepath

