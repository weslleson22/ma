#!/usr/bin/env python3
"""
Explorar diferentes abordagens para a API RouteViews
"""

import requests
import json
import time

def explore_api_structure():
    """Explorar estrutura da API RouteViews"""
    
    print("=== EXPLORANDO ESTRUTURA DA API ROUTEVIEWS ===")
    
    # URLs base para testar
    base_urls = [
        "https://api.routeviews.org",
        "https://www.routeviews.org/api",
        "https://routeviews.org/api"
    ]
    
    # Endpoints possíveis
    endpoints = [
        "/bgpdata",
        "/bgpdata/v3",
        "/bgpdata/v2",
        "/route-views",
        "/peers",
        "/origin",
        "/prefixes"
    ]
    
    for base_url in base_urls:
        print(f"\n🔍 Testando base URL: {base_url}")
        
        # Testar endpoint raiz
        try:
            response = requests.get(base_url, timeout=10)
            print(f"  Raiz: {response.status_code}")
            if response.status_code == 200:
                print(f"  Conteúdo: {response.text[:200]}...")
        except:
            print(f"  Raiz: Erro de conexão")
        
        # Testar endpoints
        for endpoint in endpoints:
            url = base_url + endpoint
            try:
                response = requests.get(url, timeout=10)
                if response.status_code != 404:
                    print(f"  ✅ {endpoint}: {response.status_code}")
                    if response.status_code == 200:
                        try:
                            data = response.json()
                            if isinstance(data, dict):
                                print(f"    Chaves: {list(data.keys())[:5]}")
                        except:
                            pass
            except:
                pass

def test_alternative_apis():
    """Testar APIs alternativas para obter informações de ASN"""
    
    print("\n=== TESTANDO APIs ALTERNATIVAS ===")
    
    # APIs alternativas para informações de ASN
    alternative_apis = [
        {
            "name": "RIPE Stat",
            "url": "https://stat.ripe.net/data/announcements/?resource_asn=1916",
            "description": "RIPE NCC API"
        },
        {
            "name": "BGPlay",
            "url": "https://bgplay.ris.ripe.net/v1/api/play",
            "description": "RIPE BGPlay API"
        },
        {
            "name": "PeeringDB",
            "url": "https://www.peeringdb.com/api/net/1916",
            "description": "PeeringDB API"
        },
        {
            "name": "IPInfo",
            "url": "https://ipinfo.io/1916",
            "description": "IPInfo ASN API"
        }
    ]
    
    for api in alternative_apis:
        print(f"\n🔍 Testando {api['name']}: {api['description']}")
        print(f"   URL: {api['url']}")
        
        try:
            response = requests.get(api['url'], timeout=15)
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"   Tipo: {type(data)}")
                    
                    if isinstance(data, dict):
                        print(f"   Chaves: {list(data.keys())}")
                        
                        # Procurar por informações de prefixos
                        if 'data' in data:
                            data_content = data['data']
                            if isinstance(data_content, dict):
                                print(f"   Data keys: {list(data_content.keys())}")
                            elif isinstance(data_content, list):
                                print(f"   Data length: {len(data_content)}")
                                if data_content:
                                    print(f"   First item keys: {list(data_content[0].keys()) if isinstance(data_content[0], dict) else 'Not dict'}")
                        
                except json.JSONDecodeError:
                    print(f"   Resposta não JSON: {response.text[:200]}...")
            else:
                print(f"   Erro: {response.text[:100]}...")
                
        except Exception as e:
            print(f"   Erro: {e}")
        
        time.sleep(1)

def test_ripe_stat_api():
    """Testar API RIPE Stat especificamente para obter anúncios"""
    
    print("\n=== TESTANDO RIPE STAT API PARA ANÚNCIOS ===")
    
    # ASNs para testar
    test_asns = ['1916', '28652', '263528', '265994']
    
    for asn in test_asns:
        print(f"\n🔍 Testando ASN {asn}:")
        
        # RIPE Stat announcements API
        url = f"https://stat.ripe.net/data/announcements/?resource_asn={asn}&limit=100"
        
        try:
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'data' in data and 'announcements' in data['data']:
                    announcements = data['data']['announcements']
                    print(f"   ✅ Encontrados {len(announcements)} anúncios")
                    
                    # Extrair prefixos /24
                    prefixes = set()
                    for announcement in announcements[:10]:  # Limitar para teste
                        if 'prefixes' in announcement:
                            for prefix_info in announcement['prefixes']:
                                if 'prefix' in prefix_info:
                                    prefix = prefix_info['prefix']
                                    # Converter para /24 se necessário
                                    if '/' in prefix:
                                        ip_part = prefix.split('/')[0]
                                        octets = ip_part.split('.')
                                        if len(octets) == 4:
                                            prefix_24 = f"{octets[0]}.{octets[1]}.{octets[2]}.0/24"
                                            prefixes.add(prefix_24)
                    
                    print(f"   📊 Prefixos /24 únicos: {len(prefixes)}")
                    if prefixes:
                        print(f"   🌐 Exemplos: {list(prefixes)[:5]}")
                    
                else:
                    print(f"   ❌ Nenhum anúncio encontrado")
                    print(f"   Estrutura: {list(data.keys()) if isinstance(data, dict) else 'Not dict'}")
            
            else:
                print(f"   ❌ Erro: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Erro: {e}")
        
        time.sleep(2)  # Rate limiting

def test_peeringdb_prefixes():
    """Testar PeeringDB para informações de rede"""
    
    print("\n=== TESTANDO PEERINGDB PARA INFORMAÇÕES DE REDE ===")
    
    test_asns = ['1916', '28652', '263528']
    
    for asn in test_asns:
        print(f"\n🔍 Testando ASN {asn} no PeeringDB:")
        
        # PeeringDB API
        url = f"https://www.peeringdb.com/api/net?info ASN={asn}"
        
        try:
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                if data and len(data) > 0:
                    network_info = data[0]
                    print(f"   ✅ Rede encontrada: {network_info.get('name', 'N/A')}")
                    print(f"   📊 Informações: {network_info.get('info_prefixes4', 'N/A')} prefixos IPv4")
                    
                    # Mostrar campos relevantes
                    relevant_fields = ['name', 'asn', 'info_prefixes4', 'info_prefixes6', 'irr_as_set']
                    for field in relevant_fields:
                        value = network_info.get(field, 'N/A')
                        print(f"   {field}: {value}")
                else:
                    print(f"   ❌ Nenhuma rede encontrada")
            
            else:
                print(f"   ❌ Erro: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Erro: {e}")
        
        time.sleep(1)

if __name__ == "__main__":
    # Explorar estrutura da API
    explore_api_structure()
    
    # Testar APIs alternativas
    test_alternative_apis()
    
    # Testar RIPE Stat (parece promissor)
    test_ripe_stat_api()
    
    # Testar PeeringDB
    test_peeringdb_prefixes()
