# kubectl one-liners

All read-only unless marked **change**.

## Finding things

```bash
kubectl get all -n NS                                          # not really all: no configmaps, secrets, ingresses
kubectl api-resources --namespaced=true --verbs=list -o name | xargs -n1 kubectl get -n NS --ignore-not-found --show-kind -o name
kubectl get pods -A --field-selector=status.phase!=Running,status.phase!=Succeeded
kubectl get pods -A --sort-by='.status.containerStatuses[0].restartCount' | tail
kubectl get pods -n NS -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].image}{"\n"}{end}'
kubectl get pod POD -n NS -o jsonpath='{.metadata.ownerReferences[0].kind}/{.metadata.ownerReferences[0].name}'
```

## Output formats

```bash
kubectl get deploy -n NS -o wide
kubectl get deploy NAME -n NS -o yaml | less
kubectl get pods -n NS -o custom-columns='NAME:.metadata.name,NODE:.spec.nodeName,IP:.status.podIP'
kubectl get pods -n NS -L app.kubernetes.io/version            # label as a column
kubectl explain deployment.spec.strategy.rollingUpdate         # field docs offline from the API
```

## Events

```bash
kubectl events -n NS --types=Warning                           # kubectl 1.26+
kubectl get events -n NS --sort-by=.lastTimestamp | tail -30
kubectl get events -A --field-selector reason=FailedScheduling
```

## Logs

```bash
kubectl logs deploy/NAME -n NS --all-containers --since=1h
kubectl logs -n NS -l app.kubernetes.io/name=NAME --prefix --tail=20 --max-log-requests=20
kubectl logs POD -n NS -c C --previous
kubectl logs job/NAME -n NS
```

## Inside a pod (**change**: runs commands in the container)

```bash
kubectl exec -it POD -n NS -c C -- sh
kubectl exec POD -n NS -- cat /etc/resolv.conf
kubectl debug -it POD -n NS --image=nicolaka/netshoot --target=C         # ephemeral container
kubectl cp NS/POD:/tmp/heap.hprof ./heap.hprof -c C                       # copy out
```

## Networking

```bash
kubectl get svc,endpointslices -n NS
kubectl get ingress -A
kubectl port-forward svc/NAME -n NS 8080:80                    # local only; Ctrl-C to stop
kubectl run curl -n NS --rm -it --restart=Never --image=curlimages/curl -- curl -sv http://NAME.NS.svc:80/   # change
```

## Resources

```bash
kubectl top nodes
kubectl top pod -n NS --containers --sort-by=memory
kubectl describe node NODE | sed -n '/Allocated resources/,/Events/p'
kubectl get pods -n NS -o custom-columns='NAME:.metadata.name,QOS:.status.qosClass'
```

## Contexts

```bash
kubectl config get-contexts
kubectl config current-context
kubectl --context CTX get nodes             # pin a context per command instead of switching
```

## Changes (**change**, confirm first)

```bash
kubectl apply --dry-run=server -f file.yaml   # read-only preview; validates with admission
kubectl diff -f file.yaml                     # read-only preview
kubectl apply -f file.yaml
kubectl scale deploy/NAME -n NS --replicas=3
kubectl rollout restart deploy/NAME -n NS
kubectl set image deploy/NAME C=repo/app:1.2.3 -n NS
kubectl delete pod POD -n NS                  # the controller recreates it
kubectl cordon NODE && kubectl drain NODE --ignore-daemonsets --delete-emptydir-data
```
