# Checklist de la demo (Infraestructura)

> 🕓 **Histórico (laptop con VirtualBox).** La **estructura** del checklist (encendido escalonado, verificación, qué mostrar, apagado ordenado) sigue siendo buena práctica. Los pasos concretos para el laboratorio **vigente** están en [laboratorio/acceso-y-operacion.md §4](../laboratorio/acceso-y-operacion.md#4-encendido-apagado-y-respaldos): encendido con `30-redes-y-vms.sh --arrancar-escalonado` y apagado con `virsh shutdown`. Las máquinas **no** encienden solas tras reiniciar `vm-citelis`.

> Responsable: Abraham. El laboratorio debe estar **encendido y en vivo 20-30 min antes** de la presentación. Sin contraseñas en este archivo.
>
> **Nota del 2026-12-01:** ese día las VMs se borraron de la laptop de Abraham. Esta checklist aplica cuando el laboratorio se reconstruya (ver `red/retomar-desde-otro-equipo.md`, camino B).

## 1. Antes de encender

- [ ] Laptop **conectada al cargador** (en el encendido anterior bajó de 97 % a 37 % en ~25 min).
- [ ] Cerrar lo que no se necesite en Windows: las 5 VMs suman ~20 GB de RAM de 32 GB (ver `servidores.md`).
- [ ] VirtualBox abierto; snapshots disponibles (`reglas-base`, `wazuh-instalado-con-agente`, `citelis-instalado-con-agente`).

## 2. Encendido escalonado (una por una, sin apurarse)

Encender la siguiente solo cuando la anterior ya muestre su login.

| Orden | VM | Listo cuando... |
|---|---|---|
| 1 | `fw-citelis` | la consola muestra LAN 192.168.20.1, SERVIDORES 192.168.10.1 y WAN 10.0.2.15 |
| 2 | `srv-wazuh` | aparece `srv-wazuh login:` |
| 3 | `srv-citelis` | aparece `srv-citelis login:` |
| 4 | `pc-ventas` | carga el escritorio |
| 5 | `pc-admin` | carga el escritorio (la más lenta: ~4-6 min hasta el login y ~5 min más hasta el escritorio, según la bitácora) |

## 3. Verificación (todo en verde antes de empezar)

a) En `srv-wazuh`: `sudo systemctl is-active wazuh-manager` debe decir `active`. Si dice `failed`: `sudo systemctl restart wazuh-manager`.
b) En `srv-wazuh`: `sudo /var/ossec/bin/agent_control -l` debe listar `srv-citelis` (001), `pc-ventas` (002) y `pc-admin` (003) en **Active**. Justo después de un reinicio del manager salen `Disconnected` unos instantes.
c) Desde `pc-admin` (Firefox es snap y tarda en abrir): dashboard `https://192.168.10.10` (usuario `admin`; la contraseña la tiene Abraham) con los 3 agentes **Active**.
d) Panel del firewall desde `pc-admin`: `https://192.168.20.1`.

## 4. Qué se muestra en vivo

1. Diagrama de red: `red/diagrama-red.png`.
2. Reglas y alias: Firewall → Rules (LAN y SERVIDORES) y Firewall → Aliases; detalle en `red/reglas-firewall.md`.
3. Pruebas de filtrado, permitidas contra bloqueadas (tabla en `red/servidores.md`, sección "Estado de las pruebas").
4. Bloqueos en tiempo real: Firewall → Log Files → **Live View**, filtrando por acción `block`, mientras se lanza una prueba bloqueada desde `pc-ventas`.
5. Dashboard de Wazuh con los 3 agentes Active.
6. `sudo ufw status` en cada host (cuando `ufw` ya esté aplicado, ver `red/segmentacion.md`, sección 4).

## 5. Si algo falla

| Síntoma | Qué hacer |
|---|---|
| `wazuh-manager` en `failed` o `agent_control` con "Error querying Wazuh DB" | `sudo systemctl restart wazuh-manager` y volver a listar agentes |
| VM con pantalla negra | Clic dentro de la ventana, esperar ~30 s; si sigue, Máquina → Reiniciar |
| Un cliente no resuelve nombres | Revisar `/usr/local/etc/unbound.opnsense.d/fwd.conf` en el firewall (reenvío a `10.0.2.3`) y `configctl unbound restart` |
| Algo quedó bloqueado por `ufw` | Desde la consola de VirtualBox: `sudo ufw disable` |
| El teclado del host no llega a la VM | Teclado de software de VirtualBox (Entrada → Teclado) y pausas de 1 s; verificar con zoom antes de Enter |

## 6. Apagado ordenado (ACPI, Máquina → Stop → Shut Down)

`pc-ventas`, `pc-admin`, `srv-citelis`, `srv-wazuh` y al final `fw-citelis`.

## 7. Ensayo

Hacer **un ensayo completo** antes de la demo: encender escalonado, verificar la sección 3, correr las pruebas, mostrar Live View y el dashboard, y apagar. Anotar aquí los resultados.

| Fecha | Tiempo hasta tener todo listo | Problemas | Qué se ajustó |
|---|---|---|---|
| (pendiente) | | | |
