# Banco de Dados Local - Dados Sintéticos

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

-- Sair do psql
\q
```

### 5. Parar o Container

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
- Campos: id, nome, cpf, email, cidade, estado, data_nasc, criado_em

### Tabela: transacoes
- **200 registros**
- Campos: id, cliente_id, valor, categoria, status, descricao, realizada_em

### Tabela: leituras_iot
- **500 registros**
- Campos: id, sensor_id, tipo, valor, unidade, lida_em

## Credenciais de Acesso

- **Host:** localhost
- **Porta:** 5432
- **Banco de Dados:** dados_sinteticos
- **Usuário:** postgres
- **Senha:** postgres

## Conexão via String de Conexão

```
postgresql://postgres:postgres@localhost:5432/dados_sinteticos
```

## Troubleshooting

### Erro: "docker: command not found"
- Instale o Docker Desktop: https://www.docker.com/products/docker-desktop

### Erro: "Cannot connect to the Docker daemon"
- Certifique-se de que o Docker Desktop está em execução
- No Windows, verifique se o ícone do Docker na bandeja do sistema está verde

### Erro: "port 5432 is already allocated"
- Você já tem um PostgreSQL rodando na porta 5432
- Pare o PostgreSQL local ou altere a porta no docker-compose.yml

### Erro: "permission denied"
- No Windows, execute o PowerShell ou CMD como Administrador