import os
import json
import time
from opensearchpy import OpenSearch
import warnings
from urllib3.exceptions import InsecureRequestWarning

# Suppress insecure warning for localhost self-signed cert
warnings.simplefilter('ignore', InsecureRequestWarning)

# Ensure artifacts directory exists
os.makedirs("artifacts/live", exist_ok=True)

OPENSEARCH_USER = os.environ.get("OPENSEARCH_USER", "admin")
OPENSEARCH_PASSWORD = os.environ.get("OPENSEARCH_PASSWORD", "S3cur3!P@ssw0rd99")

# Connect to OpenSearch
client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=(OPENSEARCH_USER, OPENSEARCH_PASSWORD),
    use_ssl=True,
    verify_certs=False
)

# Wait for health
print("Waiting for OpenSearch to become available...")
for _ in range(60):
    try:
        if client.ping():
            break
    except:
        pass
    time.sleep(2)

print("OpenSearch is available.")

# 1. Cluster info
info = client.info()
with open("artifacts/live/cluster-info.json", "w") as f:
    json.dump(info, f, indent=2)
print("Saved cluster-info.json")

# 2. Plugin list
plugins = client.cat.plugins(format="json")
with open("artifacts/live/plugin-list.json", "w") as f:
    json.dump(plugins, f, indent=2)
print("Saved plugin-list.json")

# 3. Cluster health
health = client.cluster.health()
with open("artifacts/live/cluster-health.json", "w") as f:
    json.dump(health, f, indent=2)
print("Saved cluster-health.json")

print("Cluster capability checks complete.")
