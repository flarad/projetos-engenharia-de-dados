# Script de Extração de Dados do PostgreSQL

Este script extrai dados do PostgreSQL local e gera artefatos de ingestão para a camada **bronze** do pipeline medalhão no GCP.

## Objetivo no Processo

A extração local agora representa a etapa inicial do fluxo:

1. **Fonte PostgreSQL local**
2. **Extração full por tabela**
3. **Geração de artefatos bronze versionados por execução**
4. **Publicação posterior em GCS / ingestão em BigQuery**
5. **Transformações futuras para silver/gold**

## Pré-requisitos

1. **Docker Desktop** rodando com o container PostgreSQL ativo
2. **Python 3.8+** instalado
3. **Banco de dados** criado e populado (conforme `README-DATABASE.md`)
4. Dependências Python instaladas em `gcp/scripts/requirements.txt`

## Instalação das Dependências

No diretório `gcp/scripts/`, execute:

```powershell
pip install -r requirements.txt
```

Ou instale manualmente:

```powershell
pip install psycopg2-binary pandas
```

## Tabelas Extraídas do PostgreSQL

A base atualmente contém as seguintes tabelas no schema `public`:

### 1. clientes
- **50 registros**
- Colunas:
  - id
  - nome
  - cpf
  - email
  - cidade
  - estado
  - data_nasc
  - criado_em

### 2. transacoes
- **200 registros**
- Colunas:
  - id
  - cliente_id
  - valor
  - categoria
  - status
  - descricao
  - realizada_em

### 3. leituras_iot
- **500 registros**
- Colunas:
  - id
  - sensor_id
  - tipo
  - valor
  - unidade
  - lida_em

## Como Usar

### 1. Certifique-se de que o PostgreSQL está rodando

```powershell
docker ps
```

Você deve ver o container `postgres-dados-sinteticos` na lista.

### 2. Execute o script de extração

No diretório `gcp/scripts/`, execute:

```powershell
python extract_postgres_data.py
```

### 3. Verifique os artefatos gerados

O script criará uma pasta por execução dentro de `extracted_data/`, usando um `run_id` em UTC.

Exemplo:

```text
extracted_data/
└── 20260422T203300Z/
    ├── database_statistics.json
    ├── extraction_manifest.json
    ├── clientes/
    │   ├── clientes.csv
    │   ├── clientes.json
    │   └── metadata.json
    ├── transacoes/
    │   ├── transacoes.csv
    │   ├── transacoes.json
    │   └── metadata.json
    └── leituras_iot/
        ├── leituras_iot.csv
        ├── leituras_iot.json
        └── metadata.json
```

## Artefatos Gerados

### 1. Arquivos de dados por tabela
- **CSV**: dados tabulares para ingestão simples
- **JSON**: dados em formato de registros para interoperabilidade

### 2. Metadados por tabela (`metadata.json`)
Cada tabela extraída gera um arquivo com:
- nome da tabela
- banco/schema de origem
- camada de destino (`bronze`)
- modo de ingestão (`full_extract`)
- `run_id`
- timestamp UTC da extração
- estatísticas da tabela
- arquivos exportados
- quantidade de registros

### 3. Manifesto da execução (`extraction_manifest.json`)
Resumo consolidado da execução:
- `run_id`
- banco e schema de origem
- formatos gerados
- lista de tabelas extraídas
- total de tabelas
- total de registros

### 4. Estatísticas gerais (`database_statistics.json`)
Lista de colunas e quantidade de registros por tabela.

## Configuração

O script aceita configuração por variáveis de ambiente.

### Conexão PostgreSQL
```powershell
$env:POSTGRES_HOST="localhost"
$env:POSTGRES_PORT="5432"
$env:POSTGRES_DB="dados_sinteticos"
$env:POSTGRES_USER="postgres"
$env:POSTGRES_PASSWORD="postgres"
```

### Saída da extração
```powershell
$env:EXTRACT_OUTPUT_DIR="extracted_data"
$env:EXTRACT_FORMATS="csv,json"
```

### Formatos suportados
- `csv`
- `json`

## Saída do Script

O script exibe:

1. **Run ID** da execução
2. **Diretório de saída** da execução
3. **Formatos habilitados**
4. **Conexão** com o banco
5. **Tabelas encontradas**
6. **Estatísticas por tabela**
7. **Exportação por tabela**
8. **Resumo final da execução**

### Exemplo de Saída

```text
============================================================
EXTRAÇÃO DE DADOS DO POSTGRESQL PARA BRONZE
============================================================
Run ID: 20260422T203300Z
Diretório base de saída: extracted_data/20260422T203300Z
Formatos habilitados: csv, json

✓ Diretório 'extracted_data' criado
✓ Diretório 'extracted_data/20260422T203300Z' criado

✓ Conectado ao banco de dados PostgreSQL

✓ Tabelas encontradas: clientes, leituras_iot, transacoes

ESTATÍSTICAS DAS TABELAS:
------------------------------------------------------------
  clientes: 50 registros, 8 colunas
✓ Tabela 'clientes': 50 registros exportados em csv, json

  leituras_iot: 500 registros, 6 colunas
✓ Tabela 'leituras_iot': 500 registros exportados em csv, json

  transacoes: 200 registros, 7 colunas
✓ Tabela 'transacoes': 200 registros exportados em csv, json

ARTEFATOS GERADOS:
------------------------------------------------------------
✓ Estatísticas salvas em extracted_data/20260422T203300Z/database_statistics.json
✓ Manifesto salvo em extracted_data/20260422T203300Z/extraction_manifest.json

============================================================
EXTRAÇÃO CONCLUÍDA!
Total de tabelas extraídas: 3
Total de registros extraídos: 750
Artefatos salvos em: extracted_data/20260422T203300Z
============================================================

✓ Conexão com o banco de dados fechada
```

## Alinhamento com o Pipeline GCP

Esses artefatos podem ser usados como base para:

1. **Bronze / GCS**
   - upload da pasta da execução para um bucket bronze
   - particionamento por `run_id` ou data de extração

2. **Bronze / BigQuery**
   - criação de tabelas raw correspondentes:
     - `clientes_raw`
     - `transacoes_raw`
     - `leituras_iot_raw`

3. **Silver**
   - padronização de tipos
   - tratamento de nulos
   - validações de qualidade
   - enriquecimento e joins

4. **Gold**
   - métricas de transações por cliente/categoria/status
   - agregações temporais
   - análises de sensores IoT

## Próximos Passos Recomendados

Após extrair os dados:

1. **Publicar no GCS**
   ```powershell
   gsutil -m cp -r extracted_data/20260422T203300Z gs://seu-bucket-bronze/postgres/
   ```

2. **Ingerir no BigQuery**
   - usar load jobs por tabela
   - manter manifesto como trilha de auditoria

3. **Construir transformações silver/gold**
   - `clientes` + `transacoes` para visão analítica de clientes
   - `leituras_iot` para séries temporais e alertas

4. **Automatizar orquestração**
   - Scheduler / Workflows / Cloud Functions

## Troubleshooting

### Erro: "ModuleNotFoundError: No module named 'psycopg2'"
```powershell
pip install psycopg2-binary
```

### Erro: "ModuleNotFoundError: No module named 'pandas'"
```powershell
pip install pandas
```

### Erro: "could not connect to server"
- Verifique se o Docker Desktop está rodando
- Verifique se o container PostgreSQL está ativo: `docker ps`
- Inicie o container: `docker-compose up -d`

### Erro: "FATAL: password authentication failed"
- Verifique as credenciais nas variáveis de ambiente
- Verifique as variáveis configuradas no `docker-compose.yml`

### Erro: formato inválido em `EXTRACT_FORMATS`
Use apenas:
- `csv`
- `json`

Exemplo:
```powershell
$env:EXTRACT_FORMATS="csv,json"
```

## Licença

Este script faz parte do projeto Pipeline de Dados GCP - Arquitetura Medalhão.