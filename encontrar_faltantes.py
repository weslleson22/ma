#!/usr/bin/env python3
"""
Encontrar os 3 participantes que estão faltando
"""

import requests
from bs4 import BeautifulSoup
import re

def find_missing_participants():
    url = "https://www.ix.br/particip/slz"
    
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    print("=== ANÁLISE DETALHADA PARA ENCONTRAR FALTANTES ===")
    
    # Pegar todos os ASN links
    asn_links = soup.find_all('a', string=lambda x: x and x.isdigit() and len(x) >= 4)
    asn_from_links = set(link.get_text() for link in asn_links)
    
    print(f"ASNs encontrados via links: {sorted(asn_from_links)}")
    print(f"Total: {len(asn_from_links)}")
    
    # Pegar do texto
    full_text = soup.get_text()
    slz_match = re.search(r'IX\.br - São Luís - (\d+) Participantes', full_text)
    
    if slz_match:
        start_pos = slz_match.end()
        content_after = full_text[start_pos:start_pos + 15000]
        
        # Tentar diferentes padrões
        patterns = [
            r'(\d{4,})([A-Za-z][A-Za-z0-9\s\-\.\&\(\)]+?)(?:\s+(ISP|CAP|EDU|GOV|FIN|COM|CDN|PRV|JUS|LEG|MIL|ETC))?(?=\s+\d{4,}|\s*$)',
            r'(\d{4,})([A-Za-z][A-Za-z0-9\s\-\.\&\(\)]+?)(?:\s+(ISP|CAP|EDU|GOV|FIN|COM|CDN|PRV|JUS|LEG|MIL|ETC))?(?=\s+\d{4,})',
            r'(\d{4,})([^\d]+?)(?:\s+(ISP|CAP|EDU|GOV|FIN|COM|CDN|PRV|JUS|LEG|MIL|ETC))?(?=\s+\d{4,}|\s*$)'
        ]
        
        for i, pattern in enumerate(patterns):
            matches = re.findall(pattern, content_after)
            asn_from_regex = set(match[0] for match in matches)
            
            print(f"\nPadrão {i+1}: {len(matches)} matches")
            print(f"ASNs: {sorted(asn_from_regex)}")
            
            # Verificar diferenças
            missing_from_regex = asn_from_links - asn_from_regex
            extra_in_regex = asn_from_regex - asn_from_links
            
            if missing_from_regex:
                print(f"  ❌ Faltando no regex: {missing_from_regex}")
            if extra_in_regex:
                print(f"  ⚠️  Extras no regex: {extra_in_regex}")
        
        # Analisar manualmente o conteúdo
        print(f"\n=== ANÁLISE MANUAL DO CONTEÚDO ===")
        
        # Procurar por números que possam ser ASNs
        all_numbers = re.findall(r'\b(\d{4,})\b', content_after)
        unique_numbers = sorted(set(all_numbers))
        
        print(f"Todos os números de 4+ dígitos: {unique_numbers}")
        
        # Verificar quais não foram capturados
        captured_asns = set()
        for match in re.findall(patterns[0], content_after):
            captured_asns.add(match[0])
        
        missing_asns = set(unique_numbers) - captured_asns
        if missing_asns:
            print(f"❌ Possíveis ASNs não capturados: {missing_asns}")
            
            # Mostrar contexto desses números
            for asn in missing_asns:
                asn_pos = content_after.find(asn)
                if asn_pos != -1:
                    context_start = max(0, asn_pos - 50)
                    context_end = min(len(content_after), asn_pos + 100)
                    context = content_after[context_start:context_end]
                    print(f"\nContexto do ASN {asn}:")
                    print(f"...{context}...")

if __name__ == "__main__":
    find_missing_participants()
