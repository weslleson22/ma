#!/usr/bin/env python3
"""
Detailed HTML structure analysis for IX.br São Luís
"""

import requests
from bs4 import BeautifulSoup
import re

def analyze_html():
    url = "https://www.ix.br/particip/slz"
    
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    print("=== DETAILED HTML ANALYSIS ===")
    
    # Find all tables
    tables = soup.find_all('table')
    print(f"Number of tables found: {len(tables)}")
    
    for i, table in enumerate(tables):
        print(f"\n--- Table {i+1} ---")
        rows = table.find_all('tr')
        print(f"Number of rows: {len(rows)}")
        
        if rows:
            # Show first few rows
            for j, row in enumerate(rows[:3]):
                cells = row.find_all(['td', 'th'])
                cell_texts = [cell.get_text().strip() for cell in cells]
                print(f"  Row {j+1}: {cell_texts}")
    
    # Look for divs with specific classes
    content_divs = soup.find_all('div', class_=lambda x: x and 'content' in x.lower())
    print(f"\nNumber of content divs: {len(content_divs)}")
    
    # Look for the specific text pattern
    full_text = soup.get_text()
    
    # Find the São Luís section
    slz_match = re.search(r'São Luís.*?(\d+)\s+Participantes', full_text, re.DOTALL)
    if slz_match:
        print(f"\nFound São Luís with {slz_match.group(1)} participants")
        
        # Get context around this match
        start = max(0, slz_match.start() - 100)
        end = min(len(full_text), slz_match.end() + 2000)
        context = full_text[start:end]
        
        print("\n=== CONTEXT AROUND SÃO LUÍS SECTION ===")
        print(context[:1500])
        
        # Look for ASN patterns in this context
        asn_pattern = r'(\d{4,})\s*([A-Za-z][A-Za-z0-9\s\-\.\&]+?)(?=\s+\d{4,}|\s+Tipo|\s+$)'
        matches = re.findall(asn_pattern, context)
        
        print(f"\n=== FOUND {len(matches)} POTENTIAL PARTICIPANTS ===")
        for i, (asn, name) in enumerate(matches[:10]):
            clean_name = re.sub(r'\s+', ' ', name.strip())
            print(f"{i+1}. ASN: {asn}, Name: {clean_name}")
    
    # Alternative: Look for all ASN links and their following siblings
    print("\n=== ANALYZING ASN LINKS AND CONTEXT ===")
    asn_links = soup.find_all('a', text=lambda x: x and x.isdigit() and len(x) >= 4)
    
    for i, link in enumerate(asn_links[:10]):
        asn = link.get_text()
        
        # Get parent element
        parent = link.parent
        if parent:
            parent_text = parent.get_text()
            print(f"\nASN {i+1}: {asn}")
            print(f"Parent text: {parent_text[:200]}...")
            
            # Try to find the next element that might be the name
            next_element = link.find_next()
            if next_element:
                next_text = next_element.get_text().strip()
                print(f"Next element: {next_text[:100]}")

if __name__ == "__main__":
    analyze_html()
