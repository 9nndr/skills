# Measurement trace formats

The bundled `scripts/trace-stats.py` reads numeric CSV with exact headers. Pass `--json` for machine-readable summaries and `--verbose --limit 20` to include more evidence. Both modes keep raw line numbers for relevant observations.

- `latency /path/latency.csv` expects the single header `latency_us` and a nonnegative integer microsecond measurement on each subsequent line. The tool sorts at most one million samples and reports nearest-rank p50, p90, p95 and p99, mean and population standard deviation. Convert run-time counters with verified clock and wrap handling before using it. An observed tail or maximum does not bound future latency.
- `packets /path/rx.csv --first-seq 100 --sent 1000 --window-ms 1000` expects `seq,payload_bytes` sorted by unwrapped sequence number. Declare the contiguous send interval and a matched receive time window. Duplicate successful arrivals count once for payload goodput, which is unique payload bits divided by window duration. Missing sequence IDs count as loss and are grouped into gaps. Tail gaps have no next row. Keep original packet ordering separately for reordering and jitter. Capture loss, replay, incomplete windows, duplicate payload differences and stream mixing can invalidate the inference.

These commands analyze authorized offline measurements. They neither load pcap payloads nor create network traffic. Compare equivalent workloads, timebases and observation boundaries before claiming improvement.
