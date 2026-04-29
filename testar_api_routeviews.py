#!/usr/bin/env python3
"""
Teste da API RouteViews para obter IPs por ASN
"""

import requests
import json
import time

def test_routeviews_endpoints():
    """Testar diferentes endpoints da API RouteViews"""
    
    base_url = "https://api.routeviews.org"
    
    print("=== TESTANDO API ROUTEVIEWS ===")
    
    # Testar endpoints conhecidos
    endpoints = [
        "/bgpdata/v3/peer-asns",
        "/bgpdata/v3/route-views/br1/origin/1916/latest",
        "/bgpdata/v3/route-views/br1/origin/28652/latest",
        "/bgpdata/v3/route-views/br1/origin/263528/latest",
        "/bgpdata/v3/route-views/br1/origin/265994/latest",
    ]
    
    for endpoint in endpoints:
        url = base_url + endpoint
        print(f"\n🔍 Testando: {url}")
        
        try:
            response = requests.get(url, timeout=30)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"Tipo de dado: {type(data)}")
                    
                    if isinstance(data, dict):
                        print(f"Chaves: {list(data.keys())}")
                        if 'announcements' in data:
                            announcements = data['announcements']
                            print(f"Anúncios encontrados: {len(announcements)}")
                            
                            # Mostrar alguns exemplos
                            for i, announcement in enumerate(announcements[:3]):
                                print(f"  Anúncio {i+1}: {announcement}")
                        
                    elif isinstance(data, list):
                        print(f"Tamanho da lista: {len(data)}")
                        if data:
                            print(f"Primeiro item: {data[0]}")
                    
                except json.JSONDecodeError:
                    print("Resposta não é JSON válido")
                    print(f"Conteúdo (primeiros 200 chars): {response.text[:200]}")
            
            else:
                print(f"Erro: {response.text[:200]}")
                
        except Exception as e:
            print(f"Erro na requisição: {e}")
        
        # Pequeno delay entre requisições
        time.sleep(1)

def test_specific_asn(asn):
    """Testar obtenção de rotas para um ASN específico"""
    
    print(f"\n=== TESTANDO ASN ESPECÍFICO: {asn} ===")
    
    # Tentar diferentes coletores de dados
    collectors = ['route-views/br1', 'route-views/br2', 'route-views/sp', 'route-views/saopaulo']
    
    for collector in collectors:
        url = f"https://api.routeviews.org/bgpdata/v3/{collector}/origin/{asn}/latest"
        print(f"\n🔍 Testando coletor: {collector}")
        
        try:
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'announcements' in data:
                    announcements = data['announcements']
                    print(f"✅ Encontrados {len(announcements)} anúncios")
                    
                    # Extrair IPs /24 únicos
                    prefixes = set()
                    for announcement in announcements:
                        if 'prefix' in announcement:
                            prefix = announcement['prefix']
                            # Converter para /24 se necessário
                            if '/' in prefix:
                                ip_part = prefix.split('/')[0]
                                octets = ip_part.split('.')
                                if len(octets) == 4:
                                    # Criar prefixo /24
                                    prefix_24 = f"{octets[0]}.{octets[1]}.{octets[2]}.0/24"
                                    prefixes.add(prefix_24)
                    
                    print(f"📊 Prefixos /24 únicos: {len(prefixes)}")
                    if prefixes:
                        print(f"🌐 Exemplos: {list(prefixes)[:5]}")
                    
                    return list(prefixes)
                else:
                    print("❌ Nenhum anúncio encontrado")
            else:
                print(f"❌ Erro: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Erro: {e}")
        
        time.sleep(0.5)
    
    return []

def extract_prefixes_from_announcements(announcements):
    """Extrair prefixos /24 dos anúncios"""
    prefixes = set()
    
    for announcement in announcements:
        if 'prefix' in announcement:
            prefix = announcement['prefix']
            
            # Se já é /24, adiciona diretamente
            if prefix.endswith('/24'):
                prefixes.add(prefix)
            else:
                # Converte para /24
                ip_part = prefix.split('/')[0]
                octets = ip_part.split('.')
                if len(octets) == 4:
                    prefix_24 = f"{octets[0]}.{octets[1]}.{octets[2]}.0/24"
                    prefixes.add(prefix_24)
    
    return sorted(list(prefixes))

if __name__ == "__main__":
    # Testar endpoints básicos
    test_routeviews_endpoints()
    
    # Testar ASNs específicos (do IX.br São Luís)
    test_asns = ['1916', '28652', '263528', '265994']
    
    for asn in test_asns:
        prefixes = test_specific_asn(asn)
        print(f"\n📋 ASN {asn}: {len(prefixes)} prefixos /24")
        if prefixes:
            print(f"   {prefixes[:10]}")  # Mostrar primeiros 10
