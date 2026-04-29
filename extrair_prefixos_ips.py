#!/usr/bin/env python3
"""
Extração de prefixos /24 usando bgp.he.net
"""

import requests
import re
import time
from bs4 import BeautifulSoup
from typing import List, Optional

def extract_prefixes_from_he(asn: str) -> List[str]:
    """
    Extrai prefixos /24 de um ASN usando bgp.he.net
    
    Args:
        asn: Número do ASN (ex: "1916")
        
    Returns:
        List[str]: Lista de prefixos /24 únicos
    """
    prefixes = set()
    
    try:
        # URL do bgp.he.net para o ASN
        url = f"https://bgp.he.net/AS{asn}"
        
        print(f"🔍 Extraindo prefixos do ASN {asn} via bgp.he.net...")
        
        # Fazer requisição
        response = requests.get(url, timeout=30, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        if response.status_code == 200:
            # Parse do HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Procurar por tabela de prefixos
            # O bgp.he.net geralmente tem uma tabela com os prefixos anunciados
            tables = soup.find_all('table')
            
            for table in tables:
                # Procurar por linhas que contenham IPs/prefixos
                rows = table.find_all('tr')
                
                for row in rows:
                    cells = row.find_all('td')
                    cell_text = ' '.join(cell.get_text().strip() for cell in cells)
                    
                    # Procurar por padrões de prefixos CIDR
                    prefix_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}/[0-9]{1,2}\b'
                    matches = re.findall(prefix_pattern, cell_text)
                    
                    for prefix in matches:
                        # Converter para /24 se não for
                        if '/' in prefix:
                            ip_part, mask = prefix.split('/')
                            octets = ip_part.split('.')
                            
                            if len(octets) == 4:
                                # Se já for /24, adiciona diretamente
                                if mask == '24':
                                    prefixes.add(prefix)
                                else:
                                    # Converte para /24
                                    prefix_24 = f"{octets[0]}.{octets[1]}.{octets[2]}.0/24"
                                    prefixes.add(prefix_24)
            
            # Se não encontrou na tabela, procurar no texto geral
            if not prefixes:
                text_content = soup.get_text()
                all_prefixes = re.findall(prefix_pattern, text_content)
                
                for prefix in all_prefixes:
                    if '/' in prefix:
                        ip_part, mask = prefix.split('/')
                        octets = ip_part.split('.')
                        
                        if len(octets) == 4:
                            if mask == '24':
                                prefixes.add(prefix)
                            else:
                                prefix_24 = f"{octets[0]}.{octets[1]}.{octets[2]}.0/24"
                                prefixes.add(prefix_24)
            
            print(f"✅ Encontrados {len(prefixes)} prefixos /24 para ASN {asn}")
            
        else:
            print(f"❌ Erro ao acessar ASN {asn}: {response.status_code}")
        
    except Exception as e:
        print(f"❌ Erro ao extrair prefixos do ASN {asn}: {e}")
    
    return sorted(list(prefixes))

def format_prefixes_for_csv(prefixes: List[str], max_display: int = 10) -> str:
    """
    Formata lista de prefixos para exibição no CSV
    
    Args:
        prefixes: Lista de prefixos
        max_display: Número máximo de prefixos para exibir
        
    Returns:
        str: String formatada com prefixos
    """
    if not prefixes:
        return "N/A"
    
    # Limitar número de prefixos para não sobrecarregar o CSV
    if len(prefixes) <= max_display:
        return "; ".join(prefixes)
    else:
        return "; ".join(prefixes[:max_display]) + f" ... (+{len(prefixes) - max_display} mais)"

def test_prefix_extraction():
    """Testar extração de prefixos para alguns ASNs"""
    
    print("=== TESTE DE EXTRAÇÃO DE PREFIXOS ===")
    
    test_asns = ['1916', '28652', '263528', '265994']
    
    for asn in test_asns:
        print(f"\n🔍 Testando ASN {asn}:")
        
        prefixes = extract_prefixes_from_he(asn)
        
        if prefixes:
            print(f"   📊 Total: {len(prefixes)} prefixos /24")
            print(f"   🌐 Exemplos: {prefixes[:5]}")
            
            # Formatar para CSV
            formatted = format_prefixes_for_csv(prefixes)
            print(f"   📄 Formato CSV: {formatted[:100]}...")
        else:
            print(f"   ❌ Nenhum prefixo encontrado")
        
        time.sleep(2)  # Rate limiting

if __name__ == "__main__":
    test_prefix_extraction()
