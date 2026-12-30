from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "k8s/adguard.yaml"


def documents():
    return [item for item in yaml.safe_load_all(MANIFEST.read_text()) if item]


def test_dns_is_pinned_to_dgx3_and_tolerates_taints_a_hard_pin_needs():
    deployment = next(
        d for d in documents() if d["kind"] == "Deployment" and d["metadata"]["name"] == "adguard"
    )
    spec = deployment["spec"]["template"]["spec"]
    assert spec["nodeSelector"] == {"kubernetes.io/hostname": "dgx3"}
    tolerations = {(t["key"], t["operator"], t.get("value"), t["effect"]) for t in spec["tolerations"]}
    assert ("dedicated", "Equal", "llm", "NoSchedule") in tolerations
    assert ("node.kubernetes.io/disk-pressure", "Exists", None, "NoSchedule") in tolerations
    assert ("node.kubernetes.io/memory-pressure", "Exists", None, "NoSchedule") in tolerations
    host_paths = {v["name"]: v["hostPath"]["path"] for v in spec["volumes"] if "hostPath" in v}
    assert host_paths == {"config": "/var/lib/adguard/conf", "data": "/var/lib/adguard/work"}


def test_dns_vip_comes_from_the_dedicated_pool_announced_by_dgx3():
    service = next(
        d for d in documents() if d["kind"] == "Service" and d["metadata"]["name"] == "adguard-dns"
    )
    annotations = service["metadata"]["annotations"]
    assert annotations["metallb.io/loadBalancerIPs"] == "192.168.50.241"
    assert annotations["metallb.io/address-pool"] == "dns-pool"
    # Cluster (INFRA-1828): los nodos sin endpoint local, como el subnet router de
    # Tailscale en x86, tienen que poder DNATear las consultas hacia el pod de dgx3.
    assert service["spec"]["externalTrafficPolicy"] == "Cluster"
    # A NodePort bypasses UFW and exposed AdGuard to the internet on the OVH nodes.
    assert service["spec"]["allocateLoadBalancerNodePorts"] is False
    assert all("nodePort" not in port for port in service["spec"]["ports"])
