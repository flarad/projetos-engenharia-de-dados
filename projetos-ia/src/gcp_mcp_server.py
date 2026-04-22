#!/usr/bin/env python3
"""
GCP MCP Server - Model Context Protocol para Google Cloud Platform

Servidor MCP que fornece ferramentas para interagir com serviços GCP:
- BigQuery: Executar queries, listar datasets/tabelas, obter schemas
- Cloud Storage: Listar buckets, fazer upload/download de arquivos
- Dataproc: Criar clusters, submeter jobs Spark
- Cloud Functions: Listar e invocar funções
- Pub/Sub: Publicar mensagens, listar tópicos
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel
)

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("gcp-mcp-server")

# Inicializar servidor MCP
app = Server("gcp-mcp-server")


# ============================================================================
# BIGQUERY TOOLS
# ============================================================================

@app.list_tools()
async def list_tools() -> List[Tool]:
    """Lista todas as ferramentas disponíveis no servidor MCP."""
    return [
        # BigQuery Tools
        Tool(
            name="bigquery_execute_query",
            description="Executa uma query SQL no BigQuery e retorna os resultados",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    },
                    "query": {
                        "type": "string",
                        "description": "Query SQL a ser executada"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Número máximo de resultados (padrão: 100)",
                        "default": 100
                    }
                },
                "required": ["project_id", "query"]
            }
        ),
        Tool(
            name="bigquery_list_datasets",
            description="Lista todos os datasets em um projeto BigQuery",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    }
                },
                "required": ["project_id"]
            }
        ),
        Tool(
            name="bigquery_list_tables",
            description="Lista todas as tabelas em um dataset BigQuery",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    },
                    "dataset_id": {
                        "type": "string",
                        "description": "ID do dataset"
                    }
                },
                "required": ["project_id", "dataset_id"]
            }
        ),
        Tool(
            name="bigquery_get_table_schema",
            description="Obtém o schema de uma tabela BigQuery",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    },
                    "dataset_id": {
                        "type": "string",
                        "description": "ID do dataset"
                    },
                    "table_id": {
                        "type": "string",
                        "description": "ID da tabela"
                    }
                },
                "required": ["project_id", "dataset_id", "table_id"]
            }
        ),
        
        # Cloud Storage Tools
        Tool(
            name="gcs_list_buckets",
            description="Lista todos os buckets do Cloud Storage em um projeto",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    }
                },
                "required": ["project_id"]
            }
        ),
        Tool(
            name="gcs_list_blobs",
            description="Lista arquivos (blobs) em um bucket do Cloud Storage",
            inputSchema={
                "type": "object",
                "properties": {
                    "bucket_name": {
                        "type": "string",
                        "description": "Nome do bucket"
                    },
                    "prefix": {
                        "type": "string",
                        "description": "Prefixo para filtrar arquivos (opcional)"
                    }
                },
                "required": ["bucket_name"]
            }
        ),
        Tool(
            name="gcs_read_file",
            description="Lê o conteúdo de um arquivo do Cloud Storage",
            inputSchema={
                "type": "object",
                "properties": {
                    "bucket_name": {
                        "type": "string",
                        "description": "Nome do bucket"
                    },
                    "blob_name": {
                        "type": "string",
                        "description": "Nome do arquivo (blob)"
                    }
                },
                "required": ["bucket_name", "blob_name"]
            }
        ),
        
        # Dataproc Tools
        Tool(
            name="dataproc_list_clusters",
            description="Lista clusters Dataproc em uma região",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    },
                    "region": {
                        "type": "string",
                        "description": "Região GCP (ex: us-central1)"
                    }
                },
                "required": ["project_id", "region"]
            }
        ),
        Tool(
            name="dataproc_get_cluster_status",
            description="Obtém o status de um cluster Dataproc",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    },
                    "region": {
                        "type": "string",
                        "description": "Região GCP"
                    },
                    "cluster_name": {
                        "type": "string",
                        "description": "Nome do cluster"
                    }
                },
                "required": ["project_id", "region", "cluster_name"]
            }
        ),
        
        # Pub/Sub Tools
        Tool(
            name="pubsub_list_topics",
            description="Lista tópicos Pub/Sub em um projeto",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    }
                },
                "required": ["project_id"]
            }
        ),
        Tool(
            name="pubsub_publish_message",
            description="Publica uma mensagem em um tópico Pub/Sub",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    },
                    "topic_id": {
                        "type": "string",
                        "description": "ID do tópico"
                    },
                    "message": {
                        "type": "string",
                        "description": "Mensagem a ser publicada"
                    },
                    "attributes": {
                        "type": "object",
                        "description": "Atributos da mensagem (opcional)"
                    }
                },
                "required": ["project_id", "topic_id", "message"]
            }
        ),
        
        # Cloud Functions Tools
        Tool(
            name="cloudfunctions_list_functions",
            description="Lista Cloud Functions em uma região",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {
                        "type": "string",
                        "description": "ID do projeto GCP"
                    },
                    "region": {
                        "type": "string",
                        "description": "Região GCP (ex: us-central1)"
                    }
                },
                "required": ["project_id", "region"]
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> List[TextContent]:
    """Executa uma ferramenta baseada no nome."""
    
    try:
        # Import GCP clients apenas quando necessário
        if name.startswith("bigquery_"):
            from google.cloud import bigquery
            client = bigquery.Client(project=arguments.get("project_id"))
            
            if name == "bigquery_execute_query":
                query = arguments["query"]
                max_results = arguments.get("max_results", 100)
                
                query_job = client.query(query)
                results = query_job.result(max_results=max_results)
                
                rows = [dict(row) for row in results]
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "row_count": len(rows),
                        "rows": rows
                    }, indent=2, default=str)
                )]
            
            elif name == "bigquery_list_datasets":
                datasets = list(client.list_datasets())
                dataset_list = [
                    {
                        "dataset_id": ds.dataset_id,
                        "project": ds.project,
                        "full_dataset_id": ds.full_dataset_id
                    }
                    for ds in datasets
                ]
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "count": len(dataset_list),
                        "datasets": dataset_list
                    }, indent=2)
                )]
            
            elif name == "bigquery_list_tables":
                dataset_id = arguments["dataset_id"]
                tables = list(client.list_tables(dataset_id))
                table_list = [
                    {
                        "table_id": t.table_id,
                        "table_type": t.table_type,
                        "full_table_id": f"{t.project}.{t.dataset_id}.{t.table_id}"
                    }
                    for t in tables
                ]
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "count": len(table_list),
                        "tables": table_list
                    }, indent=2)
                )]
            
            elif name == "bigquery_get_table_schema":
                dataset_id = arguments["dataset_id"]
                table_id = arguments["table_id"]
                table = client.get_table(f"{dataset_id}.{table_id}")
                
                schema = [
                    {
                        "name": field.name,
                        "type": field.field_type,
                        "mode": field.mode,
                        "description": field.description
                    }
                    for field in table.schema
                ]
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "table": f"{table.project}.{table.dataset_id}.{table.table_id}",
                        "num_rows": table.num_rows,
                        "num_bytes": table.num_bytes,
                        "schema": schema
                    }, indent=2)
                )]
        
        elif name.startswith("gcs_"):
            from google.cloud import storage
            client = storage.Client()
            
            if name == "gcs_list_buckets":
                buckets = list(client.list_buckets())
                bucket_list = [
                    {
                        "name": b.name,
                        "location": b.location,
                        "storage_class": b.storage_class
                    }
                    for b in buckets
                ]
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "count": len(bucket_list),
                        "buckets": bucket_list
                    }, indent=2)
                )]
            
            elif name == "gcs_list_blobs":
                bucket_name = arguments["bucket_name"]
                prefix = arguments.get("prefix")
                
                bucket = client.bucket(bucket_name)
                blobs = list(bucket.list_blobs(prefix=prefix))
                
                blob_list = [
                    {
                        "name": b.name,
                        "size": b.size,
                        "content_type": b.content_type,
                        "updated": b.updated.isoformat() if b.updated else None
                    }
                    for b in blobs
                ]
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "count": len(blob_list),
                        "blobs": blob_list
                    }, indent=2)
                )]
            
            elif name == "gcs_read_file":
                bucket_name = arguments["bucket_name"]
                blob_name = arguments["blob_name"]
                
                bucket = client.bucket(bucket_name)
                blob = bucket.blob(blob_name)
                content = blob.download_as_text()
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "bucket": bucket_name,
                        "blob": blob_name,
                        "content": content
                    }, indent=2)
                )]
        
        elif name.startswith("dataproc_"):
            from google.cloud import dataproc_v1
            
            if name == "dataproc_list_clusters":
                project_id = arguments["project_id"]
                region = arguments["region"]
                
                client = dataproc_v1.ClusterControllerClient(
                    client_options={"api_endpoint": f"{region}-dataproc.googleapis.com:443"}
                )
                
                clusters = list(client.list_clusters(
                    request={"project_id": project_id, "region": region}
                ))
                
                cluster_list = [
                    {
                        "cluster_name": c.cluster_name,
                        "status": c.status.state.name,
                        "num_workers": c.config.worker_config.num_instances
                    }
                    for c in clusters
                ]
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "count": len(cluster_list),
                        "clusters": cluster_list
                    }, indent=2)
                )]
            
            elif name == "dataproc_get_cluster_status":
                project_id = arguments["project_id"]
                region = arguments["region"]
                cluster_name = arguments["cluster_name"]
                
                client = dataproc_v1.ClusterControllerClient(
                    client_options={"api_endpoint": f"{region}-dataproc.googleapis.com:443"}
                )
                
                cluster = client.get_cluster(
                    request={
                        "project_id": project_id,
                        "region": region,
                        "cluster_name": cluster_name
                    }
                )
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "cluster_name": cluster.cluster_name,
                        "status": cluster.status.state.name,
                        "num_workers": cluster.config.worker_config.num_instances,
                        "master_config": {
                            "machine_type": cluster.config.master_config.machine_type_uri,
                            "num_instances": cluster.config.master_config.num_instances
                        }
                    }, indent=2)
                )]
        
        elif name.startswith("pubsub_"):
            from google.cloud import pubsub_v1
            
            if name == "pubsub_list_topics":
                project_id = arguments["project_id"]
                publisher = pubsub_v1.PublisherClient()
                project_path = f"projects/{project_id}"
                
                topics = list(publisher.list_topics(request={"project": project_path}))
                topic_list = [{"name": t.name} for t in topics]
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "count": len(topic_list),
                        "topics": topic_list
                    }, indent=2)
                )]
            
            elif name == "pubsub_publish_message":
                project_id = arguments["project_id"]
                topic_id = arguments["topic_id"]
                message = arguments["message"]
                attributes = arguments.get("attributes", {})
                
                publisher = pubsub_v1.PublisherClient()
                topic_path = publisher.topic_path(project_id, topic_id)
                
                future = publisher.publish(
                    topic_path,
                    message.encode("utf-8"),
                    **attributes
                )
                message_id = future.result()
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "message_id": message_id,
                        "topic": topic_path
                    }, indent=2)
                )]
        
        elif name.startswith("cloudfunctions_"):
            from google.cloud import functions_v1
            
            if name == "cloudfunctions_list_functions":
                project_id = arguments["project_id"]
                region = arguments["region"]
                
                client = functions_v1.CloudFunctionsServiceClient()
                parent = f"projects/{project_id}/locations/{region}"
                
                functions = list(client.list_functions(request={"parent": parent}))
                function_list = [
                    {
                        "name": f.name,
                        "status": f.status.name,
                        "runtime": f.runtime,
                        "entry_point": f.entry_point
                    }
                    for f in functions
                ]
                
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": True,
                        "count": len(function_list),
                        "functions": function_list
                    }, indent=2)
                )]
        
        else:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": f"Ferramenta desconhecida: {name}"
                }, indent=2)
            )]
    
    except Exception as e:
        logger.error(f"Erro ao executar ferramenta {name}: {str(e)}")
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": str(e),
                "tool": name
            }, indent=2)
        )]


async def main():
    """Função principal para iniciar o servidor MCP."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())

# Made with Bob
