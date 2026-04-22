# GCP MCP Server

> **Servidor MCP (Model Context Protocol) para Google Cloud Platform**

Servidor MCP que fornece ferramentas para interagir com serviços do Google Cloud Platform através do Bob Desktop ou outras aplicações compatíveis com MCP.

## 🎯 Funcionalidades

### BigQuery
- ✅ Executar queries SQL
- ✅ Listar datasets e tabelas
- ✅ Obter schemas de tabelas
- ✅ Análise de dados estruturados

### Cloud Storage (GCS)
- ✅ Listar buckets
- ✅ Listar arquivos (blobs)
- ✅ Ler conteúdo de arquivos
- ✅ Gerenciamento de dados

### Dataproc
- ✅ Listar clusters Spark/Hadoop
- ✅ Obter status de clusters
- ✅ Monitoramento de jobs

### Pub/Sub
- ✅ Listar tópicos
- ✅ Publicar mensagens
- ✅ Integração com pipelines de dados

### Cloud Functions
- ✅ Listar funções serverless
- ✅ Obter informações de funções
- ✅ Monitoramento de execuções

## 📋 Pré-requisitos

1. **Python 3.10+**
2. **Conta GCP ativa** com projeto configurado
3. **Service Account** com permissões adequadas
4. **Bob Desktop** (para uso com Bob)

## 🚀 Instalação

### 1. Clonar o repositório

```bash
cd semana-ai-data-engineer-main/projetos-ia
```

### 2. Criar ambiente virtual

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar credenciais GCP

#### Opção A: Service Account (Recomendado para produção)

1. Criar uma Service Account no GCP Console
2. Baixar o arquivo JSON de credenciais
3. Configurar a variável de ambiente:

```bash
# Windows PowerShell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\service-account-key.json"

# Linux/Mac
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
```

#### Opção B: Application Default Credentials (Desenvolvimento)

```bash
gcloud auth application-default login
```

### 5. Configurar variáveis de ambiente

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar .env com suas configurações
```

## 🔧 Configuração no Bob Desktop

### 1. Localizar arquivo de configuração

**Windows:**
```
%APPDATA%\Bob\bob_desktop_config.json
```

**macOS:**
```
~/Library/Application Support/Bob/bob_desktop_config.json
```

**Linux:**
```
~/.config/Bob/bob_desktop_config.json
```

### 2. Adicionar configuração do servidor

Edite o arquivo `bob_desktop_config.json` e adicione:

```json
{
  "mcpServers": {
    "gcp-mcp-server": {
      "command": "python",
      "args": [
        "-m",
        "src.gcp_mcp_server"
      ],
      "cwd": "C:/caminho/completo/para/semana-ai-data-engineer-main/projetos-ia",
      "env": {
        "GOOGLE_APPLICATION_CREDENTIALS": "C:/caminho/para/service-account-key.json",
        "GOOGLE_CLOUD_PROJECT": "seu-project-id"
      }
    }
  }
}
```

**⚠️ Importante:** Use caminhos absolutos e ajuste para seu sistema operacional.

### 3. Reiniciar Bob Desktop

Feche completamente o Bob Desktop e abra novamente para carregar o servidor MCP.

## 📚 Uso das Ferramentas

### BigQuery - Executar Query

```
Execute a seguinte query no BigQuery:
SELECT * FROM `projeto.dataset.tabela` LIMIT 10
```

### BigQuery - Listar Datasets

```
Liste todos os datasets do projeto meu-projeto-gcp
```

### BigQuery - Obter Schema

```
Mostre o schema da tabela vendas no dataset analytics do projeto meu-projeto
```

### Cloud Storage - Listar Buckets

```
Liste todos os buckets do Cloud Storage no projeto meu-projeto
```

### Cloud Storage - Ler Arquivo

```
Leia o conteúdo do arquivo data.json no bucket meu-bucket
```

### Dataproc - Listar Clusters

```
Liste os clusters Dataproc na região us-central1 do projeto meu-projeto
```

### Pub/Sub - Publicar Mensagem

```
Publique a mensagem "Hello World" no tópico meu-topico do projeto meu-projeto
```

## 🔐 Permissões IAM Necessárias

A Service Account precisa das seguintes roles:

### BigQuery
- `roles/bigquery.dataViewer` - Visualizar dados
- `roles/bigquery.jobUser` - Executar queries

### Cloud Storage
- `roles/storage.objectViewer` - Ler objetos
- `roles/storage.objectAdmin` - Gerenciar objetos (se precisar escrever)

### Dataproc
- `roles/dataproc.viewer` - Visualizar clusters
- `roles/dataproc.editor` - Gerenciar clusters

### Pub/Sub
- `roles/pubsub.viewer` - Visualizar tópicos
- `roles/pubsub.publisher` - Publicar mensagens

### Cloud Functions
- `roles/cloudfunctions.viewer` - Visualizar funções

## 🛠️ Desenvolvimento

### Estrutura do Projeto

```
projetos-ia/
├── src/
│   └── gcp_mcp_server.py    # Servidor MCP principal
├── config/
│   └── bob_desktop_config.json  # Exemplo de configuração
├── requirements.txt          # Dependências Python
├── .env.example             # Exemplo de variáveis de ambiente
└── README.md                # Esta documentação
```

### Adicionar Nova Ferramenta

1. Adicione a definição da ferramenta em `list_tools()`
2. Implemente a lógica em `call_tool()`
3. Teste localmente antes de usar no Bob

### Executar Localmente (Teste)

```bash
python -m src.gcp_mcp_server
```

## 🐛 Troubleshooting

### Erro: "Não foi possível resolver a importação mcp"

```bash
pip install mcp
```

### Erro: "Could not automatically determine credentials"

Verifique se `GOOGLE_APPLICATION_CREDENTIALS` está configurado corretamente:

```bash
# Windows PowerShell
echo $env:GOOGLE_APPLICATION_CREDENTIALS

# Linux/Mac
echo $GOOGLE_APPLICATION_CREDENTIALS
```

### Erro: "Permission denied" ao executar queries

Verifique as permissões IAM da Service Account no GCP Console.

### Bob Desktop não reconhece o servidor

1. Verifique se o caminho no `bob_desktop_config.json` está correto
2. Verifique se o Python está no PATH
3. Reinicie o Bob Desktop completamente
4. Verifique os logs do Bob Desktop

### Logs do Bob Desktop

**Windows:**
```
%APPDATA%\Bob\logs\
```

**macOS:**
```
~/Library/Logs/Bob/
```

## 📖 Exemplos de Uso

### Análise de Dados com BigQuery

```
Analise as vendas do último mês:
1. Liste as tabelas no dataset vendas
2. Execute uma query para somar o total de vendas por categoria
3. Mostre os top 10 produtos mais vendidos
```

### Pipeline de Dados

```
Verifique o status do pipeline:
1. Liste os clusters Dataproc ativos
2. Verifique os tópicos Pub/Sub disponíveis
3. Liste as Cloud Functions de processamento
```

### Exploração de Dados

```
Explore os dados no bucket de staging:
1. Liste todos os arquivos no bucket data-staging
2. Leia o conteúdo do arquivo mais recente
3. Valide o schema dos dados
```

## 🔄 Atualizações

Para atualizar o servidor:

```bash
git pull
pip install -r requirements.txt --upgrade
```

Reinicie o Bob Desktop após atualizar.

## 📝 Notas

- **Custos:** Operações no GCP podem gerar custos. Configure alertas de billing.
- **Segurança:** Nunca commite arquivos de credenciais no Git.
- **Performance:** Queries grandes podem demorar. Use LIMIT para testes.
- **Quotas:** Respeite os limites de quota do GCP para cada serviço.

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-ferramenta`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova ferramenta'`)
4. Push para a branch (`git push origin feature/nova-ferramenta`)
5. Abra um Pull Request

## 📄 Licença

Este projeto faz parte do curso **Semana AI Data Engineer 2026** da AIDE Brasil.

## 🆘 Suporte

- **Documentação GCP:** https://cloud.google.com/docs
- **MCP Specification:** https://modelcontextprotocol.io
- **Issues:** Abra uma issue no repositório

---

**Desenvolvido para o curso Semana AI Data Engineer 2026**  
**AIDE Brasil | Formação AI Data Engineer**