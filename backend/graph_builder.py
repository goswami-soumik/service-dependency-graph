import networkx as nx
from prometheus_api_client import PrometheusConnect
import os
import logging
import pandas as pd
import duckdb
import boto3
from io import BytesIO
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from typing import Dict, List, Any
from botocore.client import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Minio / S3 Configuration
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "http://minio:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "root")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "rootpassword")
BUCKET_NAME = os.getenv("BUCKET_NAME", "service-graph-snapshots")

class DependencyGraphBuilder:
    def __init__(self):
        prom_url = os.getenv("PROMETHEUS_URL", "http://prometheus:9090")
        self.prom = PrometheusConnect(url=prom_url, disable_ssl=True)
        self.graph = nx.DiGraph()
        
        # Boto3 client for Minio
        self.s3 = boto3.client(
            's3',
            endpoint_url=MINIO_ENDPOINT,
            aws_access_key_id=MINIO_ACCESS_KEY,
            aws_secret_access_key=MINIO_SECRET_KEY,
            config=Config(signature_version='s3v4'),
            region_name='us-east-1'
        )
        
        # Ensure bucket exists
        try:
            self.s3.create_bucket(Bucket=BUCKET_NAME)
            logger.info(f"Bucket '{BUCKET_NAME}' ensured.")
        except self.s3.exceptions.BucketAlreadyOwnedByYou:
            pass
        except Exception as e:
            logger.warning(f"Could not create bucket: {e}")

        # DuckDB Configuration for S3
        self.db = duckdb.connect(':memory:')
        self.db.execute("INSTALL httpfs;")
        self.db.execute("LOAD httpfs;")
        self.db.execute(f"SET s3_endpoint='{MINIO_ENDPOINT.replace('http://', '')}';")
        self.db.execute(f"SET s3_access_key_id='{MINIO_ACCESS_KEY}';")
        self.db.execute(f"SET s3_secret_access_key='{MINIO_SECRET_KEY}';")
        self.db.execute("SET s3_use_ssl=false;")
        self.db.execute("SET s3_url_style='path';")
        
        # Scheduler for periodic ingestion
        self.scheduler = BackgroundScheduler()
        self.scheduler.add_job(self.ingest_snapshot, 'date', run_date=datetime.now()) # Initial
        self.scheduler.add_job(self.ingest_snapshot, 'interval', minutes=15) # Recurring
        self.scheduler.start()

    def ingest_snapshot(self):
        """Queries Prometheus and uploads a Parquet snapshot to Minio."""
        logger.info("Starting ingestion to Minio...")
        
        # Ensure bucket exists (in case it failed in __init__)
        try:
            self.s3.head_bucket(Bucket=BUCKET_NAME)
        except:
            logger.info(f"Bucket {BUCKET_NAME} not found, creating...")
            self.s3.create_bucket(Bucket=BUCKET_NAME)

        query = 'rate(traces_service_graph_request_total[5m])'
        
        try:
            results = self.prom.custom_query(query=query)
            if not results:
                logger.warning("No data from Prometheus.")
                return

            rows = []
            timestamp = datetime.now()
            for result in results:
                metric = result['metric']
                val = result['value'][1]
                value = float(val) if val != 'NaN' else 0.0
                if value > 0:
                    rows.append({
                        "timestamp": timestamp,
                        "client": metric.get('client'),
                        "server": metric.get('server'),
                        "rps": value
                    })

            if rows:
                df = pd.DataFrame(rows)
                parquet_buffer = BytesIO()
                df.to_parquet(parquet_buffer, index=False)
                
                filename = f"snapshot_{timestamp.strftime('%Y%m%d_%H%M%S')}.parquet"
                self.s3.put_object(
                    Bucket=BUCKET_NAME,
                    Key=filename,
                    Body=parquet_buffer.getvalue()
                )
                logger.info(f"Uploaded {filename} to Minio bucket '{BUCKET_NAME}'")
            
        except Exception as e:
            logger.error(f"Failed ingestion to Minio: {e}")

    def build_graph(self, window: str = "5m") -> nx.DiGraph:
        # Real-time windows use Prometheus
        if window in ["1m", "5m", "10m"]:
            return self._build_from_prometheus(window)
        
        # Larger windows use DuckDB over Minio
        return self._build_from_minio(window)

    def _build_from_prometheus(self, window: str) -> nx.DiGraph:
        query = f'rate(traces_service_graph_request_total[{window}])'
        try:
            results = self.prom.custom_query(query=query)
            G = nx.DiGraph()
            for result in results:
                metric = result['metric']
                val = result['value'][1]
                value = float(val) if val != 'NaN' else 0.0
                if value > 0 and metric.get('client') and metric.get('server'):
                    G.add_edge(metric.get('client'), metric.get('server'), weight=value)
            self.graph = G
            return G
        except Exception as e:
            logger.error(f"Prometheus query failed: {e}")
            return self.graph

    def _build_from_minio(self, window: str) -> nx.DiGraph:
        """Aggregates Parquet files in Minio using DuckDB."""
        logger.info(f"Querying DuckDB over Minio for window: {window}")
        
        unit = window[-1]
        amount = window[:-1]
        sql_interval = f"INTERVAL '{amount}' " + ("HOUR" if unit == 'h' else "DAY" if unit == 'd' else "MINUTE")

        try:
            # Query the bucket directly using s3:// glob
            s3_path = f"s3://{BUCKET_NAME}/*.parquet"
            
            query = f"""
                SELECT client, server, AVG(rps) as avg_rps
                FROM read_parquet('{s3_path}')
                WHERE timestamp >= now()::TIMESTAMP - {sql_interval}
                GROUP BY client, server
            """
            
            df = self.db.execute(query).df()
            
            G = nx.DiGraph()
            for _, row in df.iterrows():
                G.add_edge(row['client'], row['server'], weight=row['avg_rps'])
            
            self.graph = G
            logger.info(f"Minio Data Query Complete: {len(df)} relationships found.")
            return G
        except Exception as e:
            logger.error(f"DuckDB Minio query failed: {e}")
            return self._build_from_prometheus(window)

    def get_graph_json(self, window: str = "5m") -> Dict[str, Any]:
        self.build_graph(window) 
        return nx.node_link_data(self.graph)

    def simulate_scaling(self, service_id: str, current_rps: float, target_rps: float) -> Dict[str, Any]:
        if service_id not in self.graph: return {"error": f"Service {service_id} not found in graph"}
        scaling_factor = target_rps / current_rps if current_rps > 0 else 1
        impact = {}
        queue = [(service_id, scaling_factor)]; visited = set()
        impact[service_id] = {"current_rps": current_rps, "target_rps": target_rps, "scaling_factor": scaling_factor}
        while queue:
            node, factor = queue.pop(0)
            if node in visited: continue
            visited.add(node)
            for successor in self.graph.successors(node):
                edge_data = self.graph.get_edge_data(node, successor)
                edge_weight = edge_data.get('weight', 0)
                new_weight = edge_weight * factor
                if successor not in impact:
                    impact[successor] = {"current_incoming_from_parent": edge_weight, "required_incoming_from_parent": new_weight, "total_expected_rps": new_weight}
                else: impact[successor]["total_expected_rps"] += (new_weight - edge_weight)
                queue.append((successor, factor))
        return impact

    def find_downstream(self, service_id: str, depth: int) -> List[str]:
        if service_id not in self.graph: return []
        if depth == 0: return []
        nodes = nx.single_source_shortest_path_length(self.graph, service_id, cutoff=depth)
        return [node for node in nodes.keys() if node != service_id]

graph_builder = DependencyGraphBuilder()
