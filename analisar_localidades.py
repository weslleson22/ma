#!/usr/bin/env python3
"""
Analisar estrutura das localidades do IX.br
"""

import requests
from bs4 import BeautifulSoup
import re

def analyze_locations():
    # URL principal de localidades
    url = "https://www.ix.br/localidades/atuais"
    
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        print("=== ANÁLISE DAS LOCALIDADES DO IX.br ===")
        
        # Procurar links de localidades
        all_links = soup.find_all('a')
        location_links = []
        
        for link in all_links:
            href = link.get('href', '')
            text = link.get_text().strip()
            
            # Verificar se é link de localidade
            if '/particip/' in href and text:
                location_links.append({
                    'text': text,
                    'url': href,
                    'full_url': f"https://www.ix.br{href}" if href.startswith('/') else href
                })
        
        print(f"Total de localidades encontradas: {len(location_links)}")
        
        # Exibir as localidades
        print("\n=== LOCALIDADES ENCONTRADAS ===")
        for i, loc in enumerate(location_links, 1):
            print(f"{i:2d}. {loc['text']} -> {loc['url']}")
        
        # Verificar se há uma página principal com lista
        print(f"\n=== VERIFICANDO ESTRUTURA DA PÁGINA ===")
        
        # Procurar por tabelas ou listas
        tables = soup.find_all('table')
        print(f"Tabelas encontradas: {len(tables)}")
        
        lists = soup.find_all(['ul', 'ol'])
        print(f"Listas encontradas: {len(lists)}")
        
        # Procurar por selects ou dropdowns
        selects = soup.find_all('select')
        print(f"Selects encontrados: {len(selects)}")
        
        # Mostrar amostra do conteúdo
        if tables:
            print(f"\n=== AMOSTRA DA PRIMEIRA TABELA ===")
            first_table = tables[0]
            rows = first_table.find_all('tr')[:10]
            for row in rows:
                cells = row.find_all(['td', 'th'])
                cell_texts = [cell.get_text().strip() for cell in cells]
                print(f"  {cell_texts}")
        
        return location_links
        
    except Exception as e:
        print(f"Erro: {e}")
        return []

def test_specific_location(location_code):
    """Testar extração de uma localidade específica"""
    url = f"https://www.ix.br/particip/{location_code}"
    
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        print(f"\n=== TESTANDO LOCALIDADE: {location_code.upper()} ===")
        
        # Verificar se a página é válida
        full_text = soup.get_text()
        
        # Procurar por informações de localidade
        location_match = re.search(r'IX\.br - ([^-]+) - (\d+) Participantes', full_text)
        if location_match:
            city = location_match.group(1).strip()
            total = location_match.group(2)
            print(f"Cidade: {city}")
            print(f"Total informado: {total} participantes")
        else:
            print("Não foi possível encontrar informações da localidade")
        
        # Contar ASN links
        asn_links = soup.find_all('a', string=lambda x: x and x.isdigit() and len(x) >= 4)
        print(f"ASN links encontrados: {len(asn_links)}")
        
        return True
        
    except Exception as e:
        print(f"Erro ao testar {location_code}: {e}")
        return False

if __name__ == "__main__":
    locations = analyze_locations()
    
    # Testar algumas localidades
    test_codes = ['sp', 'rj', 'slz', 'ce']
    
    print(f"\n=== TESTANDO LOCALIDADES ESPECÍFICAS ===")
    for code in test_codes:
        test_specific_location(code)
