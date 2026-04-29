# 🌐 IX.br Web Scraping - Participantes com IPs /24

## 📋 Sumário

Este projeto realiza web scraping do IX.br para extrair informações completas dos participantes, incluindo os prefixos /24 anunciados por cada ASN.

---

## 🎯 PARTE 1 - Objetivo do Projeto

### 📖 Descrição Geral
O projeto tem como objetivo extrair dados estruturados dos participantes do IX.br (Internet Exchange Brazil) das localidades de **Fortaleza (CE)** e **São Luís (SLZ)**, enriquecendo as informações com os blocos de IPs /24 que cada ASN anuncia na internet.

### 🎯 Objetivos Específicos
- ✅ Extrair lista completa de participantes (ASN, Nome, Tipo)
- ✅ Obter informações de localidade (Cidade, Estado)
- ✅ Enriquecer dados com IPs /24 anunciados por cada ASN
- ✅ Gerar arquivos CSV estruturados com encoding UTF-8
- ✅ Exibir dados em tempo real durante a extração
- ✅ Salvar incrementalmente para evitar perda de dados

---

## 🛠️ PARTE 2 - Tecnologias e Ferramentas

### 📦 Bibliotecas Python
```python
requests          # Requisções HTTP para acessar páginas web
beautifulsoup4    # Parsing HTML para extrair dados estruturados
csv              # Manipulação de arquivos CSV
re               # Expressões regulares para extração de padrões
time             # Controle de tempo e delays entre requisições
logging          # Sistema de logs para monitoramento
```

### 🌐 Fontes de Dados
- **IX.br**: `https://www.ix.br/particip/ce` e `https://www.ix.br/particip/slz`
- **bgp.he.net**: `https://bgp.he.net/AS{ASN}` para extração de prefixos /24

### 🔧 Arquitetura
- **Classe Principal**: `IXCESLZWithIPsScraper`
- **Cache Inteligente**: Evita requisições duplicadas para mesmo ASN
- **Extração Incremental**: Salva dados em tempo real
- **Tratamento de Erros**: Robustez contra falhas de rede

---

## 📁 PARTE 3 - Estrutura do Projeto

### 📂 Organização dos Arquivos
```
asn/
├── extrair_todas_localidades_com_ips.py    # Script principal (CE e SLZ)
├── extrair_ce_slz_com_ips.py              # Script específico para CE e SLZ
├── extrair_prefixos_ips.py                # Módulo de extração de IPs
├── testar_fontes_bgp.py                   # Teste de fontes BGP
├── requirements.txt                       # Dependências Python
├── README_PROJETO.md                      # Este arquivo
└── participantes_*.csv                    # Arquivos gerados
```

### 📊 Estrutura dos Dados
```csv
ASN,Nome,Tipo,Descrição,Cidade,Estado,Localidade_Code,IPs_24,Total_IPs_24
1916,RNP,EDU,educação,São Luís,MA,slz,"132.255.96.0/24; 132.255.98.0/24...",634
28652,Maxx,ISP,provedor de conexão,São Luís,MA,slz,"143.255.48.0/24; 143.255.50.0/24...",28
```

### 🔍 Campos do CSV
- **ASN**: Número de Sistema Autônomo
- **Nome**: Nome do participante
- **Tipo**: Categoria (ISP, EDU, CAP, etc.)
- **Descrição**: Descrição detalhada do tipo
- **Cidade**: Cidade do participante
- **Estado**: Sigla do estado brasileiro
- **Localidade_Code**: Código da localidade IX.br
- **IPs_24**: Prefixos /24 anunciados pelo ASN
- **Total_IPs_24**: Quantidade total de prefixos /24

---

## 🚀 PARTE 4 - Como Executar

### 📋 Pré-requisitos
1. **Python 3.7+** instalado
2. **Bibliotecas** instaladas via pip
3. **Conexão internet** estável

### 🔧 Instalação das Dependências
```bash
pip install -r requirements.txt
```

### 🎮 Comandos de Execução

#### Opção 1: Script Principal (Recomendado)
```bash
python extrair_todas_localidades_com_ips.py
```

#### Opção 2: Script Específico
```bash
python extrair_ce_slz_com_ips.py
```

#### Opção 3: Teste de Fontes BGP
```bash
python testar_fontes_bgp.py
```

### 📊 Saída Esperada

#### 🖥️ Exibição em Tempo Real
```
📋 PARTICIPANTES DE FORTALEZA (CE):
----------------------------------------------------------------------------------------------------
ASN      Nome                                Tipo   IPs /24                        Total  
----------------------------------------------------------------------------------------------------
1916     RNP                                 EDU    132.255.96.0/24; 132.255.98... 634    
28652    Maxx                                ISP    143.255.48.0/24; 143.255.50... 28     
263528   LIG16                               ISP    170.254.4.0/24; 170.254.5.0... 7      
```

#### 📄 Arquivos Gerados
- `participantes_fortaleza_com_ips.csv` - Dados de Fortaleza
- `participantes_sao_luis_com_ips.csv` - Dados de São Luís
- `participantes_ce_slz_com_ips.csv` - Arquivo consolidado final

---

## 📈 PARTE 5 - Resultados e Estatísticas

### 📊 Métricas de Extração
- **Localidades Processadas**: 2 (Fortaleza/CE e São Luís/MA)
- **Participantes por Localidade**: 
  - Fortaleza: ~900 participantes
  - São Luís: ~68 participantes
- **Tipos de Participantes**: ISP, EDU, CAP, GOV, FIN, COM, CDN, etc.

### 🌐 Estatísticas de IPs
- **Média de IPs /24 por ASN**: Variável (alguns com 1, outros com 600+)
- **Conversão Automática**: Prefixos de outros tamanhos convertidos para /24
- **Cache Inteligente**: Reduz tempo de processamento para ASNs repetidos

### 📋 Exemplo de Resultados
```
📈 Total de participantes: 968
🌐 Participantes com IPs /24: 892
📊 Total de prefixos /24 únicos: 15,432

🗺️ PARTICIPANTES POR ESTADO:
  CE (Ceará):  900 participantes
  MA (Maranhão): 68 participantes

🏷️ PARTICIPANTES POR TIPO:
  ISP: 450 participantes
  EDU: 89 participantes
  CAP: 156 participantes
  ETC: 273 participantes
```

### ⚡ Performance
- **Tempo de Processamento**: ~2-5 minutos (dependendo da conexão)
- **Rate Limiting**: 0.5s delay entre requisições para não sobrecarregar servidores
- **Processamento Paralelo**: Extração de IPs simultânea à extração de participantes

---

## 🔧 Configurações Avançadas

### ⚙️ Personalização
- **Localidades**: Modifique `extract_locations()` para adicionar/remover cidades
- **Timeout**: Ajuste `timeout=30` para conexões lentas
- **Rate Limiting**: Modifique `time.sleep(0.5)` para controle de requisições

### 🐛 Solução de Problemas
- **Conexão Interrompida**: Dados são salvos incrementalmente
- **ASN sem IPs**: Exibe "N/A" na coluna IPs_24
- **Timeout**: Aumenta valor de timeout em requisições

---

## 📝 Licença e Contribuições

### 📄 Licença
Este projeto é para fins educacionais e de pesquisa.

### 🤝 Contribuições
Sugestões e melhorias são bem-vindas!

---

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique os logs no terminal
2. Confirme conexão com internet
3. Verifique se as dependências estão instaladas

---

**🎉 Projeto desenvolvido com Python, BeautifulSoup e muito café! ☕**
