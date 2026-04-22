"""
Script de orquestração para extrações de múltiplas fontes de dados.
Executa extrações em paralelo e gera relatório consolidado.
"""

import json
import os
import sys
import yaml
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Any
import subprocess

# Configurar encoding UTF-8 para Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


class ExtractionOrchestrator:
    """Orquestrador de extrações multi-fonte."""
    
    def __init__(self, config_file: str = 'extraction_config.yaml'):
        self.config_file = config_file
        self.config = self.load_config()
        self.run_timestamp = datetime.now(timezone.utc)
        self.run_id = self.run_timestamp.strftime('%Y%m%dT%H%M%SZ')
        self.results = []
    
    def load_config(self) -> Dict[str, Any]:
        """Carrega configuração do arquivo YAML."""
        if not os.path.exists(self.config_file):
            print(f"[AVISO] Arquivo de configuração não encontrado: {self.config_file}")
            print("[INFO] Usando configuração padrão")
            return self.get_default_config()
        
        with open(self.config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        print(f"[OK] Configuração carregada de {self.config_file}")
        return config
    
    def get_default_config(self) -> Dict[str, Any]:
        """Retorna configuração padrão."""
        return {
            'sources': [
                {
                    'name': 'dados_sinteticos',
                    'type': 'postgresql',
                    'script': 'extract_postgres_data.py',
                    'enabled': True
                },
                {
                    'name': 'vendas',
                    'type': 'postgresql',
                    'script': 'extract_multi_databases.py',
                    'enabled': True
                },
                {
                    'name': 'crm',
                    'type': 'mysql',
                    'script': 'extract_mysql_data.py',
                    'enabled': True
                }
            ],
            'parallel': True,
            'max_workers': 3,
            'output_dir': 'extracted_data',
            'notifications': {
                'enabled': False,
                'email': None,
                'slack_webhook': None
            }
        }
    
    def execute_extraction(self, source: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa extração de uma fonte específica.
        
        Args:
            source: Configuração da fonte
        
        Returns:
            Resultado da extração
        """
        source_name = source['name']
        script = source['script']
        
        print(f"\n[INFO] Iniciando extração: {source_name}")
        print(f"  Script: {script}")
        print(f"  Tipo: {source['type']}")
        
        start_time = datetime.now(timezone.utc)
        
        try:
            # Executar script Python
            result = subprocess.run(
                [sys.executable, script],
                capture_output=True,
                text=True,
                timeout=600  # 10 minutos
            )
            
            end_time = datetime.now(timezone.utc)
            duration = (end_time - start_time).total_seconds()
            
            success = result.returncode == 0
            
            extraction_result = {
                'source': source_name,
                'type': source['type'],
                'script': script,
                'success': success,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_seconds': duration,
                'stdout': result.stdout[-1000:] if result.stdout else '',  # Últimas 1000 chars
                'stderr': result.stderr[-1000:] if result.stderr else '',
                'return_code': result.returncode
            }
            
            if success:
                print(f"[OK] Extração concluída: {source_name} ({duration:.2f}s)")
            else:
                print(f"[ERRO] Falha na extração: {source_name}")
                print(f"  Código de retorno: {result.returncode}")
                if result.stderr:
                    print(f"  Erro: {result.stderr[:200]}")
            
            return extraction_result
        
        except subprocess.TimeoutExpired:
            end_time = datetime.now(timezone.utc)
            duration = (end_time - start_time).total_seconds()
            
            print(f"[ERRO] Timeout na extração: {source_name}")
            
            return {
                'source': source_name,
                'type': source['type'],
                'script': script,
                'success': False,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_seconds': duration,
                'error': 'Timeout (600s)',
                'return_code': -1
            }
        
        except Exception as e:
            end_time = datetime.now(timezone.utc)
            duration = (end_time - start_time).total_seconds()
            
            print(f"[ERRO] Exceção na extração: {source_name}")
            print(f"  Erro: {str(e)}")
            
            return {
                'source': source_name,
                'type': source['type'],
                'script': script,
                'success': False,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_seconds': duration,
                'error': str(e),
                'return_code': -1
            }
    
    def run_parallel(self) -> List[Dict[str, Any]]:
        """Executa extrações em paralelo."""
        enabled_sources = [s for s in self.config['sources'] if s.get('enabled', True)]
        max_workers = self.config.get('max_workers', 3)
        
        print(f"\n[INFO] Executando {len(enabled_sources)} extrações em paralelo")
        print(f"[INFO] Workers máximos: {max_workers}")
        
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self.execute_extraction, source): source['name']
                for source in enabled_sources
            }
            
            for future in as_completed(futures):
                source_name = futures[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    print(f"[ERRO] Exceção ao processar {source_name}: {e}")
                    results.append({
                        'source': source_name,
                        'success': False,
                        'error': str(e)
                    })
        
        return results
    
    def run_sequential(self) -> List[Dict[str, Any]]:
        """Executa extrações sequencialmente."""
        enabled_sources = [s for s in self.config['sources'] if s.get('enabled', True)]
        
        print(f"\n[INFO] Executando {len(enabled_sources)} extrações sequencialmente")
        
        results = []
        for source in enabled_sources:
            result = self.execute_extraction(source)
            results.append(result)
        
        return results
    
    def generate_report(self) -> Dict[str, Any]:
        """Gera relatório consolidado."""
        successful = [r for r in self.results if r['success']]
        failed = [r for r in self.results if not r['success']]
        
        total_duration = sum(r.get('duration_seconds', 0) for r in self.results)
        
        report = {
            'orchestration': {
                'run_id': self.run_id,
                'started_at': self.run_timestamp.isoformat(),
                'completed_at': datetime.now(timezone.utc).isoformat(),
                'total_duration_seconds': total_duration,
                'parallel_execution': self.config.get('parallel', True)
            },
            'summary': {
                'total_sources': len(self.results),
                'successful': len(successful),
                'failed': len(failed),
                'success_rate': len(successful) / len(self.results) * 100 if self.results else 0
            },
            'sources': self.results
        }
        
        return report
    
    def save_report(self, report: Dict[str, Any]):
        """Salva relatório em arquivo JSON."""
        output_dir = self.config.get('output_dir', 'extracted_data')
        report_file = os.path.join(output_dir, f'orchestration_report_{self.run_id}.json')
        
        os.makedirs(output_dir, exist_ok=True)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n[OK] Relatório salvo em: {report_file}")
    
    def print_summary(self, report: Dict[str, Any]):
        """Imprime resumo da execução."""
        print("\n" + "=" * 60)
        print("RELATÓRIO DE ORQUESTRAÇÃO")
        print("=" * 60)
        print(f"Run ID: {report['orchestration']['run_id']}")
        print(f"Duração total: {report['orchestration']['total_duration_seconds']:.2f}s")
        print(f"Modo: {'Paralelo' if report['orchestration']['parallel_execution'] else 'Sequencial'}")
        print()
        print("RESUMO:")
        print(f"  Total de fontes: {report['summary']['total_sources']}")
        print(f"  ✓ Sucesso: {report['summary']['successful']}")
        print(f"  ✗ Falhas: {report['summary']['failed']}")
        print(f"  Taxa de sucesso: {report['summary']['success_rate']:.1f}%")
        
        if report['summary']['failed'] > 0:
            print("\nFONTES COM FALHA:")
            for source in report['sources']:
                if not source['success']:
                    print(f"  - {source['source']}: {source.get('error', 'Erro desconhecido')}")
        
        print("=" * 60)
    
    def run(self):
        """Executa orquestração completa."""
        print("=" * 60)
        print("ORQUESTRAÇÃO DE EXTRAÇÕES MULTI-FONTE")
        print("=" * 60)
        print(f"Run ID: {self.run_id}")
        print(f"Configuração: {self.config_file}")
        
        # Executar extrações
        if self.config.get('parallel', True):
            self.results = self.run_parallel()
        else:
            self.results = self.run_sequential()
        
        # Gerar e salvar relatório
        report = self.generate_report()
        self.save_report(report)
        
        # Imprimir resumo
        self.print_summary(report)
        
        # Retornar código de saída
        return 0 if report['summary']['failed'] == 0 else 1


def main():
    """Função principal."""
    config_file = sys.argv[1] if len(sys.argv) > 1 else 'extraction_config.yaml'
    
    orchestrator = ExtractionOrchestrator(config_file)
    exit_code = orchestrator.run()
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

# Made with Bob