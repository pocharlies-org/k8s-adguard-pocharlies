# k8s-adguard-pocharlies

AdGuard Home — DNS LAN con rewrites *.lan.e-dani.com → 192.168.50.240

## Cluster
- **Master**: x86 ubuntu (192.168.50.142), k3s v1.32.5
- **Workers**: nvidia-dgx (dgx1 ARM64), gx10-ec3d (dgx2 ARM64), sauvage (WireGuard edge)

## GitOps
Gestionado por ArgoCD desde [k8s-gitops-pocharlies](https://github.com/pocharlies/k8s-gitops-pocharlies).

## Dónde corre
- **DNS desde 2026-12-16 (DNS-DGX3): nodo `dgx3`** (LAN 192.168.50.143, con SAI). El x86 `ubuntu` tuvo reinicios
  sucios el 10, 11, 14 y 16-12. La VIP `192.168.50.241` (Service `adguard-dns`, pool MetalLB `dns-pool`) se anuncia
  solo desde dgx3; los datos están en `hostPath /var/lib/adguard/{conf,work}` de dgx3. La copia que queda en
  `ubuntu` es solo para vuelta atrás.
