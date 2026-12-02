# Incidencia: pc-ventas y pc-admin sin IPv4 tras instalar el escritorio (1-dic-2026 ~21:35 CST)

## Síntoma
- El script 50 se detuvo en el agente de `pc-ventas`: `cloud-init status --wait` por SSH devolvió **255**
  (transporte), no un fallo de Wazuh. El log dice: `cloud-init no terminó en pc-ventas (rc=255)`.
- Por consola serie (`virsh console`), `enp1s0` y `enp2s0` estaban UP pero **solo con fe80:: (IPv6)**. Sin IPv4
  en la NIC de laboratorio ni en la de aprovisionamiento. Mismo estado en `pc-admin` (3 NICs).
- `cloud-init status: done`, sin `apt`/`dpkg` activos, sin reinicio (uptime ~30 min).

## Diagnóstico
- `/etc/netplan/50-cloud-init.yaml` era correcto (`renderer: NetworkManager`, direcciones estáticas por MAC,
  ruta por defecto 192.168.20.1). `netplan get` lo confirmaba.
- Pero `nmcli device` mostraba `enp1s0/enp2s0: unmanaged` y `networkctl` también `unmanaged`: tras instalar
  `ubuntu-desktop-minimal` (que trae NetworkManager) la configuración generada en el arranque no estaba aplicada.

## Corrección
- `sudo netplan apply` en cada VM (por consola serie, usuario `pc-ventas` / `vboxuser`).
- Resultado inmediato:
  - pc-ventas: `192.168.20.11/24` (lab) y `192.168.58.31/24` (prov).
  - pc-admin: `192.168.20.10/24` (lab), `192.168.57.10/24` (mgmt), `192.168.58.30/24` (prov); `ip_forward=0`.
- **Persistencia comprobada** reiniciando `pc-ventas` (`systemctl reboot`): volvió por SSH a los 180 s con ambas
  IPv4 puestas sin intervención. (`pc-admin` no se reinició; su `/etc/netplan` es del mismo tipo. Se comprobará
  con el reinicio que haga `--retirar-prov` solo si la NIC prov no admite hot-unplug, o con una comprobación
  explícita antes de las pruebas P01–P11.)

## Lección aprendida
- Tras instalar el escritorio, comprobar IPv4 antes de dar por buena la etapa; si falta, `netplan apply`.
- El script 50 debería esperar por SSH con reintentos y distinguir `255` (sin ruta) de fallo real.
- El usuario de `pc-admin` es `vboxuser` y el de `pc-ventas` es `pc-ventas` (ver `30-redes-y-vms.sh`).
