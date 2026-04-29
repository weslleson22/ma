#!/usr/bin/env python3
"""
===============================================================================
WEB SCRAPING - IX.br TODAS AS LOCALIDADES - PARTICIPANTES
===============================================================================
Autor: Engenheiro de Dados
Descrição: Script profissional para extrair informações completas dos 
          participantes de TODAS as localidades do IX.br e gerar arquivo CSV 
          estruturado com coluna de estado.

Este script utiliza técnicas avançadas de web scraping para:
1. Extrair lista completa de localidades do IX.br
2. Acessar cada localidade e extrair participantes
3. Mapear localidades para estados brasileiros
4. Classificar corretamente os tipos (ISP, CAP, EDU, etc.)
5. Gerar arquivo CSV com encoding UTF-8 e coluna de estado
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

class IXAllLocationsScraper:
    """
    ==============================================================================
    CLASSE PRINCIPAL - IXAllLocationsScraper
    ==============================================================================
    Classe responsável por extrair dados de TODAS as localidades do IX.br.
    
    Métodos principais:
    - extract_locations(): Obtém lista de todas as localidades
    - scrape_location(): Extrai participantes de uma localidade
    - map_city_to_state(): Mapeia cidade para estado
    - scrape_all_locations(): Orquestra extração completa
    - save_to_csv(): Salva dados em formato CSV
    ==============================================================================
    """
    
    def __init__(self):
        """
        Construtor da classe IXAllLocationsScraper
        Inicializa as configurações básicas do scraper
        """
        # URLs base
        self.base_url = "https://www.ix.br"
        self.locations_url = "https://www.ix.br/localidades/atuais"
        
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
        
        # Mapeamento completo de cidades para estados brasileiros
        self.city_to_state_mapping = {
            'Aracaju': 'SE',
            'Belém': 'PA',
            'Belo Horizonte': 'MG',
            'Boa Vista': 'RR',
            'Brasília': 'DF',
            'Cascavel': 'PR',
            'Campina Grande': 'PB',
            'Campinas': 'SP',
            'Campo Grande': 'MS',
            'Caruaru': 'PE',
            'Cuiabá': 'MT',
            'Caxias do Sul': 'RS',
            'Curitiba': 'PR',
            'Feira de Santana': 'BA',
            'Florianópolis': 'SC',
            'Fortaleza': 'CE',
            'Foz do Iguaçu': 'PR',
            'Goiânia': 'GO',
            'João Pessoa': 'PB',
            'Lajeado': 'RS',
            'Londrina': 'PR',
            'Maceió': 'AL',
            'Manaus': 'AM',
            'Maringá': 'PR',
            'Natal': 'RN',
            'Palmas': 'TO',
            'Porto Alegre': 'RS',
            'Porto Velho': 'RO',
            'Ribeirão Preto': 'SP',
            'Recife': 'PE',
            'Rio Branco': 'AC',
            'Rio de Janeiro': 'RJ',
            'Salvador': 'BA',
            'Santa Maria': 'RS',
            'São José do Rio Preto': 'SP',
            'São Luís': 'MA',
            'São Paulo': 'SP',
            'Teresina': 'PI',
            'Vitória': 'ES'
        }
        
        # Mapeamento inverso de estado para código (para validação)
        self.state_codes = {
            'AC': 'Acre', 'AL': 'Alagoas', 'AP': 'Amapá', 'AM': 'Amazonas',
            'BA': 'Bahia', 'CE': 'Ceará', 'DF': 'Distrito Federal', 'ES': 'Espírito Santo',
            'GO': 'Goiás', 'MA': 'Maranhão', 'MT': 'Mato Grosso', 'MS': 'Mato Grosso do Sul',
            'MG': 'Minas Gerais', 'PA': 'Pará', 'PB': 'Paraíba', 'PE': 'Pernambuco',
            'PI': 'Piauí', 'PR': 'Paraná', 'RJ': 'Rio de Janeiro', 'RN': 'Rio Grande do Norte',
            'RS': 'Rio Grande do Sul', 'RO': 'Rondônia', 'RR': 'Roraima', 'SC': 'Santa Catarina',
            'SP': 'São Paulo', 'SE': 'Sergipe', 'TO': 'Tocantins'
        }
    
    def extract_locations(self) -> List[Dict[str, str]]:
        """
        Extrai a lista completa de localidades do IX.br
        
        Returns:
            List[Dict]: Lista de dicionários com informações das localidades
        """
        locations = []
        
        try:
            logger.info("🌐 Acessando página de localidades...")
            
            # Faz a requisição para obter a página de localidades
            response = self.session.get(self.locations_url, timeout=30)
            
            if response.status_code != 200:
                logger.error(f"❌ Erro ao acessar página de localidades: {response.status_code}")
                return locations
            
            # Parse do HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extrai o texto completo da página
            page_text = soup.get_text()
            
            # Procura pelo padrão de lista de cidades
            # As cidades aparecem como texto contínuo na página
            city_pattern = r'(Aracaju|Belém|Belo Horizonte|Boa Vista|Brasília|Cascavel|Campina Grande|Campinas|Campo Grande|Caruaru|Cuiabá|Caxias do Sul|Curitiba|Feira de Santana|Florianópolis|Fortaleza|Foz do Iguaçu|Goiânia|João Pessoa|Lajeado|Londrina|Maceió|Manaus|Maringá|Natal|Palmas|Porto Alegre|Porto Velho|Ribeirão Preto|Recife|Rio Branco|Rio de Janeiro|Salvador|Santa Maria|São José do Rio Preto|São Luís|São Paulo|Teresina|Vitória)'
            
            # Encontra todas as cidades mencionadas
            found_cities = re.findall(city_pattern, page_text)
            
            # Remove duplicatas mantendo a ordem
            unique_cities = []
            seen = set()
            for city in found_cities:
                if city not in seen:
                    seen.add(city)
                    unique_cities.append(city)
            
            logger.info(f"📍 Encontradas {len(unique_cities)} localidades únicas")
            
            # Cria a lista de localidades com mapeamento para estado
            for city in unique_cities:
                state = self.city_to_state_mapping.get(city, 'ND')  # ND = Não Definido
                
                # Gera o código da localidade para URL
                if city == 'São Paulo':
                    location_code = 'sp'
                elif city == 'Rio de Janeiro':
                    location_code = 'rj'
                elif city == 'São Luís':
                    location_code = 'slz'
                else:
                    # Converte nome para formato URL (lowercase, sem acentos, substitui espaços)
                    location_code = city.lower()
                    location_code = re.sub(r'[áàâã]', 'a', location_code)
                    location_code = re.sub(r'[éèê]', 'e', location_code)
                    location_code = re.sub(r'[íìî]', 'i', location_code)
                    location_code = re.sub(r'[óòôõ]', 'o', location_code)
                    location_code = re.sub(r'[úùû]', 'u', location_code)
                    location_code = re.sub(r'[ç]', 'c', location_code)
                    location_code = re.sub(r'[^a-z]', '', location_code)
                
                locations.append({
                    'city': city,
                    'state': state,
                    'location_code': location_code,
                    'url': f"https://www.ix.br/particip/{location_code}"
                })
            
            logger.info(f"✅ Processadas {len(locations)} localidades com mapeamento de estado")
            
        except Exception as e:
            logger.error(f"❌ Erro ao extrair localidades: {e}")
        
        return locations
    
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
                    
                    # Adiciona participante com informações de localidade
                    participants.append({
                        'ASN': asn,
                        'Nome': name,
                        'Tipo': participant_type,
                        'Descrição': type_description,
                        'Cidade': city,
                        'Estado': state,
                        'Localidade_Code': location['location_code']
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
                                participants.append({
                                    'ASN': asn,
                                    'Nome': name,
                                    'Tipo': 'ETC',
                                    'Descrição': 'outros',
                                    'Cidade': city,
                                    'Estado': state,
                                    'Localidade_Code': location['location_code']
                                })
                
                logger.info(f"✅ {city}: {len(participants)} participantes extraídos")
            
            else:
                logger.warning(f"⚠️ Não foi possível encontrar informações de {city}")
            
        except Exception as e:
            logger.error(f"❌ Erro ao extrair {city}: {e}")
        
        return participants
    
    def scrape_all_locations(self) -> List[Dict[str, str]]:
        """
        Orquestra a extração de todas as localidades
        
        Returns:
            List[Dict]: Lista completa de todos os participantes
        """
        all_participants = []
        
        try:
            logger.info("🚀 Iniciando extração de TODAS as localidades do IX.br...")
            
            # Passo 1: Extrair lista de localidades
            locations = self.extract_locations()
            
            if not locations:
                logger.error("❌ Nenhuma localidade encontrada")
                return all_participants
            
            logger.info(f"📍 Processando {len(locations)} localidades...")
            
            # Passo 2: Extrair participantes de cada localidade
            for i, location in enumerate(locations, 1):
                logger.info(f"📍 [{i}/{len(locations)}] Processando: {location['city']}/{location['state']}")
                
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
                   (participant['Nome'] != existing['Nome'] and len(participant['Nome']) > len(existing['Nome'])):
                    # Substitui o registro existente
                    index = unique_participants.index(existing)
                    unique_participants[index] = participant
                    seen_asns[asn] = participant
        
        removed_count = len(participants) - len(unique_participants)
        if removed_count > 0:
            logger.info(f"🗑️ Removidas {removed_count} duplicatas de ASN")
        
        return unique_participants
    
    def save_to_csv(self, participants: List[Dict[str, str]], filename: str = "participantes_ixb_todas_localidades.csv") -> bool:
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
                # Define as colunas do CSV (incluindo Estado)
                fieldnames = ['ASN', 'Nome', 'Tipo', 'Descrição', 'Cidade', 'Estado', 'Localidade_Code']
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
            logger.info("🌐 IX.br - Web Scraping de TODAS as Localidades")
            logger.info("="*60)
            
            # Passo 1: Extrair todos os participantes
            all_participants = self.scrape_all_locations()
            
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
        print("\n" + "="*80)
        print("📊 ESTATÍSTICAS COMPLETAS - IX.br TODAS AS LOCALIDADES")
        print("="*80)
        
        # Estatísticas gerais
        print(f"📈 Total de participantes: {len(participants)}")
        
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
        
        # Estatísticas por cidade (top 10)
        cities_count = {}
        for p in participants:
            city = p['Cidade']
            cities_count[city] = cities_count.get(city, 0) + 1
        
        print(f"\n🏙️ TOP 10 CIDADES:")
        for city, count in sorted(cities_count.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"  {city}: {count:4d} participantes")
        
        print("="*80)
    
    def display_sample(self, participants: List[Dict[str, str]], limit: int = 20) -> None:
        """
        Exibe uma amostra dos dados extraídos
        """
        print(f"\n📋 AMOSTRA DOS DADOS (primeiros {limit}):")
        print("-" * 120)
        print(f"{'ASN':<8} {'Nome':<35} {'Tipo':<6} {'Estado':<4} {'Cidade':<20}")
        print("-" * 120)
        
        for i, participant in enumerate(participants[:limit]):
            print(f"{participant['ASN']:<8} {participant['Nome']:<35} {participant['Tipo']:<6} {participant['Estado']:<4} {participant['Cidade']:<20}")
        
        if len(participants) > limit:
            print(f"... e mais {len(participants) - limit} participantes")
        
        print("-" * 120)

def main():
    """
    Função principal que inicia o scraper completo
    """
    print("🌐 IX.br Brasil - Web Scraping Completo de Todas as Localidades")
    print("="*70)
    
    # Cria instância do scraper
    scraper = IXAllLocationsScraper()
    
    # Executa o processo completo
    success = scraper.run()
    
    # Exibe mensagem final
    if success:
        print("\n✅ Processo concluído com sucesso!")
        print("📄 Verifique o arquivo 'participantes_ixb_todas_localidades.csv'")
        print("📊 O arquivo contém todos os participantes com coluna de estado!")
        return 0
    else:
        print("\n❌ Falha no processo. Verifique os logs acima.")
        return 1

# Ponto de entrada do script
if __name__ == "__main__":
    exit(main())
