# IX.br São Luís - Web Scraping de Participantes

## Descrição
Script Python para extrair informações dos participantes do IX.br São Luís (SLZ) e gerar um arquivo CSV com os dados.

## Estrutura do Projeto
```
asn/
├── scrape_ix_slz.py          # Script principal de web scraping
├── participantes_ixc_slz.csv # Arquivo CSV gerado com os participantes
├── requirements.txt          # Dependências Python
├── README.md                 # Este arquivo
├── debug_page.py            # Script de análise HTML (debug)
└── analyze_html.py          # Script de análise detalhada
```

## Instalação

### Pré-requisitos
- Python 3.7 ou superior
- pip (gerenciador de pacotes Python)

### Instalar dependências
```bash
pip install -r requirements.txt
```

Ou instalar manualmente:
```bash
pip install requests beautifulsoup4 lxml
```

## Como Executar

### 1. Executar o script principal
```bash
python scrape_ix_slz.py
```

### 2. Verificar o resultado
O script irá gerar o arquivo `participantes_ixc_slz.csv` no mesmo diretório.

## Estrutura do Arquivo CSV

O arquivo gerado contém três colunas:

| Coluna | Descrição |
|--------|-----------|
| ASN    | Número do Sistema Autônomo |
| Nome   | Nome da empresa participante |
| Tipo   | Tipo de participante (ISP, CAP, EDU, etc.) |

### Exemplo de saída
```csv
ASN,Nome,Tipo
1916,RNP,Participante
14026,Simet,Participante
28604,Globo,Participante
28652,Maxx,Participante
```

## Funcionalidades

### ✅ Recursos Implementados
- **Extração de dados**: Coleta ASN, Nome e Tipo dos participantes
- **Tratamento de erros**: Validação de resposta HTTP e tratamento de exceções
- **Limpeza de dados**: Remoção de espaços extras e caracteres desnecessários
- **Deduplicação**: Remove participantes duplicados baseado no ASN
- **Ordenação**: Organiza os participantes por ASN em ordem crescente
- **Logging**: Registro detalhado do processo de extração
- **Encoding UTF-8**: Garante suporte completo para caracteres especiais

### 🔧 Características Técnicas
- **User-Agent personalizado**: Simula navegação real
- **Timeout configurado**: 30 segundos para requisições
- **Validação de conteúdo**: Verifica se a página respondeu corretamente
- **Fallback strategies**: Múltiplas abordagens de parsing se uma falhar

## Estatísticas da Extração

- **Total de participantes extraídos**: 57
- **Fonte**: https://www.ix.br/particip/slz
- **Data da extração**: 29/04/2026
- **Encoding**: UTF-8

## Estrutura do Código

### Classes Principais

#### `IXScraper`
Classe principal que encapsula toda a lógica de scraping:

- `fetch_page()`: Obtém e valida o conteúdo da página
- `extract_participants()`: Extrai informações dos participantes
- `remove_duplicates()`: Remove entradas duplicadas
- `save_to_csv()`: Salva dados em formato CSV
- `run()`: Método principal de execução

### Tratamento de Erros

O script implementa múltiplas camadas de validação:

1. **Validação HTTP**: Verifica status code e content-type
2. **Validação de conteúdo**: Confirma que a página contém dados válidos
3. **Validação de extração**: Verifica se participantes foram encontrados
4. **Tratamento de exceções**: Captura e loga erros de rede e parsing

## Desenvolvimento

### Scripts Auxiliares

- `debug_page.py`: Análise básica da estrutura HTML
- `analyze_html.py`: Análise detalhada para identificar padrões

### Customização

Para adaptar o script para outras localidades do IX.br:

1. Alterar a URL em `target_url`
2. Ajustar o padrão de regex se necessário
3. Modificar filtros de validação conforme necessário

## Boas Práticas Implementadas

- **Código limpo e comentado**: Documentação completa do código
- **Type hints**: Anotações de tipo para melhor legibilidade
- **Logging estruturado**: Registro detalhado do processo
- **Modularidade**: Separação clara de responsabilidades
- **Tratamento robusto de erros**: Múltiplas camadas de validação

## Licença

Este projeto foi desenvolvido para fins educacionais e de pesquisa, em conformidade com os termos de uso do site IX.br para acesso a informações públicas.

## Contato

Desenvolvido por Engenheiro de Dados especialista em web scraping.
