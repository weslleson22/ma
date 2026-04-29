#!/usr/bin/env python3
"""
Testar diferentes fontes de dados BGP para obter prefixos /24 por ASN
"""

import requests
import json
import time
import re

def test_routeviews_correct_endpoints():
    """Testar endpoints corretos da RouteViews API"""
    
    print("=== TESTANDO ENDPOINTS CORRETOS ROUTEVIEWS ===")
    
    # Base URL correta da RouteViews
    base_url = "https://api.routeviews.org"
    
    # Endpoints conhecidos
    endpoints = [
        "/bgpdata/v3/route-views2/origin/1916/latest",
        "/bgpdata/v3/route-views2/origin/28652/latest", 
        "/bgpdata/v3/route-views2/origin/263528/latest",
        "/bgpdata/v3/route-views3/origin/1916/latest",
        "/bgpdata/v3/route-views4/origin/1916/latest",
        "/bgpdata/v3/route-views/origin/1916/latest",
        "/bgpdata/v3/route-views.saix/origin/1916/latest",
        "/bgpdata/v3/route-views.nap/origin/1916/latest",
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
                    print(f"✅ Sucesso! Tipo: {type(data)}")
                    
                    if isinstance(data, dict):
                        print(f"Chaves: {list(data.keys())}")
                        
                        if 'announcements' in data:
                            announcements = data['announcements']
                            print(f"Anúncios: {len(announcements)}")
                            
                            # Mostrar estrutura de um anúncio
                            if announcements:
                                print(f"Exemplo: {announcements[0]}")
                        
                        if 'data' in data:
                            print(f"Data: {type(data['data'])}")
                    
                except json.JSONDecodeError:
                    print("Resposta não é JSON")
                    print(f"Conteúdo: {response.text[:300]}...")
            
            elif response.status_code == 404:
                print("❌ Endpoint não encontrado")
            else:
                print(f"❌ Erro: {response.status_code}")
                print(f"Conteúdo: {response.text[:200]}...")
                
        except Exception as e:
            print(f"❌ Erro: {e}")
        
        time.sleep(0.5)

def test_knowledgbase_api():
    """Testar API Knowledgebase para BGP data"""
    
    print("\n=== TESTANDO KNOWLEDGEBASE API ===")
    
    # Knowledgebase API (alternativa)
    urls = [
        "https://api.knowledgbase.com/v1/asn/1916/prefixes",
        "https://api.knowledgbase.com/v1/asn/28652/prefixes",
        "https://bgp.he.net/AS1916",
        "https://bgp.he.net/AS28652",
    ]
    
    for url in urls:
        print(f"\n🔍 Testando: {url}")
        
        try:
            response = requests.get(url, timeout=20)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                content = response.text
                print(f"Conteúdo (primeiros 300): {content[:300]}...")
                
                # Procurar por IPs/prefixos no conteúdo
                ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}/[0-9]{1,2}\b'
                prefixes = re.findall(ip_pattern, content)
                
                if prefixes:
                    print(f"Prefixos encontrados: {len(prefixes)}")
                    print(f"Exemplos: {prefixes[:5]}")
                
        except Exception as e:
            print(f"❌ Erro: {e}")
        
        time.sleep(1)

def test_bgpstream_api():
    """Testar BGPStream API"""
    
    print("\n=== TESTANDO BGPSTREAM API ===")
    
    # BGPStream API (CAIDA)
    url = "https://api.bgpstream.com/v2/bgp-dumps"
    
    try:
        response = requests.get(url, timeout=20)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Dumps disponíveis: {len(data.get('data', []))}")
            
            # Mostrar dumps recentes
            if 'data' in data:
                for dump in data['data'][:3]:
                    print(f"Dump: {dump}")
        
    except Exception as e:
        print(f"❌ Erro: {e}")

def test_ripe_ris_api():
    """Testar RIPE RIS API (Routing Information Service)"""
    
    print("\n=== TESTANDO RIPE RIS API ===")
    
    # RIPE RIS API endpoints
    test_asns = ['1916', '28652', '263528']
    
    for asn in test_asns:
        print(f"\n🔍 Testando ASN {asn} no RIPE RIS:")
        
        # RIPE RIS Whois API
        urls = [
            f"https://ris-live.ripe.net/v1/stream/?filter.announcements.type=origin&filter.announcements.asn={asn}",
            f"https://stat.ripe.net/data/whois/?resource=AS{asn}",
            f"https://stat.ripe.net/data/routing-status/?resource=AS{asn}",
        ]
        
        for url in urls:
            print(f"   URL: {url}")
            
            try:
                response = requests.get(url, timeout=15)
                print(f"   Status: {response.status_code}")
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        print(f"   ✅ Tipo: {type(data)}")
                        
                        if isinstance(data, dict):
                            print(f"   Chaves: {list(data.keys())[:5]}")
                            
                            # Procurar por dados de roteamento
                            if 'data' in data:
                                data_content = data['data']
                                if isinstance(data_content, dict):
                                    print(f"   Data keys: {list(data_content.keys())}")
                                    
                                    # Procurar por prefixos
                                    if 'prefixes' in data_content:
                                        prefixes = data_content['prefixes']
                                        print(f"   📊 Prefixos: {len(prefixes) if isinstance(prefixes, list) else 'Not list'}")
                                        
                                        if isinstance(prefixes, list) and prefixes:
                                            print(f"   🌐 Exemplos: {prefixes[:3]}")
                        
                    except json.JSONDecodeError:
                        print(f"   Não JSON: {response.text[:200]}...")
                
                else:
                    print(f"   ❌ Erro: {response.status_code}")
                
            except Exception as e:
                print(f"   ❌ Erro: {e}")
            
            time.sleep(1)

def test_manual_prefix_extraction():
    """Testar extração manual de prefixos usando whois e outras ferramentas"""
    
    print("\n=== TESTANDO EXTRAÇÃO MANUAL DE PREFIXOS ===")
    
    test_asns = ['1916', '28652', '263528']
    
    for asn in test_asns:
        print(f"\n🔍 Testando ASN {asn}:")
        
        # Tentar diferentes abordagens
        approaches = [
            {
                "name": "Team Cymru ASN to IPs",
                "url": f"https://asn.cymru.com/api/v1/asn/{asn}",
                "description": "Converte ASN para blocos de IP"
            },
            {
                "name": "IPInfo ASN Info", 
                "url": f"https://ipinfo.io/{asn}.json",
                "description": "Informações de ASN incluindo blocos"
            },
            {
                "name": "ASN Lookup",
                "url": f"https://asnlookup.com/api/lookup?asn={asn}",
                "description": "Lookup de ASN com prefixos"
            }
        ]
        
        for approach in approaches:
            print(f"   📡 {approach['name']}:")
            
            try:
                response = requests.get(approach['url'], timeout=20)
                print(f"      Status: {response.status_code}")
                
                if response.status_code == 200:
                    content = response.text
                    print(f"      Conteúdo (primeiros 200): {content[:200]}...")
                    
                    # Procurar por padrões de IP
                    ip_patterns = [
                        r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}/[0-9]{1,2}\b',  # CIDR
                        r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',           # IPs simples
                    ]
                    
                    for pattern in ip_patterns:
                        matches = re.findall(pattern, content)
                        if matches:
                            print(f"      📊 Encontrados {len(matches)} IPs/prefixos")
                            print(f"      🌐 Exemplos: {matches[:5]}")
                            break
                
                else:
                    print(f"      ❌ Erro: {response.status_code}")
                
            except Exception as e:
                print(f"      ❌ Erro: {e}")
            
            time.sleep(1)

if __name__ == "__main__":
    # Testar RouteViews com endpoints corretos
    test_routeviews_correct_endpoints()
    
    # Testar Knowledgebase API
    test_knowledgbase_api()
    
    # Testar BGPStream
    test_bgpstream_api()
    
    # Testar RIPE RIS
    test_ripe_ris_api()
    
    # Testar extração manual
    test_manual_prefix_extraction()
