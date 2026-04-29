#!/usr/bin/env python3
"""
Analyze the structure of types column in IX.br São Luís page
"""

import requests
from bs4 import BeautifulSoup
import re

def analyze_types_structure():
    url = "https://www.ix.br/particip/slz"
    
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    print("=== ANALYZING TYPES COLUMN STRUCTURE ===")
    
    # Look for tables that might contain participant data
    tables = soup.find_all('table')
    
    for i, table in enumerate(tables):
        print(f"\n--- Table {i+1} ---")
        rows = table.find_all('tr')
        
        if len(rows) > 5:  # Likely the participants table
            print(f"Found table with {len(rows)} rows - analyzing structure...")
            
            # Analyze first few rows to understand the structure
            for j, row in enumerate(rows[:10]):
                cells = row.find_all(['td', 'th'])
                cell_texts = [cell.get_text().strip() for cell in cells]
                print(f"Row {j+1}: {cell_texts}")
                
                # Look for type patterns in this row
                for text in cell_texts:
                    if text in ['ISP', 'CAP', 'EDU', 'GOV', 'FIN', 'COM', 'CDN', 'PRV', 'JUS', 'LEG', 'MIL', 'ETC']:
                        print(f"  -> Found type: {text}")
    
    # Alternative: Look at the text content around participants
    full_text = soup.get_text()
    
    # Find the São Luís section
    slz_match = re.search(r'IX\.br - São Luís - (\d+) Participantes', full_text)
    if slz_match:
        start_pos = slz_match.end()
        content_after = full_text[start_pos:start_pos + 15000]
        
        print("\n=== ANALYZING TEXT STRUCTURE FOR TYPES ===")
        
        # Look for patterns with types
        lines = content_after.split('\n')
        
        for i, line in enumerate(lines[:50]):
            if any(type_code in line for type_code in ['ISP', 'CAP', 'EDU', 'GOV', 'FIN']):
                print(f"Line {i+1}: {line.strip()}")
        
        # Try to extract ASN-Name-Type patterns
        print("\n=== TRYING TO EXTRACT ASN-NAME-TYPE PATTERNS ===")
        
        # Pattern: ASN Name Type
        pattern = r'(\d{4,})([A-Za-z][A-Za-z0-9\s\-\.\&\(\)]+?)(?:\s+(ISP|CAP|EDU|GOV|FIN|COM|CDN|PRV|JUS|LEG|MIL|ETC))?(?=\s+\d{4,}|\s*$)'
        matches = re.findall(pattern, content_after)
        
        print(f"Found {len(matches)} matches with type patterns:")
        for i, (asn, name, ptype) in enumerate(matches[:15]):
            name_clean = re.sub(r'\s+', ' ', name.strip())
            print(f"{i+1}. ASN: {asn}, Name: {name_clean}, Type: {ptype if ptype else 'NONE'}")
    
    # Also check the structure around ASN links
    print("\n=== ANALYZING ASN LINKS AND SURROUNDING TEXT ===")
    asn_links = soup.find_all('a', string=lambda x: x and x.isdigit() and len(x) >= 4)
    
    for i, link in enumerate(asn_links[:10]):
        asn = link.get_text()
        
        # Get the parent and look for type information
        parent = link.parent
        if parent:
            parent_text = parent.get_text()
            
            # Look for type codes in the parent text
            types_found = []
            for type_code in ['ISP', 'CAP', 'EDU', 'GOV', 'FIN', 'COM', 'CDN', 'PRV', 'JUS', 'LEG', 'MIL', 'ETC']:
                if type_code in parent_text:
                    types_found.append(type_code)
            
            print(f"ASN {asn}: Types in parent text: {types_found}")
            
            # Show more context
            if types_found:
                print(f"  Context: {parent_text[:200]}...")

if __name__ == "__main__":
    analyze_types_structure()
