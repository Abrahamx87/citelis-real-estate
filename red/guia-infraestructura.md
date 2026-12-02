# Guía de Infraestructura — Citelis Real Estate

> 🕓 **Histórico (primer montaje, laptop con VirtualBox, 30 nov–1 dic).** Los **conceptos** (qué segmentos, qué reglas, qué pruebas) siguen vigentes; los **comandos de VirtualBox, los nombres `em0/em1/em2` y la NAT `10.0.2.x` no**. El laboratorio vigente corre en Scaleway con KVM/libvirt: ver [laboratorio/despliegue-paso-a-paso.md](../laboratorio/despliegue-paso-a-paso.md) y [laboratorio/redes-y-firewall.md](../laboratorio/redes-y-firewall.md). Ruta por rol: [INDICE.md](../INDICE.md).

**Responsable:** Abraham (Gerente de Infraestructura)
**Computadora anfitriona:** la de Abraham (32 GB de RAM)

Todo el laboratorio corre en máquinas virtuales (VMs) dentro de una sola computadora. Los nombres, IPs y reglas salen de [CONTEXTO.md](../CONTEXTO.md). Si algo cambia, se actualiza allá primero.

> **Cómo usar esta guía:** hazla en orden. Cada fase termina con un ✅ **Comprobación**. No pases a la siguiente hasta que esa comprobación funcione. Si algo falla, copia el error y pídele ayuda a tu IA con `CONTEXTO.md` pegado.

---

## Fase 0 — Preparación

### Qué necesitas
- [ ] Virtualización activada en la BIOS/UEFI (Intel VT-x o AMD-V)
- [ ] Unos 170 GB de disco libre (las VMs usan disco dinámico, pero conviene tener espacio)
- [ ] [VirtualBox](https://www.virtualbox.org/wiki/Downloads) instalado
- [ ] ISO de [OPNsense](https://opnsense.org/download/) (arquitectura amd64, imagen `dvd`; viene comprimida en `.bz2`, se abre con [7-Zip](https://www.7-zip.org) en Windows o con `bunzip2` en Linux)
- [ ] ISO de [Ubuntu Server 24.04 LTS](https://ubuntu.com/download/server) (para `srv-wazuh` y `srv-citelis`)
- [ ] ISO de [Ubuntu Desktop 24.04 LTS](https://ubuntu.com/download/desktop) (para `pc-admin` y `pc-ventas`)

> Si estás en Windows y las VMs van muy lentas, puede ser que Hyper-V o la plataforma de máquina virtual de Windows estén activos y compitan con VirtualBox. Revisa la documentación de VirtualBox sobre ese tema.

### Recursos de cada VM

| VM | vCPU | RAM | Disco | Sistema |
|---|---|---|---|---|
| fw-citelis | 1 | 2 GB | 16 GB | OPNsense |
| srv-wazuh | 4 | 8 GB | 60 GB | Ubuntu Server 24.04 |
| srv-citelis | 2 | 4 GB | 40 GB | Ubuntu Server 24.04 |
| pc-admin | 2 | 3 GB | 25 GB | Ubuntu Desktop 24.04 |
| pc-ventas | 2 | 3 GB | 25 GB | Ubuntu Desktop 24.04 |
| **Total** | 11 | **20 GB** | ~166 GB | |

Quedan unos 12 GB de RAM para tu sistema. Wazuh, para 1 a 25 agentes, pide 4 vCPU, 8 GiB de RAM y 50 GB de disco ([documentación oficial](https://documentation.wazuh.com/current/quickstart.html)).

### Orden de trabajo
1. `fw-citelis` primero, porque sin él nada tiene internet ni red.
2. `pc-admin`, porque desde ahí se administra el firewall.
3. `srv-wazuh`.
4. `srv-citelis` (se lo pasas a Edgar en cuanto esté en red).
5. `pc-ventas`.

✅ **Comprobación:** VirtualBox abre y tienes las 3 ISO descargadas.

---

## Fase 1 — Las redes virtuales

En VirtualBox las redes internas **no se crean aparte**: se forman cuando varias VMs usan el mismo nombre de *Red interna* en su adaptador.

| Red | Nombre exacto en VirtualBox | Rango |
|---|---|---|
| Servidores | `red-servidores` | 192.168.10.0/24 |
| LAN | `red-lan` | 192.168.20.0/24 |
| Salida a internet | NAT | (la da VirtualBox) |

**Respeta los nombres exactos**, en minúsculas y con guion. Un nombre distinto crea una red distinta y las VMs no se ven.

✅ **Comprobación:** tienes claro qué adaptador de cada VM va a qué red (la tabla de cada fase te lo indica).

---

## Fase 2 — Firewall `fw-citelis` (OPNsense)

### 2.1 Crear la VM
- Tipo: **BSD**, versión **FreeBSD (64-bit)**
- 1 vCPU, 2048 MB de RAM, disco de 16 GB
- Adaptadores de red:

| Adaptador | Conectado a | Nombre | En OPNsense |
|---|---|---|---|
| 1 | NAT | — | `WAN` (normalmente `em0`) |
| 2 | Red interna | `red-servidores` | `SERVIDORES` (normalmente `em1`) |
| 3 | Red interna | `red-lan` | `LAN` (normalmente `em2`) |

> Deja el tipo de adaptador por defecto (Intel PRO/1000). En la consola de OPNsense puedes confirmar qué interfaz es cuál comparando las direcciones MAC con las de VirtualBox.

### 2.2 Instalar OPNsense
1. Arranca la VM con la ISO.
2. Entra con usuario `installer` y contraseña `opnsense` (si no te deja, revisa la [guía oficial de instalación](https://docs.opnsense.org/manual/install.html)).
3. Instala en el disco virtual, pon una contraseña de root (guárdala en un gestor de contraseñas, **no en el repo**) y reinicia.
4. Quita la ISO de la VM.

### 2.3 Asignar interfaces e IPs (en la consola de la VM)
1. Opción **1) Assign interfaces**: sin LAGG ni VLAN. WAN = `em0`, LAN = `em2`, opcional 1 = `em1`.
2. Opción **2) Set interface IP address**:
   - **LAN** → `192.168.20.1/24`, sin DHCP de momento
   - **OPT1** → `192.168.10.1/24`, sin DHCP
3. Verifica que la WAN recibió IP por DHCP (algo como `10.0.2.x`).

> **¿Por qué la LAN es la red de usuarios?** Porque OPNsense deja entrar a su panel de administración desde la interfaz LAN, y así lo manejas desde `pc-admin`.

### 2.4 Crear `pc-admin` para entrar al panel
Crea y configura `pc-admin` (Fase 5) con su adaptador en `red-lan`, IP `192.168.20.10`, puerta de enlace `192.168.20.1` y DNS `192.168.20.1`. Desde su navegador entra a `https://192.168.20.1` (aceptando la advertencia del certificado). Usuario `root` y la contraseña que pusiste.

### 2.5 Configuración inicial en el panel
- Asistente: nombre del equipo `fw-citelis`.
- **Interfaces → OPT1**: actívala y ponle de descripción `SERVIDORES`.
- **Services → Unbound DNS**: que escuche en LAN y SERVIDORES.
- Verifica que la salida a internet por NAT funciona (**Firewall → NAT → Outbound** en modo automático).

### 2.6 Aliases (para que las reglas se lean fácil)
En **Firewall → Aliases** crea:

| Alias | Tipo | Valor |
|---|---|---|
| `SRV_CITELIS` | Host | 192.168.10.20 |
| `SRV_WAZUH` | Host | 192.168.10.10 |
| `PC_ADMIN` | Host | 192.168.20.10 |
| `WAZUH_AGENTES` | Puerto | 1514, 1515 |
| `WEB` | Puerto | 80, 443 |

### 2.7 Reglas de filtrado

Las reglas se evalúan **de arriba hacia abajo** y la primera que coincide gana. Todo lo que no se permite queda bloqueado por defecto. Después de crear o mover reglas, pulsa **Apply changes**.

**Interfaz LAN** (tráfico que sale de la red de usuarios). **Borra o desactiva la regla "Default allow LAN to any"** y deja la de anti-bloqueo:

| # | Acción | Protocolo | Origen | Destino | Puerto | Para qué |
|---|---|---|---|---|---|---|
| 1 | Pass | TCP | `PC_ADMIN` | `SRV_CITELIS` | 22 | SSH solo desde admin |
| 2 | Pass | TCP | `PC_ADMIN` | `SRV_WAZUH` | 443 | Dashboard de Wazuh |
| 3 | Pass | TCP | LAN net | `SRV_CITELIS` | 443 | ERP/ventas por HTTPS |
| 4 | Pass | TCP | LAN net | `SRV_WAZUH` | `WAZUH_AGENTES` | Agentes de Wazuh |
| 5 | Block | cualquiera | LAN net | SERVIDORES net | cualquiera | Todo lo demás hacia servidores |
| 6 | Pass | TCP/UDP | LAN net | This Firewall | 53 | DNS |
| 7 | Pass | TCP | LAN net | cualquiera | `WEB` | Navegación |

**Interfaz SERVIDORES** (tráfico que sale de los servidores):

| # | Acción | Protocolo | Origen | Destino | Puerto | Para qué |
|---|---|---|---|---|---|---|
| 1 | Block | cualquiera | SERVIDORES net | LAN net | cualquiera | Servidores no inician conexiones a usuarios |
| 2 | Pass | TCP/UDP | SERVIDORES net | This Firewall | 53 | DNS |
| 3 | Pass | TCP | SERVIDORES net | cualquiera | `WEB` | Solo actualizaciones |

**Interfaz WAN:** no agregues reglas de entrada. Todo lo que llega desde internet queda bloqueado.

> **Pendiente de endurecer (cuando todo funcione):** la regla de anti-bloqueo deja entrar al panel del firewall a cualquier equipo de la LAN. Para dejarlo solo a `PC_ADMIN`, desactiva el anti-bloqueo (**Firewall → Settings → Advanced**) y agrega primero una regla que permita `PC_ADMIN` → This Firewall por el puerto 443. Hazlo con cuidado y con una instantánea de la VM, para no quedarte fuera.

✅ **Comprobación:** desde `pc-admin` entras al panel del firewall y ves las reglas. Haz una instantánea (snapshot) de `fw-citelis` llamada `reglas-base`.

---

## Fase 3 — Servidor Wazuh `srv-wazuh`

### 3.1 Crear la VM
- 4 vCPU, 8192 MB de RAM, disco de 60 GB
- Adaptador 1: **Red interna** → `red-servidores`

### 3.2 Instalar Ubuntu Server 24.04
En el instalador configura la red **manualmente** (el firewall ya está encendido):
- Dirección: `192.168.10.10/24`
- Puerta de enlace: `192.168.10.1`
- DNS: `192.168.10.1`
- Activa **OpenSSH server**.

Si después necesitas cambiar la IP, edita el archivo de `/etc/netplan/`:
```yaml
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: false
      addresses: [192.168.10.10/24]
      routes:
        - to: default
          via: 192.168.10.1
      nameservers:
        addresses: [192.168.10.1]
```
Y aplica con `sudo netplan apply`. El nombre `enp0s3` puede variar: revísalo con `ip a`.

### 3.3 Instalar Wazuh (todo en uno)
Comandos de la [guía rápida oficial](https://documentation.wazuh.com/current/quickstart.html) (versión 4.14):
```bash
curl -sO https://packages.wazuh.com/4.14/wazuh-install.sh && sudo bash ./wazuh-install.sh -a
```
Al terminar aparece la dirección del dashboard, el usuario `admin` y su contraseña. Si la pierdes:
```bash
sudo tar -O -xvf wazuh-install-files.tar wazuh-install-files/wazuh-passwords.txt
```
(Ejecútalo en la carpeta donde corriste el instalador.) **No subas esa contraseña al repo.**

> Revisa en la guía oficial si hay una versión más nueva que la 4.14 antes de instalar. El instalador necesita internet, que ya está permitido (DNS y puertos 80/443 desde la red de servidores).

### 3.4 Entrar al dashboard
Desde `pc-admin`: `https://192.168.10.10` (acepta la advertencia del certificado). Usuario `admin`.

### Puertos que usa Wazuh (según su documentación)
| Función | Puerto | Protocolo |
|---|---|---|
| Conexión de agentes | 1514 | TCP |
| Registro de agentes | 1515 | TCP |
| API | 55000 | TCP |
| Dashboard | 443 | TCP |

✅ **Comprobación:** ves el dashboard de Wazuh en el navegador de `pc-admin`. Haz instantánea de `srv-wazuh` llamada `wazuh-instalado`.

---

## Fase 4 — Servidor de la empresa `srv-citelis`

Tu parte es dejar la VM lista y en red; **Edgar instala y endurece el ERP, la base de datos, el FTP y el SSH**.

- 2 vCPU, 4096 MB de RAM, disco de 40 GB
- Adaptador 1: **Red interna** → `red-servidores`
- Ubuntu Server 24.04, IP `192.168.10.20/24`, puerta de enlace `192.168.10.1`, DNS `192.168.10.1`, con OpenSSH
- Dale a Edgar acceso (por SSH desde `pc-admin` o exportando la VM) y avísale por el grupo
- Instala el agente Wazuh (Fase 6)

> Edgar también puede construir su servidor en su propia máquina virtual y tú lo importas después con *Archivo → Importar servicio virtualizado* en VirtualBox. Así no te bloquea.

✅ **Comprobación:** desde `pc-admin` entras por SSH a `192.168.10.20`.

---

## Fase 5 — Clientes `pc-admin` y `pc-ventas`

| VM | Adaptador 1 | IP | Puerta | DNS |
|---|---|---|---|---|
| pc-admin | Red interna `red-lan` | 192.168.20.10/24 | 192.168.20.1 | 192.168.20.1 |
| pc-ventas | Red interna `red-lan` | 192.168.20.11/24 | 192.168.20.1 | 192.168.20.1 |

Instala Ubuntu Desktop 24.04 en cada una y pon la IP fija en *Configuración → Red*. Dales nombres de equipo `pc-admin` y `pc-ventas`.

✅ **Comprobación:** desde ambas, `ping 192.168.20.1` responde y `curl -I https://www.google.com` funciona.

---

## Fase 6 — Agentes Wazuh en los 3 equipos

Equipos: `pc-admin`, `pc-ventas` y `srv-citelis`.

1. En el dashboard, abre la sección de agentes y pulsa **Deploy new agent** (el asistente genera el comando correcto para la versión instalada).
2. Elige **Linux**, paquete **DEB** y arquitectura **amd64**.
3. Como dirección del servidor Wazuh pon `192.168.10.10`.
4. Dale un nombre al agente (`pc-admin`, `pc-ventas`, `srv-citelis`).
5. Copia y ejecuta los comandos que te da el asistente en el equipo, incluidos los de iniciar el servicio.

Más detalles en la [guía oficial de agentes](https://documentation.wazuh.com/current/installation-guide/wazuh-agent/index.html).

✅ **Comprobación:** en el dashboard los 3 agentes aparecen como **Active**. Haz instantáneas de los 3 equipos.

---

## Fase 7 — Pruebas del filtrado

Guarda capturas de pantalla de cada prueba en `red/evidencias/`. Sirven como documentación.

| # | Desde | Prueba | Resultado esperado | ✔ |
|---|---|---|---|---|
| 1 | `pc-admin` | `ssh usuario@192.168.10.20` | Conecta | ☐ |
| 2 | `pc-ventas` | `ssh usuario@192.168.10.20` | **Bloqueado** (se queda esperando) | ☐ |
| 3 | `pc-admin` | Navegador a `https://192.168.10.10` | Abre el dashboard | ☐ |
| 4 | `pc-ventas` | Navegador a `https://192.168.10.10` | **Bloqueado** | ☐ |
| 5 | `pc-ventas` | `nc -zv 192.168.10.10 1514` | Conecta | ☐ |
| 6 | `pc-ventas` | `nc -zv 192.168.10.10 55000` | **Bloqueado** | ☐ |
| 7 | `pc-ventas` | `https://192.168.10.20` (cuando Edgar tenga el ERP) | Abre | ☐ |
| 8 | `srv-citelis` | `ping 192.168.20.10` | **Bloqueado** | ☐ |
| 9 | `srv-citelis` | `sudo apt update` | Funciona | ☐ |
| 10 | `pc-ventas` | `curl -I https://www.google.com` | Funciona | ☐ |
| 11 | Cualquiera | Dashboard de Wazuh | Los 3 agentes **Active** | ☐ |

Si una prueba que debía bloquearse pasa (o al revés), revisa el **orden** de las reglas en OPNsense y las que quedaron por encima.

Para ver los bloqueos: **Firewall → Log Files → Live View**.

---

## Fase 8 — Entregas y respaldos

- [ ] Borrador del diagrama de red para Moy (abajo), más capturas del firewall y del dashboard
- [ ] Este archivo y las pruebas documentados en `red/` y anotados en `bitacora.md`
- [ ] Instantáneas finales de las 5 VMs
- [ ] Exportar `fw-citelis`, `srv-wazuh` y `srv-citelis` como `.ova` (*Archivo → Exportar servicio virtualizado*) como respaldo, **fuera del repo** (son archivos grandes)
- [ ] Las contraseñas, en un gestor de contraseñas, **nunca en GitHub**

### Borrador del diagrama de red (para pasar a [diagrams.net](https://app.diagrams.net))
```
                         INTERNET
                            │
                   ┌────────┴────────┐
                   │  Cloudflare WAF │──── portal-citelis (nube)
                   └─────────────────┘
                            │ (NAT de VirtualBox: salida a internet)
                      ┌─────┴──────┐
                      │ fw-citelis │  OPNsense
                      └──┬──────┬──┘
        192.168.10.1     │      │     192.168.20.1
   ┌─────────────────────┘      └─────────────────────┐
   │  Red SERVIDORES 192.168.10.0/24                  │  Red LAN 192.168.20.0/24
   │  ┌────────────┐  ┌──────────────┐                │  ┌───────────┐ ┌────────────┐
   │  │ srv-wazuh  │  │ srv-citelis  │                │  │ pc-admin  │ │ pc-ventas  │
   │  │ .10.10     │  │ .10.20       │                │  │ .20.10    │ │ .20.11     │
   │  └────────────┘  └──────────────┘                │  └───────────┘ └────────────┘
   └──────────────────────────────────────────────────┘   (agentes Wazuh → .10.10:1514/1515)
```

---

## Si algo falla
- **Una VM no ve a otra:** revisa que el nombre de la red interna sea idéntico y que el adaptador esté activado.
- **No hay internet en los servidores:** revisa la puerta de enlace y el DNS (`192.168.10.1`) y las reglas 2 y 3 de SERVIDORES.
- **Te quedaste sin acceso al panel del firewall:** vuelve a la instantánea `reglas-base`.
- **Wazuh instala pero no abre:** revisa que la VM tenga 8 GB de RAM y que el servicio esté activo.
