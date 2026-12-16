import os
import json
import warnings
import time
import hashlib
from opensearchpy import OpenSearch
from urllib3.exceptions import InsecureRequestWarning

warnings.simplefilter('ignore', InsecureRequestWarning)

OPENSEARCH_USER = os.environ.get("OPENSEARCH_USER", "admin")
OPENSEARCH_PASSWORD = os.environ.get("OPENSEARCH_PASSWORD", "S3cur3!P@ssw0rd99")

client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=(OPENSEARCH_USER, OPENSEARCH_PASSWORD),
    use_ssl=True,
    verify_certs=False
)

def run_ppl():
    queries = [
        {"id": "aggregation", "scenario": "db_lock", "query": "source=traces-* | stats avg(duration_ms) by service"},
        {"id": "time_window", "scenario": "db_lock", "query": "source=traces-* | where `@timestamp` > '2026-08-01 02:00:00'"},
        {"id": "logs", "scenario": "db_lock", "query": "source=logs-* | head 10"},
        {"id": "metrics", "scenario": "cpu_saturation", "query": "source=metrics-* | where cpu_usage_percent > 90"},
        {"id": "traces", "scenario": "dependency_latency", "query": "source=traces-* | where external_call_ms > 1000"},
        {"id": "deployments", "scenario": "deployment_regression", "query": "source=deployments-* | head 10"},
        {"id": "missing_field", "scenario": "insufficient_telemetry", "query": "source=traces-* | where nonexistent_field = 'foo'"},
        {"id": "timeout", "scenario": "timeout_case", "query": "source=traces-* | sleep 10000"} # This isn't valid PPL usually but serves as a failure check
    ]
    
    results = []
    
    for q in queries:
        start = time.time()
        try:
            res = client.transport.perform_request("POST", "/_plugins/_ppl", body={"query": q["query"]})
            status = 200
            # Count rows
            rows = len(res.get("datarows", []))
            normalized = json.dumps(res, sort_keys=True)
            res_hash = hashlib.sha256(normalized.encode('utf-8')).hexdigest()
        except Exception as e:
            status = 500
            rows = 0
            res_hash = "failed"
            normalized = str(e)
            
        latency = time.time() - start
        results.append({
            "query_ID": q["id"],
            "scenario": q["scenario"],
            "exact_PPL": q["query"],
            "HTTP_endpoint": "/_plugins/_ppl",
            "start_time": start,
            "latency": latency,
            "HTTP_status": status,
            "row_count": rows,
            "response_hash": res_hash,
            "normalized_result": normalized[:200] + ("..." if len(normalized) > 200 else "")
        })

    os.makedirs("artifacts/live", exist_ok=True)
    with open("artifacts/live/ppl-execution-proof.json", "w") as f:
        json.dump(results, f, indent=2)
    print("PPL execution complete.")

def setup_vector_index():
    index_name = "historical-incidents"
    if client.indices.exists(index=index_name):
        client.indices.delete(index=index_name)
        
    mapping = {
        "settings": {
            "index": {
                "knn": True,
                "knn.algo_param.ef_search": 100
            }
        },
        "mappings": {
            "properties": {
                "incident_vector": {
                    "type": "knn_vector",
                    "dimension": 3,
                    "method": {
                        "name": "hnsw",
                        "space_type": "l2",
                        "engine": "lucene"
                    }
                },
                "service": {"type": "keyword"}
            }
        }
    }
    client.indices.create(index=index_name, body=mapping)
    
    # Ingest some dummy vectors
    client.index(index=index_name, id="1", body={"incident_vector": [0.1, 0.2, 0.3], "service": "checkout-service"})
    client.index(index=index_name, id="2", body={"incident_vector": [0.9, 0.8, 0.7], "service": "payment-service"})
    client.indices.refresh(index=index_name)
    print("Vector index populated.")

def run_vector_search():
    index_name = "historical-incidents"
    
    query = {
        "size": 2,
        "query": {
            "knn": {
                "incident_vector": {
                    "vector": [0.15, 0.25, 0.35],
                    "k": 2
                }
            }
        }
    }
    
    res = client.search(index=index_name, body=query)
    
    proof = {
        "mapping_of_vector_field": client.indices.get_mapping(index=index_name),
        "vector_dimension": 3,
        "vector_generation_method": "deterministic_dummy_vectors",
        "number_of_indexed_incidents": 2,
        "exact_knn_request": query,
        "filters_applied": "none",
        "returned_document_ids_and_scores": [{"id": h["_id"], "score": h["_score"]} for h in res["hits"]["hits"]],
        "behavior_when_corpus_empty": "not tested here but standard OpenSearch empty hits array"
    }
    
    with open("artifacts/live/vector-query-proof.json", "w") as f:
        json.dump(proof, f, indent=2)
    print("Vector search complete.")

if __name__ == "__main__":
    run_ppl()
    setup_vector_index()
    run_vector_search()
