import json
import random
from datetime import datetime, timedelta

def generate_timestamp(base, minutes_offset):
    dt = base + timedelta(minutes=minutes_offset)
    return dt.isoformat() + "Z"

def generate_fixture():
    base_time = datetime(2026, 8, 1, 2, 0, 0)
    records = []
    
    # 1. Deployment Event (at 2:10 AM)
    records.append({
        "index": "deployments-2026.08",
        "doc": {
            "@timestamp": generate_timestamp(base_time, 10),
            "service": "checkout-service",
            "event": "deployment_completed",
            "version": "v1.4.2"
        }
    })

    # Baseline (2:00 - 2:10)
    for m in range(0, 10):
        # Traces (Normal latency ~100ms, DB span ~20ms)
        records.append({
            "index": "traces-2026.08",
            "doc": {
                "@timestamp": generate_timestamp(base_time, m),
                "traceId": f"t-base-{m}",
                "service": "checkout-service",
                "duration_ms": random.randint(90, 110),
                "db_span_duration_ms": random.randint(15, 25)
            }
        })
        # Metrics (CPU ~40%)
        records.append({
            "index": "metrics-2026.08",
            "doc": {
                "@timestamp": generate_timestamp(base_time, m),
                "service": "checkout-service",
                "cpu_usage_percent": random.randint(35, 45)
            }
        })

    # Incident Window (2:13 - 2:25)
    # The cause: DB lock wait times spike
    for m in range(13, 25):
        # Traces: Total latency spikes to 5000ms, entirely in DB span (4900ms)
        records.append({
            "index": "traces-2026.08",
            "doc": {
                "@timestamp": generate_timestamp(base_time, m),
                "traceId": f"t-inc-{m}",
                "service": "checkout-service",
                "duration_ms": random.randint(4800, 5200),
                "db_span_duration_ms": random.randint(4700, 5100)
            }
        })
        
        # Distractor 1: CPU briefly rises because requests queue (only at min 13-15)
        cpu = random.randint(85, 95) if m in [13, 14, 15] else random.randint(35, 45)
        records.append({
            "index": "metrics-2026.08",
            "doc": {
                "@timestamp": generate_timestamp(base_time, m),
                "service": "checkout-service",
                "cpu_usage_percent": cpu
            }
        })
        
        # Distractor 2: connection-pool warnings appear downstream
        if m in [15, 18, 22]:
            records.append({
                "index": "logs-2026.08",
                "doc": {
                    "@timestamp": generate_timestamp(base_time, m),
                    "service": "checkout-service",
                    "level": "WARN",
                    "message": "Connection pool approaching capacity due to blocked threads."
                }
            })
            
        # Distractor 3: one unrelated network timeout
        if m == 17:
            records.append({
                "index": "logs-2026.08",
                "doc": {
                    "@timestamp": generate_timestamp(base_time, m),
                    "service": "payment-gateway",
                    "level": "ERROR",
                    "message": "Network timeout calling external provider."
                }
            })
            
    # Write as bulk NDJSON
    with open("db_lock_fixture.ndjson", "w") as f:
        for r in records:
            f.write(json.dumps({"index": {"_index": r["index"]}}) + "\n")
            f.write(json.dumps(r["doc"]) + "\n")

if __name__ == "__main__":
    generate_fixture()
    print("Generated db_lock_fixture.ndjson")
