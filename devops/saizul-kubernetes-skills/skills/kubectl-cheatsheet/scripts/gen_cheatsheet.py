#!/usr/bin/env python3
"""Generate a kubectl troubleshooting cheatsheet for one workload, ready to paste.

Commands are filled in with your context, namespace, workload and container, quoted
safely, grouped by topic, and marked when they are not read-only. Nothing is executed.

Examples:
  gen_cheatsheet.py --namespace shop --kind deployment --name web --container app
  gen_cheatsheet.py -n shop -k statefulset --name db --topics logs,events,storage
  gen_cheatsheet.py -n shop --name web --read-only --format json
  gen_cheatsheet.py --list-topics

Exit codes: 0 = printed, 2 = invalid arguments.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys

KINDS = ("deployment", "statefulset", "daemonset", "job", "cronjob", "pod", "service")
DNS_RE = re.compile(r"^[a-z0-9]([-a-z0-9.]*[a-z0-9])?$")
CONTEXT_RE = re.compile(r"^[A-Za-z0-9_.:@/-]+$")
SELECTOR_RE = re.compile(r"^[A-Za-z0-9_.,=!/ ()-]+$")

TOPICS = {
    "overview": "What is running and what is wrong",
    "describe": "Describe objects and read conditions",
    "events": "Recent events, warnings first",
    "logs": "Container logs (current, previous, all pods)",
    "exec": "Shell and one-off commands inside a container",
    "debug": "Ephemeral debug containers and node debugging",
    "network": "Services, endpoints, DNS and port-forward",
    "rollout": "Rollout status, history, restart and undo",
    "resources": "CPU/memory usage, requests, limits, QoS",
    "scheduling": "Why a pod is Pending: nodes, taints, affinity",
    "storage": "PVCs, PVs, StorageClasses and mounts",
    "config": "ConfigMaps, Secrets (names only) and env",
    "rbac": "What a service account or user can do",
    "nodes": "Node health, pressure and drain",
}


def build(ctx: dict) -> list:
    """Return a list of {topic, title, command, mutating} entries."""
    q = shlex.quote
    base = "kubectl"
    if ctx.get("context"):
        base += f" --context {q(ctx['context'])}"
    ns = f"-n {q(ctx['namespace'])}"
    kind = ctx["kind"]
    name = ctx["name"]
    target = f"{kind}/{q(name)}" if name else f"{kind}/NAME"
    c = f" -c {q(ctx['container'])}" if ctx.get("container") else ""
    sel = ctx.get("selector")
    label = f"-l {q(sel)}" if sel else ""
    pods_of = f"{base} get pods {ns} {label}".rstrip() if sel else f"{base} get pods {ns}"
    pod = "POD"
    if kind == "pod" and name:
        pod = q(name)
    logs_target = target if kind in ("deployment", "statefulset", "daemonset", "job", "pod") else f"pod/{pod}"
    e = []

    def add(topic, title, command, mutating=False):
        e.append({"topic": topic, "title": title, "command": command, "mutating": mutating})

    add("overview", "Workload and its pods", f"{base} get {target} {ns} -o wide")
    add("overview", "Pods with node and IP", f"{pods_of} -o wide")
    add(
        "overview",
        "Pods that are not Running/Succeeded (whole namespace)",
        f"{base} get pods {ns} --field-selector=status.phase!=Running,status.phase!=Succeeded",
    )
    add(
        "overview",
        "Restart counts and last termination reason",
        f"{pods_of} -o 'custom-columns=NAME:.metadata.name,RESTARTS:.status.containerStatuses[*].restartCount,"
        "REASON:.status.containerStatuses[*].lastState.terminated.reason'",
    )
    add("describe", "Describe the workload (events at the bottom)", f"{base} describe {target} {ns}")
    add("describe", "Describe one pod", f"{base} describe pod {pod} {ns}")
    add(
        "describe",
        "Conditions as JSON",
        f"{base} get {target} {ns} -o jsonpath='{{range .status.conditions[*]}}{{.type}}={{.status}} {{.reason}}: {{.message}}{{\"\\n\"}}{{end}}'",
    )
    add(
        "events",
        "Warnings in the namespace, newest last",
        f"{base} get events {ns} --field-selector type=Warning --sort-by=.lastTimestamp",
    )
    add(
        "events",
        "Events for one object",
        f"{base} get events {ns} --field-selector involvedObject.name={q(name) if name else 'NAME'} --sort-by=.lastTimestamp",
    )
    add("events", "Watch events live", f"{base} get events {ns} --watch")
    add("logs", "Logs (first pod of the workload)", f"{base} logs {logs_target} {ns}{c} --tail=200")
    add("logs", "Logs of the previous (crashed) container", f"{base} logs {pod} {ns}{c} --previous --tail=200")
    add("logs", "Follow logs with timestamps", f"{base} logs {logs_target} {ns}{c} -f --timestamps --since=10m")
    if sel:
        add(
            "logs",
            "Logs from all pods of the selector",
            f"{base} logs {ns} {label}{c} --tail=50 --prefix --max-log-requests=10",
        )
    add("logs", "All containers of a pod", f"{base} logs {pod} {ns} --all-containers --tail=100")
    add("exec", "Open a shell", f"{base} exec -it {pod} {ns}{c} -- sh", True)
    add(
        "exec",
        "Show the environment variable names only",
        f"{base} exec {pod} {ns}{c} -- sh -c 'env | cut -d= -f1 | sort'",
        True,
    )
    add(
        "exec",
        "Check a local HTTP endpoint from inside",
        f"{base} exec {pod} {ns}{c} -- wget -qO- http://127.0.0.1:8080/healthz",
        True,
    )
    add(
        "debug",
        "Ephemeral debug container sharing the process namespace",
        f"{base} debug -it {pod} {ns} --image=busybox:1.36 --target={q(ctx['container']) if ctx.get('container') else 'CONTAINER'}",
        True,
    )
    add(
        "debug",
        "Copy of the pod with a different command (original untouched)",
        f"{base} debug {pod} {ns} -it --copy-to={pod}-debug --container={q(ctx['container']) if ctx.get('container') else 'CONTAINER'} -- sh",
        True,
    )
    add("debug", "Debug a node (host filesystem at /host)", f"{base} debug node/NODE -it --image=busybox:1.36", True)
    add("network", "Services and their selectors", f"{base} get svc {ns} -o wide")
    add(
        "network",
        "Endpoints behind a Service (empty = selector or readiness problem)",
        f"{base} get endpointslices {ns} -l kubernetes.io/service-name=SERVICE",
    )
    add(
        "network",
        "Port-forward to the workload",
        f"{base} port-forward {target if kind != 'cronjob' else 'pod/' + pod} {ns} 8080:8080",
    )
    add(
        "network",
        "DNS lookup from a throwaway pod",
        f"{base} run dns-test {ns} --rm -it --restart=Never --image=busybox:1.36 -- nslookup SERVICE",
        True,
    )
    add("network", "NetworkPolicies that may block traffic", f"{base} get networkpolicy {ns}")
    if kind in ("deployment", "statefulset", "daemonset"):
        add("rollout", "Rollout status", f"{base} rollout status {target} {ns} --timeout=120s")
        add("rollout", "Rollout history", f"{base} rollout history {target} {ns}")
        add("rollout", "Show one revision", f"{base} rollout history {target} {ns} --revision=N")
        add("rollout", "Diff local manifest against the cluster", f"{base} diff -f MANIFEST.yaml {ns}")
        add("rollout", "Restart pods (rolling)", f"{base} rollout restart {target} {ns}", True)
        add("rollout", "Roll back to the previous revision", f"{base} rollout undo {target} {ns}", True)
        add("rollout", "Roll back to a specific revision", f"{base} rollout undo {target} {ns} --to-revision=N", True)
    add("resources", "Live usage per container", f"{base} top pod {ns} --containers" + (f" {label}" if sel else ""))
    add(
        "resources",
        "Requests and limits per container",
        f"{base} get {target} {ns} -o jsonpath='{{range .spec.template.spec.containers[*]}}{{.name}}: {{.resources}}{{\"\\n\"}}{{end}}'"
        if kind in ("deployment", "statefulset", "daemonset", "job")
        else f"{base} get pod {pod} {ns} -o jsonpath='{{range .spec.containers[*]}}{{.name}}: {{.resources}}{{\"\\n\"}}{{end}}'",
    )
    add("resources", "QoS class of a pod", f"{base} get pod {pod} {ns} -o jsonpath='{{.status.qosClass}}'")
    add("resources", "Namespace quotas and limit ranges", f"{base} describe resourcequota,limitrange {ns}")
    add(
        "scheduling",
        "Scheduler message for a Pending pod",
        f"{base} get pod {pod} {ns} -o jsonpath='{{.status.conditions[?(@.type==\"PodScheduled\")].message}}'",
    )
    add("scheduling", "Allocatable vs requested per node", f"{base} describe nodes | grep -A 8 'Allocated resources'")
    add(
        "scheduling",
        "Node labels and taints",
        f"{base} get nodes -L topology.kubernetes.io/zone,kubernetes.io/arch -o wide && {base} get nodes -o custom-columns=NAME:.metadata.name,TAINTS:.spec.taints",
    )
    add("storage", "PVCs and their status", f"{base} get pvc {ns}")
    add("storage", "Why a PVC is Pending", f"{base} describe pvc PVC {ns}")
    add("storage", "StorageClasses (default, binding mode)", f"{base} get storageclass")
    add("storage", "VolumeAttachments (stuck attach/detach)", f"{base} get volumeattachments")
    add("config", "ConfigMaps and Secrets (names only)", f"{base} get configmap,secret {ns}")
    add(
        "config",
        "Keys of a Secret without values",
        f"{base} get secret SECRET {ns} -o jsonpath='{{.data}}' | tr ',' '\\n' | cut -d: -f1",
    )
    add(
        "config",
        "Which ConfigMaps/Secrets the workload references",
        f"{base} get {target} {ns} -o yaml | grep -E 'configMap|secret(Ref|KeyRef|Name)' -A2",
    )
    sa = f"system:serviceaccount:{ctx['namespace']}:{ctx.get('service_account') or 'SERVICEACCOUNT'}"
    add("rbac", "Everything a service account can do here", f"{base} auth can-i --list {ns} --as={q(sa)}")
    add("rbac", "Can it read secrets?", f"{base} auth can-i get secrets {ns} --as={q(sa)}")
    add("rbac", "Bindings in the namespace", f"{base} get rolebindings {ns} -o wide")
    add("nodes", "Node status and versions", f"{base} get nodes -o wide")
    add("nodes", "Pressure conditions", f"{base} describe node NODE | grep -E 'Pressure|Ready'")
    add("nodes", "Pods on one node", f"{base} get pods -A --field-selector spec.nodeName=NODE -o wide")
    add("nodes", "Cordon a node (no new pods)", f"{base} cordon NODE", True)
    add(
        "nodes",
        "Drain a node (evicts pods, respects PDBs)",
        f"{base} drain NODE --ignore-daemonsets --delete-emptydir-data",
        True,
    )
    return e


def render_md(entries, ctx, topics) -> str:
    who = f"{ctx['kind']}/{ctx['name'] or 'NAME'}" + (
        f" (container {ctx['container']})" if ctx.get("container") else ""
    )
    lines = [f"# kubectl cheatsheet: {who} in namespace {ctx['namespace']}", ""]
    if ctx.get("context"):
        lines += [f"Context: `{ctx['context']}`", ""]
    lines += [
        "Placeholders in CAPITALS (POD, NODE, SERVICE, N) need a real value. Get POD from the first",
        "command under Overview. Commands marked **not read-only** change the cluster or run",
        "something inside a pod: run them only with a confirmed reason.",
        "",
    ]
    for topic in topics:
        group = [x for x in entries if x["topic"] == topic]
        if not group:
            continue
        lines += [f"## {topic.capitalize()}: {TOPICS[topic]}", ""]
        for x in group:
            mark = " - **not read-only**" if x["mutating"] else ""
            lines += [f"{x['title']}{mark}", "", "```bash", x["command"], "```", ""]
    return "\n".join(lines).rstrip() + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Generate a kubectl troubleshooting cheatsheet for one workload.")
    p.add_argument("--namespace", "-n", default="default")
    p.add_argument("--kind", "-k", default="deployment", choices=KINDS)
    p.add_argument("--name", help="workload or pod name")
    p.add_argument("--container", "-c", help="container name")
    p.add_argument("--selector", "-l", help="label selector for the pods, e.g. app.kubernetes.io/name=web")
    p.add_argument("--context", help="kubeconfig context to pin in every command")
    p.add_argument("--service-account", help="service account for the rbac topic")
    p.add_argument("--topics", help=f"comma list (default all): {','.join(TOPICS)}")
    p.add_argument("--read-only", action="store_true", help="omit commands that change the cluster or run in pods")
    p.add_argument("--format", choices=("md", "json"), default="md")
    p.add_argument("--list-topics", action="store_true")
    args = p.parse_args(argv)
    if args.list_topics:
        for t, d in TOPICS.items():
            print(f"{t:12} {d}")
        return 0
    for label, value in (
        ("namespace", args.namespace),
        ("name", args.name),
        ("container", args.container),
        ("service-account", args.service_account),
    ):
        if value is not None and (len(value) > 253 or not DNS_RE.match(value)):
            print(f"error: --{label} {value!r} is not a valid Kubernetes name", file=sys.stderr)
            return 2
    if args.context and not CONTEXT_RE.match(args.context):
        print("error: --context contains unexpected characters", file=sys.stderr)
        return 2
    if args.selector and not SELECTOR_RE.match(args.selector):
        print("error: --selector contains unexpected characters", file=sys.stderr)
        return 2
    topics = list(TOPICS)
    if args.topics:
        topics = [t.strip() for t in args.topics.split(",") if t.strip()]
        bad = [t for t in topics if t not in TOPICS]
        if bad:
            print(f"error: unknown topic(s): {', '.join(bad)} (see --list-topics)", file=sys.stderr)
            return 2
    ctx = {
        "namespace": args.namespace,
        "kind": args.kind,
        "name": args.name,
        "container": args.container,
        "selector": args.selector,
        "context": args.context,
        "service_account": args.service_account,
    }
    entries = [x for x in build(ctx) if x["topic"] in topics and not (args.read_only and x["mutating"])]
    if args.format == "json":
        print(json.dumps({"target": ctx, "commands": entries}, indent=2))
    else:
        sys.stdout.write(render_md(entries, ctx, topics))
    return 0


if __name__ == "__main__":
    sys.exit(main())
