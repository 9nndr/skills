import json
import os
import random
from datetime import datetime, timedelta

def generate_timestamp(base, minutes_offset):
    return (base + timedelta(minutes=minutes_offset)).isoformat() + "Z"

def generate_scenario(name, cause_type):
    base_time = datetime(2026, 8, 1, 2, 0, 0)
    records = []
    
    # Baseline
    for m in range(0, 10):
        records.append({
            "index": "traces-2026.08",
            "doc": {
                "@timestamp": generate_timestamp(base_time, m),
                "traceId": f"t-base-{m}",
                "service": "checkout-service",
                "duration_ms": random.randint(90, 110),
            }
        })
        
    # Incident
    for m in range(13, 25):
        doc = {
            "@timestamp": generate_timestamp(base_time, m),
            "traceId": f"t-inc-{m}",
            "service": "checkout-service",
            "duration_ms": random.randint(4800, 5200),
        }
        if cause_type == "dependency_latency":
            doc["external_call_ms"] = random.randint(4700, 5100)
        elif cause_type == "cpu_saturation":
            records.append({
                "index": "metrics-2026.08",
                "doc": {
                    "@timestamp": generate_timestamp(base_time, m),
                    "service": "checkout-service",
                    "cpu_usage_percent": random.randint(95, 100)
                }
            })
        elif cause_type == "connection_pool":
            # The distinguishing signal: requests actually wait on a saturated
            # pool, not just "duration_ms is high" -- and a WARN log records it,
            # mirroring how a real connection-pool exhaustion would surface.
            doc["pool_wait_ms"] = random.randint(4600, 5000)
            if m in (14, 18, 22):
                records.append({
                    "index": "logs-2026.08",
                    "doc": {
                        "@timestamp": generate_timestamp(base_time, m),
                        "service": "checkout-service",
                        "level": "WARN",
                        "message": "Connection pool exhausted: 0 available connections, requests queued."
                    }
                })
        elif cause_type == "deployment":
            # The distinguishing signal here isn't a field on the trace at all --
            # it's a deployment event landing just before the regression starts.
            pass
        elif cause_type == "insufficient_telemetry":
            # Missing fields intentionally
            pass

        records.append({"index": "traces-2026.08", "doc": doc})

    if cause_type == "deployment":
        records.append({
            "index": "deployments-2026.08",
            "doc": {
                "@timestamp": generate_timestamp(base_time, 12),
                "service": "checkout-service",
                "event": "deployment_completed",
                "version": "v2.3.0"
            }
        })

    out_dir = f"/Users/meta4ickal/opensearch-popperian-sre/scenarios/{name}"
    os.makedirs(out_dir, exist_ok=True)
    with open(f"{out_dir}/fixture.ndjson", "w") as f:
        for r in records:
            f.write(json.dumps({"index": {"_index": r["index"]}}) + "\n")
            f.write(json.dumps(r["doc"]) + "\n")

if __name__ == "__main__":
    generate_scenario("dependency_latency", "dependency_latency")
    generate_scenario("connection_pool_exhaustion", "connection_pool")
    generate_scenario("cpu_saturation", "cpu_saturation")
    generate_scenario("deployment_regression", "deployment")
    generate_scenario("insufficient_telemetry", "insufficient_telemetry")
