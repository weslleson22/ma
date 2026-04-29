#!/usr/bin/env python3
"""
===============================================================================
WEB SCRAPING - IX.br São Luís (SLZ) - PARTICIPANTES
===============================================================================
Autor: Engenheiro de Dados
Descrição: Script profissional para extrair informações completas dos 
          participantes do IX.br São Luís e gerar arquivo CSV estruturado.

Este script utiliza técnicas avançadas de web scraping para:
1. Acessar a página oficial do IX.br São Luís
2. Extrair todos os participantes (ASN, Nome, Tipo)
3. Classificar corretamente os tipos (ISP, CAP, EDU, etc.)
4. Gerar arquivo CSV com encoding UTF-8
5. Remover duplicatas e ordenar por ASN
===============================================================================
"""

# Importação das bibliotecas necessárias
import requests          # Para requisições HTTP
from bs4 import BeautifulSoup  # Para parsing HTML
import csv              # Para manipulação de arquivos CSV
import re               # Para expressões regulares
import time             # Para controle de tempo
from urllib.parse import urljoin  # Para manipulação de URLs
from typing import List, Dict, Optional  # Para type hints
import logging          # Para registro de eventos

# Configuração do sistema de logging
# Isso nos permite acompanhar todo o processo de extração
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class IXScraper:
    """
    ==============================================================================
    CLASSE PRINCIPAL - IXScraper
    ==============================================================================
    Classe responsável por toda a lógica de extração de dados do IX.br.
    
    Métodos principais:
    - fetch_page(): Obtém e valida o conteúdo da página
    - extract_participants(): Extrai informações dos participantes
    - remove_duplicates(): Remove entradas duplicadas
    - save_to_csv(): Salva dados em formato CSV
    - run(): Método principal de execução
    ==============================================================================
    """
    
    def __init__(self):
        """
        Construtor da classe IXScraper
        Inicializa as configurações básicas do scraper
        """
        # URL base do site IX.br
        self.base_url = "https://www.ix.br"
        
        # URL específica da página de participantes de São Luís
        self.target_url = "https://www.ix.br/particip/slz"
        
        # Cria uma sessão HTTP para reutilizar conexões
        self.session = requests.Session()
        
        # Configura headers para simular um navegador real
        # Isso evita bloqueios e garante acesso ao conteúdo
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
    
    def validate_response(self, response: requests.Response) -> bool:
        """
        Valida se a resposta HTTP contém dados válidos
        
        Args:
            response: Objeto de resposta HTTP
            
        Returns:
            bool: True se a resposta for válida, False caso contrário
        """
        # Verifica se o status code é 200 (OK)
        if response.status_code != 200:
            logger.error(f"HTTP {response.status_code}: {response.reason}")
            return False
        
        # Verifica se o content-type é HTML
        content_type = response.headers.get('content-type', '').lower()
        if 'text/html' not in content_type:
            logger.error(f"Content-type inválido: {content_type}")
            return False
        
        # Verifica se o conteúdo tem tamanho mínimo razoável
        if len(response.text) < 1000:
            logger.error("Resposta muito curta - possível página de erro")
            return False
        
        # Verifica se contém a palavra "Participantes"
        if "Participantes" not in response.text:
            logger.error("Página não contém lista de participantes")
            return False
        
        return True
    
    def fetch_page(self) -> Optional[BeautifulSoup]:
        """
        Obtém e faz o parsing da página web
        
        Returns:
            BeautifulSoup: Objeto parseado ou None em caso de erro
        """
        try:
            logger.info(f"🌐 Acessando página: {self.target_url}")
            
            # Faz a requisição HTTP com timeout de 30 segundos
            response = self.session.get(self.target_url, timeout=30)
            
            # Valida a resposta
            if not self.validate_response(response):
                logger.error("❌ Resposta inválida")
                return None
            
            # Faz o parsing do HTML usando BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')
            
            logger.info("✅ Página obtida e processada com sucesso")
            return soup
            
        except requests.exceptions.Timeout:
            logger.error("⏰ Timeout na requisição")
            return None
        except requests.exceptions.ConnectionError:
            logger.error("🔌 Erro de conexão")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"🚫 Erro na requisição: {e}")
            return None
        except Exception as e:
            logger.error(f"❌ Erro inesperado: {e}")
            return None
    
    def extract_participants(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """
        Extrai informações dos participantes do HTML parseado
        
        Esta função implementa múltiplas estratégias para garantir que
        todos os participantes sejam extraídos corretamente.
        
        Args:
            soup: Objeto BeautifulSoup com o HTML parseado
            
        Returns:
            List[Dict]: Lista de dicionários com informações dos participantes
        """
        participants = []
        
        try:
            logger.info("🔍 Iniciando extração de participantes...")
            
            # Estratégia 1: Parsing direto do texto (mais confiável)
            text_content = soup.get_text()
            
            # Encontra a seção específica de São Luís
            slz_match = re.search(r'IX\.br - São Luís - (\d+) Participantes', text_content)
            
            if slz_match:
                total_informed = slz_match.group(1)
                logger.info(f"📊 Página informa: {total_informed} participantes")
                
                # Obtém o conteúdo após o cabeçalho
                start_pos = slz_match.end()
                content_after = text_content[start_pos:start_pos + 20000]  # Área maior para capturar tudo
                
                # Padrão regex melhorado para capturar todos os participantes
                # Formato: ASN Nome Tipo (onde Tipo é opcional)
                pattern = r'(\d{4,})([A-Za-z0-9][A-Za-z0-9\s\-\.\&\(\)\.\/]+?)(?:\s+(ISP|CAP|EDU|GOV|FIN|COM|CDN|PRV|JUS|LEG|MIL|ETC))?(?=\s+\d{4,}|\s+[A-Z]{3,}|\s*$)'
                
                matches = re.findall(pattern, content_after)
                logger.info(f"🎯 Padrão regex encontrou: {len(matches)} participantes")
                
                # Mapeamento completo dos tipos para descrições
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
                
                # Processa cada match encontrado
                for asn, name, ptype in matches:
                    # Limpeza do nome: remove espaços extras e normaliza
                    name = re.sub(r'\s+', ' ', name.strip())
                    
                    # Validação para ignorar entradas inválidas
                    if not name or name.lower() in ['tipo', 'atm', 'trânsito', 'transporte', 'asn', '']:
                        continue
                    
                    # Determina o tipo (padrão ETC se não encontrado)
                    participant_type = ptype if ptype else 'ETC'
                    type_description = type_mapping.get(ptype, 'outros') if ptype else 'outros'
                    
                    # Adiciona à lista de participantes
                    participants.append({
                        'ASN': asn,
                        'Nome': name,
                        'Tipo': participant_type,
                        'Descrição': type_description
                    })
                
                # Estratégia 2: Se não encontrou suficientes, tenta via links
                if len(participants) < int(total_informed):
                    logger.warning(f"⚠️  Estratégia 1 encontrou apenas {len(participants)}, tentando estratégia 2...")
                    
                    # Encontra todos os links com números ASN
                    asn_links = soup.find_all('a', string=lambda x: x and x.isdigit() and len(x) >= 4)
                    
                    for link in asn_links:
                        asn = link.get_text().strip()
                        
                        # Verifica se este ASN já foi capturado
                        if not any(p['ASN'] == asn for p in participants):
                            # Tenta extrair nome do contexto
                            name = ""
                            parent = link.parent
                            if parent:
                                parent_text = parent.get_text()
                                # Extrai nome após o ASN
                                asn_pos = parent_text.find(asn)
                                if asn_pos != -1:
                                    after_asn = parent_text[asn_pos + len(asn):].strip()
                                    name_parts = after_asn.split()[:2]  # Pega até 2 palavras
                                    name = ' '.join(name_parts)
                            
                            # Limpeza do nome
                            name = re.sub(r'[^\w\s\-\.]', '', name)
                            name = re.sub(r'\s+', ' ', name).strip()
                            
                            if name and name.lower() not in ['tipo', 'atm', 'trânsito', 'transporte']:
                                participants.append({
                                    'ASN': asn,
                                    'Nome': name,
                                    'Tipo': 'ETC',
                                    'Descrição': 'outros'
                                })
                
                logger.info(f"✅ Total extraído: {len(participants)} participantes")
                
                # Verificação final
                if len(participants) < int(total_informed):
                    logger.warning(f"⚠️  Ainda faltam {int(total_informed) - len(participants)} participantes")
                else:
                    logger.info("🎉 Todos os participantes foram extraídos!")
            
            else:
                logger.error("❌ Não foi possível encontrar a seção de São Luís")
            
        except Exception as e:
            logger.error(f"❌ Erro na extração: {e}")
        
        return participants
    
    def remove_duplicates(self, participants: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Remove participantes duplicados baseado no ASN
        
        Args:
            participants: Lista de participantes
            
        Returns:
            List[Dict]: Lista sem duplicatas
        """
        seen_asns = set()
        unique_participants = []
        
        for participant in participants:
            if participant['ASN'] not in seen_asns:
                seen_asns.add(participant['ASN'])
                unique_participants.append(participant)
        
        removed_count = len(participants) - len(unique_participants)
        if removed_count > 0:
            logger.info(f"🗑️  Removidas {removed_count} duplicatas")
        
        return unique_participants
    
    def save_to_csv(self, participants: List[Dict[str, str]], filename: str = "participantes_ixc_slz.csv") -> bool:
        """
        Salva a lista de participantes em arquivo CSV
        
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
            
            # Ordena por ASN para melhor organização
            participants.sort(key=lambda x: int(x['ASN']))
            
            # Abre o arquivo CSV com encoding UTF-8
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                # Define as colunas do CSV
                fieldnames = ['ASN', 'Nome', 'Tipo', 'Descrição']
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
        
        Orquestra todo o processo de extração:
        1. Obtém a página
        2. Extrai participantes
        3. Remove duplicatas
        4. Salva em CSV
        5. Exibe resultados
        
        Returns:
            bool: True se sucesso, False caso contrário
        """
        try:
            logger.info("🚀 Iniciando processo de scraping...")
            
            # Passo 1: Obter a página
            soup = self.fetch_page()
            if not soup:
                logger.error("❌ Falha ao obter a página")
                return False
            
            # Passo 2: Extrair participantes
            participants = self.extract_participants(soup)
            if not participants:
                logger.error("❌ Nenhum participante encontrado")
                return False
            
            # Passo 3: Remover duplicatas
            participants = self.remove_duplicates(participants)
            
            # Passo 4: Salvar em CSV
            success = self.save_to_csv(participants)
            if not success:
                logger.error("❌ Falha ao salvar CSV")
                return False
            
            # Passo 5: Exibir resultados completos
            logger.info("🎉 Scraping concluído com sucesso!")
            logger.info(f"📊 Total de participantes extraídos: {len(participants)}")
            
            # Exibe TODOS os participantes (não apenas amostra)
            print("\n" + "="*80)
            print("📋 LISTA COMPLETA DE PARTICIPANTES - IX.br São Luís")
            print("="*80)
            
            for i, participant in enumerate(participants, 1):
                print(f"{i:3d}. ASN: {participant['ASN']:8s} | Nome: {participant['Nome']:<35s} | Tipo: {participant['Tipo']} ({participant['Descrição']})")
            
            print("="*80)
            print(f"📁 Arquivo gerado: participantes_ixc_slz.csv")
            print(f"📊 Total: {len(participants)} participantes")
            print("="*80)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro na execução principal: {e}")
            return False

def main():
    """
    Função principal que inicia o scraper
    """
    print("🌐 IX.br São Luís - Web Scraping de Participantes")
    print("="*50)
    
    # Cria instância do scraper
    scraper = IXScraper()
    
    # Executa o processo
    success = scraper.run()
    
    # Exibe mensagem final
    if success:
        print("\n✅ Processo concluído com sucesso!")
        print("📄 Verifique o arquivo 'participantes_ixc_slz.csv'")
        return 0
    else:
        print("\n❌ Falha no processo. Verifique os logs acima.")
        return 1

# Ponto de entrada do script
if __name__ == "__main__":
    exit(main())
