#!/usr/bin/env python3
"""
===============================================================================
WEB SCRAPING - IX.br CE e SLZ - PARTICIPANTES COM IPs
===============================================================================
Autor: Engenheiro de Dados
Descrição: Script profissional para extrair informações completas dos 
          participantes do IX.br de Fortaleza (CE) e São Luís (SLZ) e gerar 
          arquivo CSV estruturado com coluna de estado e IPs /24 anunciados.

Este script utiliza técnicas avançadas de web scraping para:
1. Extrair participantes de Fortaleza (CE) e São Luís (SLZ)
2. Mapear localidades para estados brasileiros
3. Classificar corretamente os tipos (ISP, CAP, EDU, etc.)
4. Extrair IPs /24 anunciados por cada ASN usando bgp.he.net
5. Gerar arquivo CSV com encoding UTF-8 e colunas de estado e IPs
6. Remover duplicatas e ordenar por ASN e localidade
===============================================================================
"""

# Importação das bibliotecas necessárias
import requests          # Para requisições HTTP
from bs4 import BeautifulSoup  # Para parsing HTML
import csv              # Para manipulação de arquivos CSV
import re               # Para expressões regulares
import time             # Para controle de tempo e delays
from urllib.parse import urljoin  # Para manipulação de URLs
from typing import List, Dict, Optional, Set  # Para type hints
import logging          # Para registro de eventos

# Configuração do sistema de logging
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class IXCESLZScraper:
    """
    ==============================================================================
    CLASSE PRINCIPAL - IXCESLZScraper
    ==============================================================================
    Classe responsável por extrair dados dos participantes do IX.br de 
    Fortaleza (CE) e São Luís (SLZ) incluindo IPs /24 anunciados por cada ASN.
    
    Métodos principais:
    - extract_prefixes_from_he(): Extrai IPs /24 de um ASN
    - scrape_location(): Extrai participantes de uma localidade
    - scrape_ce_slz(): Orquestra extração das duas localidades
    - save_to_csv(): Salva dados em formato CSV
    ==============================================================================
    """
    
    def __init__(self):
        """
        Construtor da classe IXCESLZScraper
        Inicializa as configurações básicas do scraper
        """
        # URLs base para as localidades específicas
        self.locations = [
            {
                'city': 'Fortaleza',
                'state': 'CE',
                'location_code': 'ce',
                'url': 'https://www.ix.br/particip/ce'
            },
            {
                'city': 'São Luís',
                'state': 'MA',
                'location_code': 'slz',
                'url': 'https://www.ix.br/particip/slz'
            }
        ]
        
        # Cria uma sessão HTTP para reutilizar conexões
        self.session = requests.Session()
        
        # Configura headers para simular um navegador real
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Mapeamento inverso de estado para código (para validação)
        self.state_codes = {
            'CE': 'Ceará',
            'MA': 'Maranhão'
        }
        
        # Cache para prefixos já extraídos (otimização)
        self.prefix_cache = {}
    
    def extract_prefixes_from_he(self, asn: str) -> List[str]:
        """
        Extrai prefixos /24 de um ASN usando bgp.he.net
        
        Args:
            asn: Número do ASN (ex: "1916")
            
        Returns:
            List[str]: Lista de prefixos /24 únicos
        """
        # Verificar cache primeiro
        if asn in self.prefix_cache:
            logger.debug(f"📦 Usando cache para ASN {asn}")
            return self.prefix_cache[asn]
        
        prefixes = set()
        
        try:
            # URL do bgp.he.net para o ASN
            url = f"https://bgp.he.net/AS{asn}"
            
            logger.debug(f"🔍 Extraindo prefixos do ASN {asn} via bgp.he.net...")
            
            # Fazer requisição
            response = requests.get(url, timeout=30, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            })
            
            if response.status_code == 200:
                # Parse do HTML
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Procurar por tabela de prefixos
                tables = soup.find_all('table')
                
                for table in tables:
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
                
                logger.debug(f"✅ Encontrados {len(prefixes)} prefixos /24 para ASN {asn}")
                
            else:
                logger.warning(f"❌ Erro ao acessar ASN {asn}: {response.status_code}")
        
        except Exception as e:
            logger.error(f"❌ Erro ao extrair prefixos do ASN {asn}: {e}")
        
        # Salvar no cache
        result = sorted(list(prefixes))
        self.prefix_cache[asn] = result
        
        return result
    
    def format_prefixes_for_csv(self, prefixes: List[str], max_display: int = 10) -> str:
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
    
    def scrape_location(self, location: Dict[str, str]) -> List[Dict[str, str]]:
        """
        Extrai participantes de uma localidade específica
        
        Args:
            location: Dicionário com informações da localidade
            
        Returns:
            List[Dict]: Lista de participantes da localidade
        """
        participants = []
        
        try:
            city = location['city']
            state = location['state']
            url = location['url']
            
            logger.info(f"🔍 Extraindo participantes de: {city}/{state} ({url})")
            
            # Faz a requisição para a localidade
            response = self.session.get(url, timeout=30)
            
            if response.status_code != 200:
                logger.warning(f"⚠️ Erro ao acessar {city}: {response.status_code}")
                return participants
            
            # Parse do HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extrai o texto completo
            text_content = soup.get_text()
            
            # Verifica se é uma página válida de participantes
            if "Participantes" not in text_content:
                logger.warning(f"⚠️ Página de {city} não contém participantes")
                return participants
            
            # Procura pelo cabeçalho com informações
            slz_match = re.search(r'IX\.br - ([^-]+) - (\d+) Participantes', text_content)
            
            if slz_match:
                city_name = slz_match.group(1).strip()
                total_informed = slz_match.group(2)
                logger.info(f"📊 {city_name}: {total_informed} participantes informados")
                
                # Obtém o conteúdo após o cabeçalho
                start_pos = slz_match.end()
                content_after = text_content[start_pos:start_pos + 20000]
                
                # Padrão regex para extrair participantes
                pattern = r'(\d{4,})([A-Za-z0-9][A-Za-z0-9\s\-\.\&\(\)\.\/]+?)(?:\s+(ISP|CAP|EDU|GOV|FIN|COM|CDN|PRV|JUS|LEG|MIL|ETC))?(?=\s+\d{4,}|\s+[A-Z]{3,}|\s*$)'
                
                matches = re.findall(pattern, content_after)
                logger.info(f"🎯 Encontrados {len(matches)} participantes via regex")
                
                # Mapeamento de tipos
                type_mapping = {
                    'ISP': 'provedor de conexão',
                    'CAP': 'provedor de conteúdo, aplicações ou serviços',
                    'EDU': 'educação',
                    'GOV': 'empresa estatal ou órgão governamental',
                    'FIN': 'mercado financeiro',
                    'COM': 'comércio eletrônico',
                    'CDN': 'CDN',
                    'PRV': 'empresa privada',
                    'JUS': 'poder judiciário',
                    'LEG': 'poder legislativo',
                    'MIL': 'militares',
                    'ETC': 'outros'
                }
                
                # Processa cada participante encontrado
                for asn, name, ptype in matches:
                    # Limpeza do nome
                    name = re.sub(r'\s+', ' ', name.strip())
                    
                    # Validação
                    if not name or name.lower() in ['tipo', 'atm', 'trânsito', 'transporte', 'asn', '']:
                        continue
                    
                    # Determina tipo
                    participant_type = ptype if ptype else 'ETC'
                    type_description = type_mapping.get(ptype, 'outros') if ptype else 'outros'
                    
                    # Extrai IPs /24 para este ASN
                    prefixes = self.extract_prefixes_from_he(asn)
                    prefixes_formatted = self.format_prefixes_for_csv(prefixes)
                    
                    # Adiciona participante com informações completas
                    participants.append({
                        'ASN': asn,
                        'Nome': name,
                        'Tipo': participant_type,
                        'Descrição': type_description,
                        'Cidade': city,
                        'Estado': state,
                        'Localidade_Code': location['location_code'],
                        'IPs_24': prefixes_formatted,
                        'Total_IPs_24': str(len(prefixes))
                    })
                
                # Estratégia 2: Se não encontrou suficientes, tenta via links
                if len(participants) < int(total_informed):
                    logger.warning(f"⚠️ Tentando estratégia alternativa para {city}...")
                    
                    # Encontra links ASN
                    asn_links = soup.find_all('a', string=lambda x: x and x.isdigit() and len(x) >= 4)
                    
                    for link in asn_links:
                        asn = link.get_text().strip()
                        
                        # Verifica se já foi capturado
                        if not any(p['ASN'] == asn for p in participants):
                            # Tenta extrair nome
                            name = ""
                            parent = link.parent
                            if parent:
                                parent_text = parent.get_text()
                                asn_pos = parent_text.find(asn)
                                if asn_pos != -1:
                                    after_asn = parent_text[asn_pos + len(asn):].strip()
                                    name_parts = after_asn.split()[:2]
                                    name = ' '.join(name_parts)
                            
                            # Limpeza
                            name = re.sub(r'[^\w\s\-\.]', '', name)
                            name = re.sub(r'\s+', ' ', name).strip()
                            
                            if name and name.lower() not in ['tipo', 'atm', 'trânsito', 'transporte']:
                                # Extrai IPs /24
                                prefixes = self.extract_prefixes_from_he(asn)
                                prefixes_formatted = self.format_prefixes_for_csv(prefixes)
                                
                                participants.append({
                                    'ASN': asn,
                                    'Nome': name,
                                    'Tipo': 'ETC',
                                    'Descrição': 'outros',
                                    'Cidade': city,
                                    'Estado': state,
                                    'Localidade_Code': location['location_code'],
                                    'IPs_24': prefixes_formatted,
                                    'Total_IPs_24': str(len(prefixes))
                                })
                
                logger.info(f"✅ {city}: {len(participants)} participantes extraídos")
            
            else:
                logger.warning(f"⚠️ Não foi possível encontrar informações de {city}")
            
        except Exception as e:
            logger.error(f"❌ Erro ao extrair {city}: {e}")
        
        return participants
    
    def scrape_ce_slz(self) -> List[Dict[str, str]]:
        """
        Orquestra a extração das localidades CE e SLZ
        
        Returns:
            List[Dict]: Lista completa de todos os participantes
        """
        all_participants = []
        
        try:
            logger.info("🚀 Iniciando extração de Fortaleza (CE) e São Luís (SLZ)...")
            
            # Extrair participantes de cada localidade
            for i, location in enumerate(self.locations, 1):
                logger.info(f"📍 [{i}/{len(self.locations)}] Processando: {location['city']}/{location['state']}")
                
                # Extrai participantes desta localidade
                participants = self.scrape_location(location)
                
                # Adiciona à lista geral
                all_participants.extend(participants)
                
                # Pequeno delay para não sobrecarregar o servidor
                time.sleep(0.5)
                
                # Progresso
                logger.info(f"📊 Progresso: {len(all_participants)} participantes totais até agora")
            
            logger.info(f"🎉 Extração concluída! Total: {len(all_participants)} participantes")
            
        except Exception as e:
            logger.error(f"❌ Erro na extração geral: {e}")
        
        return all_participants
    
    def remove_duplicates(self, participants: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Remove participantes duplicados baseado no ASN
        Mantém o registro com mais informações (prioridade para localidade específica)
        
        Args:
            participants: Lista de participantes
            
        Returns:
            List[Dict]: Lista sem duplicatas
        """
        seen_asns = {}
        unique_participants = []
        
        for participant in participants:
            asn = participant['ASN']
            
            if asn not in seen_asns:
                # Primeira ocorrência
                seen_asns[asn] = participant
                unique_participants.append(participant)
            else:
                # ASN duplicado - verifica se este registro tem mais informações
                existing = seen_asns[asn]
                
                # Prioridade: tem tipo ETC vs tem tipo específico
                if (participant['Tipo'] != 'ETC' and existing['Tipo'] == 'ETC') or \
                   (participant['Nome'] != existing['Nome'] and len(participant['Nome']) > len(existing['Nome'])) or \
                   (participant['IPs_24'] != 'N/A' and existing['IPs_24'] == 'N/A'):
                    # Substitui o registro existente
                    index = unique_participants.index(existing)
                    unique_participants[index] = participant
                    seen_asns[asn] = participant
        
        removed_count = len(participants) - len(unique_participants)
        if removed_count > 0:
            logger.info(f"🗑️ Removidas {removed_count} duplicatas de ASN")
        
        return unique_participants
    
    def save_to_csv(self, participants: List[Dict[str, str]], filename: str = "participantes_ce_slz_com_ips.csv") -> bool:
        """
        Salva a lista completa de participantes em arquivo CSV
        
        Args:
            participants: Lista de participantes
            filename: Nome do arquivo CSV
            
        Returns:
            bool: True se sucesso, False caso contrário
        """
        try:
            if not participants:
                logger.error("❌ Nenhum participante para salvar")
                return False
            
            # Ordena por Estado, Cidade e ASN para melhor organização
            participants.sort(key=lambda x: (x['Estado'], x['Cidade'], int(x['ASN'])))
            
            # Abre o arquivo CSV com encoding UTF-8
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                # Define as colunas do CSV (incluindo IPs)
                fieldnames = ['ASN', 'Nome', 'Tipo', 'Descrição', 'Cidade', 'Estado', 'Localidade_Code', 'IPs_24', 'Total_IPs_24']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                # Escreve o cabeçalho
                writer.writeheader()
                
                # Escreve cada participante
                for participant in participants:
                    writer.writerow(participant)
            
            logger.info(f"💾 Arquivo salvo: {filename} ({len(participants)} participantes)")
            return True
            
        except PermissionError:
            logger.error(f"❌ Sem permissão para escrever em: {filename}")
            return False
        except Exception as e:
            logger.error(f"❌ Erro ao salvar CSV: {e}")
            return False
    
    def run(self) -> bool:
        """
        Método principal de execução do scraper
        
        Returns:
            bool: True se sucesso, False caso contrário
        """
        try:
            logger.info("🌐 IX.br - Web Scraping Fortaleza (CE) e São Luís (SLZ) com IPs /24")
            logger.info("="*80)
            
            # Passo 1: Extrair todos os participantes
            all_participants = self.scrape_ce_slz()
            
            if not all_participants:
                logger.error("❌ Nenhum participante encontrado")
                return False
            
            # Passo 2: Remover duplicatas
            all_participants = self.remove_duplicates(all_participants)
            
            # Passo 3: Salvar em CSV
            success = self.save_to_csv(all_participants)
            if not success:
                return False
            
            # Passo 4: Exibir estatísticas
            self.display_statistics(all_participants)
            
            # Passo 5: Exibir amostra dos dados
            self.display_sample(all_participants)
            
            logger.info("🎉 Processo concluído com sucesso!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro na execução principal: {e}")
            return False
    
    def display_statistics(self, participants: List[Dict[str, str]]) -> None:
        """
        Exibe estatísticas detalhadas dos dados extraídos
        """
        print("\n" + "="*90)
        print("📊 ESTATÍSTICAS COMPLETAS - IX.br Fortaleza (CE) e São Luís (SLZ) com IPs /24")
        print("="*90)
        
        # Estatísticas gerais
        print(f"📈 Total de participantes: {len(participants)}")
        
        # Estatísticas de IPs
        participants_with_ips = [p for p in participants if p['IPs_24'] != 'N/A']
        total_ips = sum(int(p['Total_IPs_24']) for p in participants_with_ips)
        print(f"🌐 Participantes com IPs /24: {len(participants_with_ips)}")
        print(f"📊 Total de prefixos /24 únicos: {total_ips}")
        
        # Estatísticas por estado
        states_count = {}
        for p in participants:
            state = p['Estado']
            states_count[state] = states_count.get(state, 0) + 1
        
        print(f"\n🗺️ PARTICIPANTES POR ESTADO:")
        for state, count in sorted(states_count.items()):
            state_name = self.state_codes.get(state, state)
            print(f"  {state} ({state_name}): {count:4d} participantes")
        
        # Estatísticas por tipo
        types_count = {}
        for p in participants:
            ptype = p['Tipo']
            types_count[ptype] = types_count.get(ptype, 0) + 1
        
        print(f"\n🏷️ PARTICIPANTES POR TIPO:")
        for ptype, count in sorted(types_count.items()):
            print(f"  {ptype}: {count:4d} participantes")
        
        # Estatísticas por cidade
        cities_count = {}
        for p in participants:
            city = p['Cidade']
            cities_count[city] = cities_count.get(city, 0) + 1
        
        print(f"\n🏙️ PARTICIPANTES POR CIDADE:")
        for city, count in sorted(cities_count.items()):
            print(f"  {city}: {count:4d} participantes")
        
        print("="*90)
    
    def display_sample(self, participants: List[Dict[str, str]], limit: int = 20) -> None:
        """
        Exibe uma amostra dos dados extraídos
        """
        print(f"\n📋 AMOSTRA DOS DADOS (primeiros {limit}):")
        print("-" * 140)
        print(f"{'ASN':<8} {'Nome':<30} {'Tipo':<6} {'Estado':<4} {'Cidade':<15} {'IPs /24':<20} {'Total':<6}")
        print("-" * 140)
        
        for i, participant in enumerate(participants[:limit]):
            ips_display = participant['IPs_24'][:18] + "..." if len(participant['IPs_24']) > 20 else participant['IPs_24']
            print(f"{participant['ASN']:<8} {participant['Nome']:<30} {participant['Tipo']:<6} {participant['Estado']:<4} {participant['Cidade']:<15} {ips_display:<20} {participant['Total_IPs_24']:<6}")
        
        if len(participants) > limit:
            print(f"... e mais {len(participants) - limit} participantes")
        
        print("-" * 140)

def main():
    """
    Função principal que inicia o scraper para CE e SLZ
    """
    print("🌐 IX.br Brasil - Web Scraping Fortaleza (CE) e São Luís (SLZ) com IPs /24")
    print("="*80)
    
    # Cria instância do scraper
    scraper = IXCESLZScraper()
    
    # Executa o processo completo
    success = scraper.run()
    
    # Exibe mensagem final
    if success:
        print("\n✅ Processo concluído com sucesso!")
        print("📄 Verifique o arquivo 'participantes_ce_slz_com_ips.csv'")
        print("🌐 O arquivo contém todos os participantes de CE e SLZ com colunas de estado e IPs /24!")
        return 0
    else:
        print("\n❌ Falha no processo. Verifique os logs acima.")
        return 1

# Ponto de entrada do script
if __name__ == "__main__":
    exit(main())
