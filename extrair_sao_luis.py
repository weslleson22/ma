#!/usr/bin/env python3
"""
Web Scraping - IX.br São Luís (SLZ) Participants
Author: Data Engineer
Description: Extract participant information from IX.br São Luís website
"""

import requests
from bs4 import BeautifulSoup
import csv
import re
import time
from urllib.parse import urljoin
from typing import List, Dict, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IXScraper:
    """Class to handle IX.br participant data extraction"""
    
    def __init__(self):
        self.base_url = "https://www.ix.br"
        self.target_url = "https://www.ix.br/particip/sp"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def validate_response(self, response: requests.Response) -> bool:
        """Validate if the response contains valid data"""
        if response.status_code != 200:
            logger.error(f"HTTP {response.status_code}: {response.reason}")
            return False
        
        content_type = response.headers.get('content-type', '').lower()
        if 'text/html' not in content_type:
            logger.error(f"Unexpected content type: {content_type}")
            return False
        
        if len(response.text) < 1000:
            logger.error("Response content too short - possible error page")
            return False
        
        return True
    
    def fetch_page(self) -> Optional[BeautifulSoup]:
        """Fetch and parse the target webpage"""
        try:
            logger.info(f"Fetching data from: {self.target_url}")
            response = self.session.get(self.target_url, timeout=30)
            
            if not self.validate_response(response):
                return None
            
            soup = BeautifulSoup(response.text, 'html.parser')
            logger.info("Page fetched and parsed successfully")
            return soup
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return None
    
    def extract_participants(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract participant information from the parsed HTML"""
        participants = []
        
        try:
            # Parse the text content directly - this is more reliable for this structure
            text_content = soup.get_text()
            
            # Find the São Luís section
            slz_match = re.search(r'IX\.br - São Luís - (\d+) Participantes', text_content)
            if slz_match:
                # Get the content after this header
                start_pos = slz_match.end()
                content_after = text_content[start_pos:start_pos + 15000]
                
                # Enhanced pattern to match ASN, Name, and Type
                # Format: ASN Name Type (where Type can be ISP, CAP, EDU, GOV, FIN, COM, CDN, PRV, JUS, LEG, MIL, ETC)
                pattern = r'(\d{4,})([A-Za-z][A-Za-z0-9\s\-\.\&\(\)]+?)(?:\s+(ISP|CAP|EDU|GOV|FIN|COM|CDN|PRV|JUS|LEG|MIL|ETC))?(?=\s+\d{4,}|\s*$)'
                matches = re.findall(pattern, content_after)
                
                for asn, name, ptype in matches:
                    name = re.sub(r'\s+', ' ', name.strip())
                    
                    # Skip invalid entries
                    if not name or name.lower() in ['tipo', 'atm', 'trânsito', 'transporte', '']:
                        continue
                    
                    # Map type codes to descriptions
                    type_mapping = {
                        'ISP': 'provedor de conexão',
                        'CAP': 'provedor de conteúdo, aplicações ou serviços',
                        'EDU': 'educação',
                        'GOV': 'empresa estatal ou órgão governamental',
                        'FIN': 'mercado financeiro',
                        'COM': 'comércio eletrônico',
                        'CDN': 'CDN',
                        'PRV': 'empresa privada',
                        'JUS': 'poder judiciário',
                        'LEG': 'poder legislativo',
                        'MIL': 'militares',
                        'ETC': 'outros'
                    }
                    
                    # Use the type code as primary, description as secondary
                    participant_type = ptype if ptype else 'ETC'  # Default to ETC if no type found
                    type_description = type_mapping.get(ptype, 'outros') if ptype else 'outros'
                    
                    participants.append({
                        'ASN': asn,
                        'Nome': name,
                        'Tipo': participant_type,
                        'Descrição': type_description
                    })
            
            # Fallback: Try using ASN links if text parsing fails
            if not participants:
                logger.warning("Text parsing failed, trying ASN link approach...")
                asn_links = soup.find_all('a', string=lambda x: x and x.isdigit() and len(x) >= 4)
                
                for link in asn_links:
                    asn = link.get_text().strip()
                    
                    # Get the next element that should contain the name
                    next_element = link.find_next()
                    name = ""
                    participant_type = "ETC"
                    
                    if next_element:
                        name = next_element.get_text().strip()
                    
                    # Clean up the name
                    name = re.sub(r'\s+', ' ', name).strip()
                    
                    # Skip empty or invalid names
                    if not name or name.lower() in ['tipo', 'atm', 'trânsito', 'transporte', '']:
                        continue
                    
                    participants.append({
                        'ASN': asn,
                        'Nome': name,
                        'Tipo': participant_type,
                        'Descrição': 'outros'
                    })
            
            logger.info(f"Found {len(participants)} participants")
            
        except Exception as e:
            logger.error(f"Error extracting participants: {e}")
        
        return participants
    
    def remove_duplicates(self, participants: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Remove duplicate entries based on ASN"""
        seen_asns = set()
        unique_participants = []
        
        for participant in participants:
            if participant['ASN'] not in seen_asns:
                seen_asns.add(participant['ASN'])
                unique_participants.append(participant)
        
        logger.info(f"Removed {len(participants) - len(unique_participants)} duplicates")
        return unique_participants
    
    def save_to_csv(self, participants: List[Dict[str, str]], filename: str = "participantes_ixc_slz.csv") -> bool:
        """Save participants to CSV file"""
        try:
            if not participants:
                logger.error("No participants to save")
                return False
            
            # Sort by ASN for better organization
            participants.sort(key=lambda x: int(x['ASN']))
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['ASN', 'Nome', 'Tipo', 'Descrição']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for participant in participants:
                    writer.writerow(participant)
            
            logger.info(f"Successfully saved {len(participants)} participants to {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
            return False
    
    def run(self) -> bool:
        """Main execution method"""
        try:
            # Fetch the webpage
            soup = self.fetch_page()
            if not soup:
                logger.error("Failed to fetch webpage")
                return False
            
            # Extract participants
            participants = self.extract_participants(soup)
            if not participants:
                logger.error("No participants found")
                return False
            
            # Remove duplicates
            participants = self.remove_duplicates(participants)
            
            # Save to CSV
            success = self.save_to_csv(participants)
            
            if success:
                logger.info("Scraping completed successfully!")
                logger.info(f"Total participants extracted: {len(participants)}")
                
                # Display first few participants as sample
                print("\n=== Sample of extracted participants ===")
                for i, participant in enumerate(participants[:5]):
                    print(f"{i+1}. ASN: {participant['ASN']}, Nome: {participant['Nome']}, Tipo: {participant['Tipo']}")
                
                if len(participants) > 5:
                    print(f"... and {len(participants) - 5} more participants")
            
            return success
            
        except Exception as e:
            logger.error(f"Unexpected error in main execution: {e}")
            return False

def main():
    """Main function to run the scraper"""
    scraper = IXScraper()
    success = scraper.run()
    
    if success:
        print("\n✅ Scraping completed successfully!")
        print("📁 File 'participantes_ixc_slz.csv' has been created.")
    else:
        print("\n❌ Scraping failed. Check the logs for details.")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
