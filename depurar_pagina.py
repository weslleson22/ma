#!/usr/bin/env python3
"""
Debug script to analyze the HTML structure of IX.br page
"""

import requests
from bs4 import BeautifulSoup

def debug_page_structure():
    url = "https://www.ix.br/particip/slz"
    
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    print("=== PAGE TITLE ===")
    print(soup.title.text if soup.title else "No title")
    
    print("\n=== MAIN CONTENT STRUCTURE ===")
    # Look for different possible containers
    containers = [
        soup.find('div', class_='content'),
        soup.find('main'),
        soup.find('article'),
        soup.find('div', id='content'),
        soup.find('div', class_='main-content')
    ]
    
    for i, container in enumerate(containers):
        if container:
            print(f"Container {i}: {container.name} with class/id: {container.get('class', container.get('id', 'N/A'))}")
            print(f"Length: {len(container.get_text())}")
    
    print("\n=== ALL LINKS WITH NUMBERS (Potential ASNs) ===")
    all_links = soup.find_all('a')
    asn_links = []
    
    for link in all_links:
        href = link.get('href', '')
        text = link.get_text().strip()
        
        # Check if text is a number (potential ASN)
        if text.isdigit() and len(text) >= 4:
            asn_links.append((text, href))
            print(f"ASN: {text} -> {href}")
    
    print(f"\nTotal potential ASNs found: {len(asn_links)}")
    
    print("\n=== TEXT AROUND ASN NUMBERS ===")
    # Get the full text and look for patterns
    full_text = soup.get_text()
    
    # Look for the specific pattern we saw in the web content
    import re
    pattern = r'(\d+)\s*\[([^\]]+)\]'
    matches = re.findall(pattern, full_text)
    
    for i, match in enumerate(matches[:10]):
        print(f"Match {i+1}: ASN={match[0]}, Name={match[1]}")
    
    print("\n=== RAW HTML SNIPPET AROUND PARTICIPANT AREA ===")
    # Try to find the specific area with participants
    if "São Luís" in full_text:
        print("Found 'São Luís' in the text")
        # Get context around this
        idx = full_text.find("São Luís")
        context = full_text[max(0, idx-100):idx+500]
        print(context[:1000])

if __name__ == "__main__":
    debug_page_structure()
