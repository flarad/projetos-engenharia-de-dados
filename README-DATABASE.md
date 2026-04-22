# Banco de Dados Local - Dados Sintéticos

Este banco PostgreSQL local é a **fonte de origem** da etapa de extração inicial do pipeline de dados. A partir dele, o script `gcp/scripts/extract_postgres_data.py` gera artefatos para a camada **bronze**.

## Papel no Processo

Fluxo atual do processo:

1. **PostgreSQL local**
2. **Carga sintética via SQL**
3. **Extração full por tabela**
4. **Geração de artefatos versionados por execução**
5. **Publicação futura em GCS / ingestão BigQuery / transformação silver-gold**

## Pré-requisitos

- Docker Desktop instalado e em execução
- Docker Compose

## Instruções

### 1. Iniciar o Docker Desktop

Antes de executar os comandos abaixo, certifique-se de que o **Docker Desktop está em execução**.

No Windows:
- Abra o Docker Desktop através do menu Iniciar
- Aguarde até que o ícone do Docker na bandeja do sistema fique verde

### 2. Iniciar o Banco de Dados PostgreSQL

Execute o seguinte comando no terminal (PowerShell ou CMD) no diretório do projeto:

```powershell
docker-compose up -d
```

Este comando irá:
- Baixar a imagem do PostgreSQL 15 Alpine (se ainda não estiver baixada)
- Criar um container chamado `postgres-dados-sinteticos`
- Criar o banco de dados `dados_sinteticos`
- Executar automaticamente o script SQL `gcp/insert-sql/dados_sinteticos.sql`
- Expor o PostgreSQL na porta 5432

### 3. Verificar se o Container está Rodando

```powershell
docker ps
```

Você deve ver o container `postgres-dados-sinteticos` na lista.

### 4. Verificar os Dados

Conecte-se ao banco de dados usando qualquer cliente PostgreSQL ou via linha de comando:

```powershell
docker exec -it postgres-dados-sinteticos psql -U postgres -d dados_sinteticos
```

Dentro do psql, execute:

```sql
-- Ver as tabelas criadas
\dt

-- Contar registros em cada tabela
SELECT 'clientes' as tabela, COUNT(*) as total FROM clientes
UNION ALL
SELECT 'transacoes', COUNT(*) FROM transacoes
UNION ALL
SELECT 'leituras_iot', COUNT(*) FROM leituras_iot;

-- Ver colunas da tabela clientes
\d clientes

-- Ver colunas da tabela transacoes
\d transacoes

-- Ver colunas da tabela leituras_iot
\d leituras_iot

-- Sair do psql
\q
```

### 5. Executar a Extração para a Camada Bronze

Após subir o banco, execute:

```powershell
cd gcp/scripts
python extract_postgres_data.py
```

O script irá:
- descobrir automaticamente as tabelas do schema `public`
- extrair os dados das tabelas `clientes`, `transacoes` e `leituras_iot`
- gerar arquivos CSV/JSON por tabela
- gerar `metadata.json` por tabela
- gerar `database_statistics.json`
- gerar `extraction_manifest.json`
- organizar tudo em uma pasta versionada por `run_id`

### 6. Parar o Container

Quando terminar de usar:

```powershell
docker-compose down
```

Para parar e remover os dados (volumes):

```powershell
docker-compose down -v
```

## Estrutura do Banco de Dados

### Tabela: clientes
- **50 registros**
- Finalidade: cadastro de clientes
- Campos:
  - id
  - nome
  - cpf
  - email
  - cidade
  - estado
  - data_nasc
  - criado_em

### Tabela: transacoes
- **200 registros**
- Finalidade: eventos transacionais relacionados a clientes
- Campos:
  - id
  - cliente_id
  - valor
  - categoria
  - status
  - descricao
  - realizada_em

### Tabela: leituras_iot
- **500 registros**
- Finalidade: telemetria de sensores
- Campos:
  - id
  - sensor_id
  - tipo
  - valor
  - unidade
  - lida_em

## Domínio Analítico Inicial

Com essas tabelas, o pipeline passa a atender dois domínios principais:

1. **Clientes e transações**
   - análise de comportamento
   - métricas por categoria/status
   - visão temporal de compras

2. **IoT / sensores**
   - séries temporais
   - análise por tipo de leitura
   - monitoramento de valores e faixas

## Credenciais de Acesso

- **Host:** localhost
- **Porta:** 5432
- **Banco de Dados:** dados_sinteticos
- **Usuário:** postgres
- **Senha:** postgres

## Conexão via String de Conexão

```text
postgresql://postgres:postgres@localhost:5432/dados_sinteticos
```

## Relação com a Camada Bronze

A extração do banco local gera artefatos com organização por execução, por exemplo:

```text
extracted_data/
└── 20260422T203300Z/
    ├── database_statistics.json
    ├── extraction_manifest.json
    ├── clientes/
    ├── transacoes/
    └── leituras_iot/
```

Esse padrão facilita:
- rastreabilidade
- reprocessamento
- auditoria
- futura carga em GCS/BigQuery

## Troubleshooting

### Erro: "docker: command not found"
- Instale o Docker Desktop: https://www.docker.com/products/docker-desktop

### Erro: "Cannot connect to the Docker daemon"
- Certifique-se de que o Docker Desktop está em execução
- No Windows, verifique se o ícone do Docker na bandeja do sistema está verde

### Erro: "port 5432 is already allocated"
- Você já tem um PostgreSQL rodando na porta 5432
- Pare o PostgreSQL local ou altere a porta no `docker-compose.yml`

### Erro: container não sobe corretamente
Verifique logs:
```powershell
docker logs postgres-dados-sinteticos
```

### Erro: dados não aparecem após subir o container
Se o volume já existir, o script SQL de inicialização não será reexecutado automaticamente.

Para recriar o banco do zero:
```powershell
docker-compose down -v
docker-compose up -d
```

### Erro: "permission denied"
- No Windows, execute o PowerShell ou CMD como Administrador