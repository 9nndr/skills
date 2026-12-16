import os
import json
import warnings
from opensearchpy import OpenSearch, helpers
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

def ingest_scenarios():
    scenarios_dir = "scenarios"
    scenarios = [d for d in os.listdir(scenarios_dir) if os.path.isdir(os.path.join(scenarios_dir, d))]
    
    total_docs = 0
    total_success = 0
    failed_docs = 0
    earliest = "9999-99-99"
    latest = "0000-00-00"
    signals = {"traces": 0, "logs": 0, "metrics": 0, "deployments": 0}
    
    for scenario in scenarios:
        fixture_path = os.path.join(scenarios_dir, scenario, "fixture.ndjson")
        # db_lock fixture is named db_lock_fixture.ndjson
        if scenario == "db_lock":
            fixture_path = os.path.join(scenarios_dir, scenario, "db_lock_fixture.ndjson")
            
        if not os.path.exists(fixture_path):
            continue
            
        with open(fixture_path, "r") as f:
            lines = f.readlines()
            
        actions = []
        for i in range(0, len(lines), 2):
            if i+1 >= len(lines):
                break
            try:
                meta = json.loads(lines[i])
                doc = json.loads(lines[i+1])
                idx = meta["index"]["_index"]

                # Signal counts
                if "traces" in idx: signals["traces"] += 1
                if "logs" in idx: signals["logs"] += 1
                if "metrics" in idx: signals["metrics"] += 1
                if "deployments" in idx: signals["deployments"] += 1
                
                # Time bounds
                if "@timestamp" in doc:
                    if doc["@timestamp"] < earliest: earliest = doc["@timestamp"]
                    if doc["@timestamp"] > latest: latest = doc["@timestamp"]
                
                actions.append({
                    "_index": idx,
                    "_source": doc
                })
                total_docs += 1
            except Exception as e:
                print(f"Error parsing line {i}: {e}")
                
        if actions:
            success, failed = helpers.bulk(client, actions, stats_only=True)
            total_success += success
            failed_docs += failed
            print(f"Ingested {success} docs for scenario {scenario}")

    client.indices.refresh(index="_all")
    
    summary = {
        "generated_documents": total_docs,
        "successfully_indexed": total_success,
        "failed_ingestion": failed_docs,
        "earliest_timestamp": earliest,
        "latest_timestamp": latest,
        "signals": signals
    }
    
    os.makedirs("artifacts/live", exist_ok=True)
    with open("artifacts/live/ingestion-summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    # Save index mappings
    mappings = client.indices.get_mapping(index="traces-*,logs-*,metrics-*,deployments-*")
    with open("artifacts/live/index-mappings.json", "w") as f:
        json.dump(mappings, f, indent=2)
        
    with open("artifacts/live/signal-coverage.json", "w") as f:
        json.dump(signals, f, indent=2)

if __name__ == "__main__":
    ingest_scenarios()
