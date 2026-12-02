# Retomar el laboratorio desde otro equipo (Infraestructura)

> 🕓 **Histórico: describe el laboratorio de la laptop de Abraham (VirtualBox), que ya se desmontó.** Para retomar el laboratorio **vigente** (Scaleway, KVM/libvirt) empieza por [laboratorio/README.md](../laboratorio/README.md), [laboratorio/acceso-y-operacion.md](../laboratorio/acceso-y-operacion.md) y [INDICE.md](../INDICE.md). La sección 7 (flujo de trabajo con el repositorio) sigue siendo útil.

> **Última actualización:** 2026-12-01, 13:10 · **Responsable:** Abraham (Infraestructura) · **Evaluación:** miércoles 2 de diciembre de 2026.
> **Sin contraseñas en este archivo.** Todo lo que aquí aparece se verificó el 2026-12-01 en la laptop de Abraham (VirtualBox 7.2.22, Windows 11).

> **ATENCIÓN, actualización del 2026-12-01 (tarde): las VMs de la laptop de Abraham se borraron**, por decisión de Abraham, junto con las ISOs e instaladores de `C:\Lab-Citelis`. Se apagaron las 5 VMs y se eliminaron con `VBoxManage unregistervm <vm> --delete`; el port-forward `panel-opnsense` desapareció con ellas. **Ya no existe el camino A** (no hay carpeta `VMs` que mover) y no hay `.ova` ni otra copia: para tener laboratorio hay que **reconstruirlo (camino B)**, varias horas. Las secciones 0, 1, 3 y 6 describen el estado **anterior** al borrado y sirven como especificación de lo que hay que volver a montar. La ISO de Ubuntu Server 26.04.1 sigue en `Descargas`; las demás se vuelven a descargar (sección 2). Siguen existiendo este repositorio y `C:\Lab-Citelis\Documentacion`.

## 0. Resumen de 30 segundos

a) Todo el laboratorio vive **en la laptop de Abraham**, en `C:\Lab-Citelis`. El repositorio solo tiene la **documentación**; las VMs (93.4 GB) **no** están en el repo.
b) Hay dos caminos para retomar en otro equipo: **A) mover las VMs** copiando su carpeta (rápido) o **B) reconstruir desde cero** con esta documentación (horas).
c) **Riesgo importante:** los respaldos `.ova` se descartaron por decisión del 2026-12-01, así que hoy **no existe ninguna copia de las VMs fuera de la laptop**. Si la laptop falla, solo queda el camino B. Una copia de la carpeta `VMs` en un disco externo (camino A) no es un `.ova` y cubre ese riesgo.
d) Lo que falta para cerrar el proyecto está en la sección 6.

## 1. Estado al 2026-12-01, 13:10

### Máquinas virtuales

| VM | Rol | SO | IP | RAM / CPU / Disco | Red de VirtualBox | Snapshot actual |
|---|---|---|---|---|---|---|
| `fw-citelis` | Firewall / router | OPNsense 26.7 | WAN 10.0.2.15 (em0) · SERVIDORES 192.168.10.1 (em1) · LAN 192.168.20.1 (em2) | 2048 MB / 1 / 16 GB | Adaptador 1 NAT, 2 `red-servidores`, 3 `red-lan` (Intel PRO/1000 MT Desktop) | `reglas-base` |
| `srv-wazuh` | Wazuh 4.14.11 (manager + indexer + dashboard) | Ubuntu Server 26.04.1 | 192.168.10.10/24 | 8192 MB / 4 / 60 GB | `red-servidores` | `wazuh-instalado-con-agente` |
| `srv-citelis` | Servidor de la empresa (ERP de Edgar) + agente | Ubuntu Server 26.04.1 | 192.168.10.20/24 | 4096 MB / 2 / 40 GB | `red-servidores` | `citelis-instalado-con-agente` |
| `pc-admin` | Equipo del administrador + agente | Ubuntu Desktop 24.04.5 | 192.168.20.10/24 | 3072 MB / 1 / 25 GB | `red-lan` | ninguno |
| `pc-ventas` | Equipo de ventas + agente | Ubuntu Desktop 24.04.5 | 192.168.20.11/24 | 3072 MB / 2 / 25 GB | `red-lan` | ninguno |

Total: **20 480 MB de RAM** asignados. Gateway y DNS de los servidores: `192.168.10.1`; de los clientes: `192.168.20.1`.

Usuarios (las contraseñas **no** están en el repo y las conoce solo Abraham): `fw-citelis` → `root` (se restableció en modo de un solo usuario); servidores → `admincitelis`; `pc-admin` → `vboxuser`; `pc-ventas` → `pc-ventas` (equipo `pc-ventas-vm`); dashboard de Wazuh → `admin`.

### Agentes Wazuh (última lectura de `agent_control -l`, ~12:45)

| ID | Nombre | Estado |
|---|---|---|
| 000 | `srv-wazuh` (manager) | Active/Local |
| 001 | `srv-citelis` | Active |
| 002 | `pc-ventas` | Active |
| 003 | `pc-admin` | **Pending** |

### Pruebas de filtrado (detalle en `servidores.md`)

| # | Estado |
|---|---|
| 2, 4, 5, 6, 9, 10 | OK, con evidencia en `red/evidencias/` (2, 4, 5, 6 y 10) |
| 1, 3, 8 | Pendientes: necesitan sesión en `pc-admin` (1 y 3) y en `srv-citelis` (8) |
| 7 | Pendiente: depende del ERP de Edgar |
| 11 | Parcial: faltan `pc-admin` Active y verlo en el dashboard |

### Dónde se quedaron las acciones (cuando se pidió cancelar, ~13:10)

- `pc-admin`: se reinició a las 12:53 por pantalla de bloqueo atascada (la VM sí respondía al ping). A las 13:05 seguía en la pantalla de arranque de Ubuntu y **no había reportado red** a las 13:08. Hay que revisarla primero.
- `srv-citelis`: se le escribió el usuario `admincitelis` y quedó en `Password:`, que caduca solo. No hay sesión abierta.
- `srv-wazuh` y `pc-ventas`: con sesión abierta; `srv-wazuh` pide contraseña de sudo.
- Las 5 VMs seguían encendidas; el port-forward `panel-opnsense` sigue configurado.
- Espacio libre en `C:` a las 13:08: **24 GB**. Cuidado antes de copiar VMs o tomar snapshots.

## 2. Qué necesita el equipo nuevo

| Requisito | Detalle |
|---|---|
| RAM | Las 5 VMs suman ~20 GB; con 32 GB en el anfitrión apenas sobran ~3 GB. Mínimo razonable: 32 GB |
| Disco | ≥ 100 GB libres para las VMs actuales (93.4 GB) |
| Software | VirtualBox **7.2.22** (misma versión): https://www.virtualbox.org/wiki/Downloads · Git: https://git-scm.com/download/win |
| Windows | En la laptop de Abraham VirtualBox corre sobre el hipervisor de Windows ("native API") y va lento; no se logró apagar la virtualización de Windows (ver `bitacora.md`, fila del diagnóstico de lentitud) |

ISOs usadas (para el camino B): OPNsense 26.7 (https://opnsense.org/download/), Ubuntu Server **26.04.1** (`ubuntu-26.04.1-live-server-amd64.iso`) y Ubuntu Desktop 24.04.5.1 (`ubuntu-24.04.5.1-desktop-amd64.iso`), de https://ubuntu.com/download. En la laptop están en `C:\Lab-Citelis\ISOs\` salvo la de Ubuntu Server 26.04.1, que está en `Descargas`. Nota: `guia-infraestructura.md` dice Ubuntu Server 24.04, pero los servidores reales usan 26.04.1 (el instalador de Wazuh lo aceptó).

## 3. Camino A: mover las VMs (recomendado)

1. En la laptop de origen, apagar las VMs con apagado ACPI en este orden: `pc-ventas`, `pc-admin`, `srv-citelis`, `srv-wazuh` y al final `fw-citelis`.
2. Copiar **toda** la carpeta `C:\Lab-Citelis\VMs` (incluye las subcarpetas `Snapshots`; no copiar discos sueltos) al equipo nuevo, **en la misma ruta**.
3. En el equipo nuevo, registrar cada VM (VirtualBox no está en el PATH; usar la ruta completa):
   ```powershell
   $vb = 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
   foreach ($vm in 'fw-citelis','srv-wazuh','srv-citelis','pc-admin','pc-ventas') {
     & $vb registervm "C:\Lab-Citelis\VMs\$vm\$vm.vbox"
   }
   & $vb list vms
   ```
4. Las redes internas `red-servidores` y `red-lan` se crean solas por nombre al encender; no hay nada más que configurar. Comprobar con `& $vb showvminfo fw-citelis --machinereadable | Select-String 'intnet|nic'`.
5. Clonar el repo (sección 7), encender **escalonado** siguiendo `red/checklist-demo.md` y continuar en la sección 6.

## 4. Camino B: reconstruir desde cero

Seguir `red/guia-infraestructura.md` (Fases 0 a 8), con estos valores **reales** (los de la guía son una propuesta inicial):

| VM | Ajustes que importan |
|---|---|
| `fw-citelis` | FreeBSD 64-bit, 1 CPU, 2048 MB, 16 GB, 3 adaptadores (NAT, `red-servidores`, `red-lan`); instalación UFS; WAN=`em0`, SERVIDORES=`em1`, LAN=`em2` |
| `srv-wazuh` | Ubuntu 64-bit, 4 CPU, 8192 MB, 60 GB, I/O APIC activo, paravirtualización "Ninguno"; IP fija 192.168.10.10/24; volumen lógico `/` ampliado al máximo |
| `srv-citelis` | 2 CPU, 4096 MB, 40 GB, igual configuración; IP fija 192.168.10.20/24 |
| `pc-admin` | **1 CPU, I/O APIC desactivado, PAE/NX activo, paravirtualización "Ninguno", controlador gráfico VBoxSVGA 128 MB, 3072 MB.** Con otra configuración dio *kernel panic* o pantalla gris (ver `bitacora.md`, filas del 30-nov) |
| `pc-ventas` | 2 CPU, 3072 MB, 25 GB, IP estática 192.168.20.11/24 con `nmcli` |

Pasos y comandos ya documentados: panel, alias y reglas en `red/reglas-firewall.md` (incluye el **reenvío DNS de Unbound a 10.0.2.3**, sin él los clientes dan "Temporary failure in name resolution"); Wazuh y agentes en `red/servidores.md`:

```bash
# srv-wazuh
curl -sO https://packages.wazuh.com/4.14/wazuh-install.sh
bash ./wazuh-install.sh -a
# agentes (srv-citelis, pc-ventas, pc-admin)
wget -O w.deb https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.14.11-1_amd64.deb
sudo WAZUH_MANAGER=192.168.10.10 WAZUH_AGENT_NAME=<nombre> dpkg -i ./w.deb
sudo systemctl enable --now wazuh-agent
```

Tiempos medidos: Ubuntu Server ~30 min por VM, Wazuh ~55 min. Documentación oficial de Wazuh: https://documentation.wazuh.com/current/installation-guide/. En total, **varias horas**.

## 5. Cómo se controla el laboratorio (lo que ya se probó)

### Con `VBoxManage` (más fiable que el teclado de software)
```powershell
$vb = 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
& $vb list runningvms
& $vb controlvm <vm> screenshotpng C:\ruta\captura.png          # ver la pantalla (se abre con una herramienta de imágenes)
& $vb controlvm <vm> keyboardputstring "comando a escribir"     # escribe texto en el invitado, sin teclas perdidas
& $vb controlvm <vm> keyboardputscancode 1c 9c                  # Enter
& $vb controlvm <vm> reset                                      # reinicio duro (usado en pc-admin)
& $vb guestproperty get pc-admin /VirtualBox/GuestInfo/Net/0/V4/IP   # solo VMs con Guest Additions (pc-admin); los servidores no
```
Comandos **no probados todavía** (verificar antes de usarlos): `controlvm <vm> acpipowerbutton`, `controlvm fw-citelis natpf1 delete panel-opnsense`, `snapshot <vm> take demo-lista`.

### Reglas y trampas
- **Contraseñas:** las escribe solo Abraham, nunca la IA ni el repo. La IA sí puede escribir el **usuario**, pero el prompt `Password:` de la consola caduca (por defecto a los 60 s): escribir el usuario **solo cuando Abraham está frente al teclado**.
- El teclado del host no llega a los invitados mediante clics automatizados; alternativa: teclado de software de VirtualBox (Entrada → Teclado), con pausas de 1 s y verificando con zoom antes de Enter.
- Para vigilar una pantalla comparando capturas, el **cursor parpadeante cambia la imagen**: comparar solo el área donde debe aparecer texto nuevo.
- Si una VM sale con pantalla negra: clic dentro, esperar ~30 s o reiniciar. Si la pantalla de bloqueo de `pc-admin` se atasca, `reset` (el sistema suele seguir vivo: responde al ping).
- Con las 5 VMs a la vez el host se satura: encender **escalonado y con cargador** (`red/checklist-demo.md`).
- El portapapeles compartido no funciona. No ejecutar instalaciones si la VM no tiene red.
- El ICMP desde la LAN hacia SERVIDORES está bloqueado **a propósito**. Dentro del mismo segmento sí hay ping (verificado `pc-ventas` → `pc-admin`, 3/3, antes de aplicar `ufw`).
- Dónde viven las contraseñas: Abraham las guarda en su gestor. La del dashboard de Wazuh además quedó en `/root/wazuh-install-files.tar` dentro de `srv-wazuh`.

## 6. Qué falta para cerrar (en orden)

a) **Recuperar `pc-admin`:** confirmar que arrancó y que Abraham entra (`vboxuser`). Si el agente sigue `Pending` tras el arranque: `sudo systemctl restart wazuh-agent`; luego `sudo /var/ossec/bin/agent_control -l` en `srv-wazuh` debe mostrar 001, 002 y 003 en **Active**. Si `wazuh-manager` está `failed`: `sudo systemctl restart wazuh-manager`.
b) **Prueba #11:** dashboard `https://192.168.10.10` (usuario `admin`) desde Firefox en `pc-admin` con los 3 agentes Active. Firefox es snap y tarda en abrir.
c) **Pruebas pendientes:**
   - #1 desde `pc-admin`: `ssh admincitelis@192.168.10.20` → conecta.
   - #3 desde `pc-admin`: `https://192.168.10.10` → abre.
   - #8 desde `srv-citelis`: `ping -c 3 -W 2 192.168.20.10` → 100 % de pérdida (lo bloquea SRV-1).
   - #7 desde `pc-ventas`: `https://192.168.10.20` → depende de que Edgar instale el ERP.
   Guardar capturas en `red/evidencias/` y actualizar la tabla de `servidores.md`.
d) **Evidencia de bloqueos:** Firewall → Log Files → **Live View**, filtrando por acción `block`, mientras se lanza una prueba bloqueada (por ejemplo `nc -zv -w 5 192.168.10.20 22` desde `pc-ventas`). El panel se abre desde `pc-admin` en `https://192.168.20.1` o, mientras exista el reenvío, desde Chrome en Windows en `https://127.0.0.1:8443` (el navegador integrado de Claude no pudo abrirlo). Se entra como `root`.
e) **`ufw` en cada equipo** (`red/segmentacion.md`, sección 4), en este orden: `srv-wazuh`, `srv-citelis`, `pc-admin`, `pc-ventas`. Tras cada uno comprobar que los agentes siguen Active y que el dashboard abre; si algo se rompe, `sudo ufw disable` desde la consola de VirtualBox. Ojo: `srv-citelis` solo permitirá 443 desde la LAN y 22 desde `pc-admin`; si el ERP de Edgar usa otros puertos, agregar la regla. Después de `ufw`, `pc-ventas` → `pc-admin` debe dejar de responder.
f) **Quitar el port-forward `panel-opnsense`** (127.0.0.1:8443 → 10.0.2.15:443): VirtualBox → `fw-citelis` → Configuración → Red → Adaptador 1 → Reenvío de puertos. Hacerlo **solo después** de la evidencia (d) y anotarlo en `bitacora.md`.
g) **Snapshot `demo-lista`** de las 5 VMs. Recomendado con las VMs apagadas (más ligero que guardar ~20 GB de RAM). Revisar antes el espacio libre en `C:` (24 GB).
h) **Ensayo completo** de la demo y anotarlo en la tabla de `red/checklist-demo.md`.
i) **Con el equipo:** confirmar con Moy qué versión de `red/segmentacion.md` vale (se resubió y volvió la red de clientes) y abrir el PR de la rama a `main`.

## 7. Repositorio y flujo de trabajo

- Repo: https://github.com/Abrahamx87/citelis-real-estate · rama de trabajo: `infra/lab-agentes-y-pruebas` (PR: https://github.com/Abrahamx87/citelis-real-estate/pull/new/infra/lab-agentes-y-pruebas). `main` no tiene esos cambios hasta fusionarla.
- **Clonar en una ruta corta**; en una ruta de ~190 caracteres el clon se dañó (paquete incompleto, `bad object HEAD`):
  ```powershell
  git clone https://github.com/Abrahamx87/citelis-real-estate C:\Lab-Citelis\repo-citelis
  cd C:\Lab-Citelis\repo-citelis
  git switch infra/lab-agentes-y-pruebas
  ```
- Mensajes de commit largos: en Windows PowerShell 5.1 las comillas dentro de `-m` rompen el comando; usar un archivo con `git commit -F mensaje.txt`.
- Regla de Abraham, "todo siempre actualizado": después de **cada paso** → fila en `bitacora.md`, commit, push y sincronizar la carpeta de documentación de la laptop (sin borrar nada):
  ```powershell
  robocopy C:\Lab-Citelis\repo-citelis C:\Lab-Citelis\Documentacion /E /XD .git
  ```
- Nunca subir contraseñas, llaves ni tokens.

## 8. Prompt para pegar en la IA del equipo nuevo

```text
Eres mi asistente para el Proyecto Unidad 4 de Ciberseguridad (Tec de Morelia): laboratorio de
Citelis Real Estate, una empresa real que asignó el profesor (no la llames inventada). Soy Abraham
(Infraestructura). Equipo: Vane (CISO), Edgar (Aplicaciones), Moy (CEO). Responde en español, tono
alegre y positivo, conciso, con incisos a), b), c), d). Si mencionas una web o herramienta, dame su link.

REPO: https://github.com/Abrahamx87/citelis-real-estate (rama infra/lab-agentes-y-pruebas).
Antes de empezar lee: red/retomar-desde-otro-equipo.md, bitacora.md, red/servidores.md,
red/reglas-firewall.md, red/segmentacion.md y red/checklist-demo.md.

REGLAS
- "Todo siempre actualizado": tras cada paso actualiza bitacora.md, haz commit y push y sincroniza
  la carpeta de documentación.
- Tú manejas el laboratorio paso a paso; yo solo escribo contraseñas. Nunca escribas contraseñas por
  mí y nunca las pongas en el repo. Puedes escribir el usuario solo cuando yo esté frente al teclado.
- Todo debe quedar en vivo para la presentación (evaluación: miércoles 2 de diciembre).
- Escribe "Kali Linuxx" tal cual. Los backups .ova están descartados.
- No afirmes que algo funciona si no lo verificaste (captura, comando o log). Si una prueba falla, dilo.

ESTADO: lee la sección 1 de red/retomar-desde-otro-equipo.md y verifica en vivo qué cambió
(VMs encendidas, agent_control -l). Lo pendiente está en la sección 6. Dime primero si estamos en el
camino A (VMs movidas) o B (reconstruir).
```
