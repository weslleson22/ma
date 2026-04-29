#!/usr/bin/env python3
"""
Verificação para garantir que todos os participantes estão sendo extraídos
"""

import requests
from bs4 import BeautifulSoup
import re

def verify_all_participants():
    url = "https://www.ix.br/particip/slz"
    
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    print("=== VERIFICAÇÃO COMPLETA DE PARTICIPANTES ===")
    
    # Encontrar o total informado na página
    full_text = soup.get_text()
    slz_match = re.search(r'IX\.br - São Luís - (\d+) Participantes', full_text)
    
    if slz_match:
        total_informed = slz_match.group(1)
        print(f"Total informado pela página: {total_informed} participantes")
        
        # Extrair todos os ASN links
        asn_links = soup.find_all('a', string=lambda x: x and x.isdigit() and len(x) >= 4)
        print(f"Total de ASN links encontrados: {len(asn_links)}")
        
        # Extrair via texto
        start_pos = slz_match.end()
        content_after = full_text[start_pos:start_pos + 15000]
        
        pattern = r'(\d{4,})([A-Za-z][A-Za-z0-9\s\-\.\&\(\)]+?)(?:\s+(ISP|CAP|EDU|GOV|FIN|COM|CDN|PRV|JUS|LEG|MIL|ETC))?(?=\s+\d{4,}|\s*$)'
        matches = re.findall(pattern, content_after)
        
        print(f"Total extraído via regex: {len(matches)}")
        
        print("\n=== TODOS OS PARTICIPANTES EXTRAÍDOS ===")
        for i, (asn, name, ptype) in enumerate(matches):
            name = re.sub(r'\s+', ' ', name.strip())
            print(f"{i+1:2d}. ASN: {asn} | Nome: {name} | Tipo: {ptype if ptype else 'ETC'}")
        
        print(f"\n=== RESUMO ===")
        print(f"Página informa: {total_informed}")
        print(f"ASN links: {len(asn_links)}")
        print(f"Regex matches: {len(matches)}")
        
        if len(matches) < int(total_informed):
            print(f"⚠️  Faltam {int(total_informed) - len(matches)} participantes!")
        else:
            print("✅ Todos os participantes foram extraídos!")
    else:
        print("Não foi possível encontrar o total de participantes na página")

if __name__ == "__main__":
    verify_all_participants()
