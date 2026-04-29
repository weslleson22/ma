#!/usr/bin/env python3
"""
Teste do script completo com IPs usando apenas São Luís como exemplo
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrape_ix_all_locations_with_ips import IXAllLocationsWithIPsScraper
import logging

def test_sao_luis_only():
    """Testar extração apenas de São Luís com IPs"""
    
    print("🧪 TESTE - EXTRAÇÃO DE SÃO LUÍS COM IPs /24")
    print("="*50)
    
    # Criar scraper
    scraper = IXAllLocationsWithIPsScraper()
    
    # Criar localidade manual para teste
    test_location = {
        'city': 'São Luís',
        'state': 'MA',
        'location_code': 'slz',
        'url': 'https://www.ix.br/particip/slz'
    }
    
    # Extrair participantes de São Luís
    participants = scraper.scrape_location(test_location)
    
    print(f"\n📊 Resultado: {len(participants)} participantes extraídos")
    
    if participants:
        # Mostrar amostra com IPs
        print("\n📋 AMOSTRA COM IPs:")
        print("-" * 100)
        print(f"{'ASN':<8} {'Nome':<30} {'Tipo':<6} {'IPs /24':<40} {'Total':<6}")
        print("-" * 100)
        
        for i, participant in enumerate(participants[:10]):
            ips_display = participant['IPs_24'][:37] + "..." if len(participant['IPs_24']) > 40 else participant['IPs_24']
            print(f"{participant['ASN']:<8} {participant['Nome']:<30} {participant['Tipo']:<6} {ips_display:<40} {participant['Total_IPs_24']:<6}")
        
        print("-" * 100)
        
        # Estatísticas
        with_ips = [p for p in participants if p['IPs_24'] != 'N/A']
        total_ips = sum(int(p['Total_IPs_24']) for p in with_ips)
        
        print(f"\n📈 Estatísticas:")
        print(f"  Total participantes: {len(participants)}")
        print(f"  Com IPs /24: {len(with_ips)}")
        print(f"  Total prefixos /24: {total_ips}")
        
        # Salvar CSV de teste
        success = scraper.save_to_csv(participants, "teste_sao_luis_com_ips.csv")
        if success:
            print(f"\n✅ CSV de teste salvo: teste_sao_luis_com_ips.csv")
        
        return True
    else:
        print("❌ Nenhum participante encontrado")
        return False

if __name__ == "__main__":
    # Configurar logging para ver detalhes
    logging.basicConfig(level=logging.DEBUG)
    
    success = test_sao_luis_only()
    
    if success:
        print("\n✅ Teste concluído com sucesso!")
    else:
        print("\n❌ Teste falhou!")
