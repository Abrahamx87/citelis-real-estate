# Segmentación de la red: Citelis Real Estate

> 🕓 **Obsoleto en lo esencial.** Esta propuesta usa **tres** segmentos (con `red-clientes` `192.168.30.0/24`). El profesor pidió **dos** (servidores y LAN) y esa es la arquitectura vigente. Se conserva solo como referencia de razonamiento (por qué segmentar, cómo defenderlo). Las reglas y la matriz **vigentes** están en [laboratorio/redes-y-firewall.md](../laboratorio/redes-y-firewall.md).

**Elaboró:** Moy (CEO) · **Implementa:** Abraham (Infraestructura) · **Revisa:** Vane (CISO)
**Fecha:** 2026-11-30 · **Base:** `CONTEXTO.md` (secciones 5 y 6)

## 1. Qué se segmenta y por qué

| Segmento | Red | Equipos | Por qué está separado |
|---|---|---|---|
| Servidores | `red-servidores` 192.168.10.0/24 | `srv-wazuh`, `srv-citelis` | Concentran los datos y el monitoreo; no deben ser alcanzables libremente por los usuarios |
| Trabajadores (LAN) | `red-lan` 192.168.20.0/24 | `pc-admin`, `pc-ventas` | Equipos de los empleados, los más expuestos a errores y malware |
| Clientes (Wi-Fi invitados) | `red-clientes` 192.168.30.0/24 | `pc-cliente` (VM de prueba) y móviles de clientes | Dispositivos que no son de la empresa; nunca deben ver ni llegar a sus datos |
| Nube | Externa | `portal-citelis` (Cloudflare con WAF) | Es lo único expuesto a internet, y no está conectado a la red interna |

Principios aplicados:
- **Denegación por defecto:** lo que no está permitido explícitamente, se bloquea.
- **Mínimo privilegio:** cada equipo solo llega a los servicios que necesita.
- **Separación por función:** los usuarios no administran servidores; solo `pc-admin` tiene acceso administrativo.
- **Tres redes aisladas:** trabajadores, clientes y máquinas de la empresa, para que nadie pueda interceptar la información de la empresa. En esta guía, "LAN" significa la red de trabajadores (`red-lan`).

Para reforzar la segmentación hay dos niveles de control:
1. **Entre segmentos:** reglas en `fw-citelis` (OPNsense).
2. **Dentro de un mismo segmento:** firewall en cada equipo (`ufw`), porque el tráfico entre equipos del mismo segmento (por ejemplo `pc-admin` ↔ `pc-ventas`) **no pasa por `fw-citelis`**.

## 2. Matriz de comunicación permitida

| Origen | Destino | Puerto | Para qué | Dónde se aplica |
|---|---|---|---|---|
| `pc-admin` | `srv-citelis` | TCP 22 | Administración remota (SSH) | `fw-citelis` (interfaz LAN) |
| LAN (`pc-admin`, `pc-ventas`) | `srv-citelis` | TCP 443 | ERP/ventas por HTTPS | `fw-citelis` (interfaz LAN) |
| `pc-admin` | `srv-wazuh` | TCP 443 | Dashboard de Wazuh | `fw-citelis` (interfaz LAN) |
| LAN (clientes) | `srv-wazuh` | TCP 1514, 1515 | Agentes de Wazuh | `fw-citelis` (interfaz LAN) |
| `srv-citelis` | `srv-wazuh` | TCP 1514, 1515 | Agente de Wazuh (mismo segmento) | `ufw` en `srv-wazuh` |
| `pc-admin` | `fw-citelis` | TCP 443 | Panel de OPNsense | `fw-citelis` (interfaz LAN) |
| LAN y servidores | `fw-citelis` | UDP/TCP 53 | DNS (Unbound) | `fw-citelis` |
| Servidores | Internet | 80, 443 (y DNS) | Solo actualizaciones | `fw-citelis` (interfaz SERVIDORES) |
| LAN | Internet | 80, 443 (y DNS) | Navegación | `fw-citelis` (interfaz LAN) |
| Clientes | `fw-citelis` | UDP/TCP 53 | DNS (Unbound) | `fw-citelis` (interfaz CLIENTES) |
| Clientes | Internet | 80, 443 (y DNS) | Solo navegación | `fw-citelis` (interfaz CLIENTES) |
| Clientes | Trabajadores y servidores | Ninguno | Bloqueado | `fw-citelis` (regla final de CLIENTES) |
| Trabajadores | Clientes | Ninguno | Bloqueado | `fw-citelis` (regla final de LAN) |
| Servidores | Trabajadores y clientes | Ninguno | Bloqueado | `fw-citelis` (regla final de SERVIDORES) |
| Internet | Red interna | Ninguno | Todo bloqueado | `fw-citelis` (WAN sin reglas de entrada) |
| Cualquier otro tráfico | n/a | n/a | Denegado | Regla final con registro |

No se exponen: la **base de datos** (3306/5432), que solo debe escuchar en `127.0.0.1` dentro de `srv-citelis`, y **FTP** (21), que `CONTEXTO.md` no autoriza para ningún origen. Si se necesita FTP, decidirlo con el CISO y preferir SFTP por el puerto 22.

## 3. Reglas en OPNsense (`fw-citelis`)

Los nombres de menú pueden variar un poco en OPNsense 26.7. Las reglas se evalúan **de arriba hacia abajo y gana la primera que coincide**, así que el orden importa. Después de cada grupo de cambios, pulsa **Apply changes**.

### 3.1 Aliases (Firewall → Aliases)

| Nombre | Tipo | Contenido |
|---|---|---|
| `srv_citelis` | Host | 192.168.10.20 |
| `srv_wazuh` | Host | 192.168.10.10 |
| `pc_admin` | Host | 192.168.20.10 |
| `puertos_agentes_wazuh` | Port | 1514, 1515 |
| `puertos_web` | Port | 80, 443 |
| `redes_privadas` | Network(s) | 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 |

### 3.2 Interfaz LAN (Firewall → Rules → LAN), en este orden

| # | Acción | Protocolo | Origen | Destino | Puerto | Registrar |
|---|---|---|---|---|---|---|
| 1 | Pass | TCP | `pc_admin` | `srv_citelis` | 22 | No |
| 2 | Pass | TCP | `pc_admin` | `srv_wazuh` | 443 | No |
| 3 | Pass | TCP | LAN net | `srv_citelis` | 443 | No |
| 4 | Pass | TCP | LAN net | `srv_wazuh` | `puertos_agentes_wazuh` | No |
| 5 | Pass | TCP | `pc_admin` | This Firewall | 443 | No |
| 6 | Pass | TCP/UDP | LAN net | This Firewall | 53 | No |
| 7 | Pass | TCP | LAN net | **!** `redes_privadas` (marcar "Invert") | `puertos_web` | No |
| 8 | Block | any | any | any | any | **Sí** |

Importante:
- Si en la interfaz LAN existe una regla **"Default allow LAN to any"** (suele venir de fábrica), **elimínala o desactívala**; si no, todo el tráfico pasa y las reglas anteriores no sirven de nada.
- OPNsense tiene además una regla oculta de **anti-lockout** que permite a cualquier equipo de la LAN entrar al panel. Déjala activa mientras configuran; al final pueden desactivarla en Firewall → Settings → Advanced, pero solo cuando la regla 5 ya funcione.

### 3.3 Interfaz SERVIDORES (Firewall → Rules → SERVIDORES)

| # | Acción | Protocolo | Origen | Destino | Puerto | Registrar |
|---|---|---|---|---|---|---|
| 1 | Pass | TCP/UDP | SERVIDORES net | This Firewall | 53 | No |
| 2 | Pass | TCP | SERVIDORES net | **!** `redes_privadas` (Invert) | `puertos_web` | No |
| 3 | Block | any | any | any | any | **Sí** |

Con esto los servidores **no pueden iniciar conexiones hacia la LAN**.

### 3.4 Agregar la red de clientes (una sola vez)
1. Apagar la VM `fw-citelis`. En VirtualBox: Configuración → Red → **Adaptador 4** → Conectado a **Red interna**, nombre `red-clientes`.
2. Encender y, en OPNsense: Interfaces → Assignments → agregar la interfaz nueva (`em3`), nombrarla `CLIENTES`, habilitarla, IPv4 estático **192.168.30.1/24**.
3. Opcional: DHCP para los clientes en esa interfaz (rango 192.168.30.100 a 192.168.30.200). El servicio puede llamarse distinto según la versión de OPNsense. Si lo activan, agregar la regla de DHCP (UDP 67 y 68 hacia This Firewall) arriba de las demás.
4. VM de prueba `pc-cliente`: conectada a `red-clientes`, IP 192.168.30.10/24, puerta de enlace y DNS 192.168.30.1.

### 3.5 Interfaz CLIENTES (Firewall → Rules → CLIENTES)

| # | Acción | Protocolo | Origen | Destino | Puerto | Registrar |
|---|---|---|---|---|---|---|
| 1 | Pass | TCP/UDP | CLIENTES net | This Firewall | 53 | No |
| 2 | Pass | TCP | CLIENTES net | **!** `redes_privadas` (Invert) | `puertos_web` | No |
| 3 | Block | any | any | any | any | **Sí** |

Con la regla 2 invertida, los clientes solo salen a internet y no pueden alcanzar ninguna red privada (trabajadores, servidores ni el propio panel). El filtrado por categorías (adultos, apuestas, malware) es opcional y puede hacerse con listas de bloqueo en el DNS (Unbound) de OPNsense; verificar la opción en su versión.

### 3.6 Interfaz WAN
No crear reglas de entrada ni reenvíos de puertos (port forward). Por defecto no entra nada desde internet.

## 4. Firewall en cada equipo (segmentación dentro del segmento)

Aplicar **al final**, cuando todo lo demás ya esté instalado y funcionando. Si algo se bloquea por error, desde la consola de VirtualBox se puede recuperar con `sudo ufw disable`.

**`srv-wazuh`**
```
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 192.168.10.20 to any port 1514 proto tcp
sudo ufw allow from 192.168.10.20 to any port 1515 proto tcp
sudo ufw allow from 192.168.20.0/24 to any port 1514 proto tcp
sudo ufw allow from 192.168.20.0/24 to any port 1515 proto tcp
sudo ufw allow from 192.168.20.10 to any port 443 proto tcp
sudo ufw enable
```

**`srv-citelis`**
```
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 192.168.20.0/24 to any port 443 proto tcp
sudo ufw allow from 192.168.20.10 to any port 22 proto tcp
sudo ufw enable
```
Además, configurar la base de datos para que escuche solo en `127.0.0.1`.

**`pc-admin` y `pc-ventas`** (no necesitan recibir conexiones)
```
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw enable
```
Con esto `pc-ventas` no puede conectarse a `pc-admin`, aunque estén en la misma red.

## 5. Pruebas y evidencia

Instalar `nmap` en los clientes si hace falta (`sudo apt install nmap`) y probar con `nmap -Pn -p 21,22,443,3306 192.168.10.20`.

Cómo leer el resultado: **filtered** = el firewall bloqueó; **closed** = el tráfico pasó el firewall pero no hay servicio escuchando; **open** = pasó y hay servicio.

| Desde | Hacia | Prueba | Resultado esperado |
|---|---|---|---|
| `pc-admin` | `srv-citelis` | puertos 22 y 443 | Pasan (open si el servicio está activo) |
| `pc-admin` | `srv-citelis` | puertos 21 y 3306 | filtered |
| `pc-ventas` | `srv-citelis` | puerto 443 | Pasa |
| `pc-ventas` | `srv-citelis` | puerto 22 | filtered |
| `pc-admin` | `srv-wazuh` | puerto 443 | Pasa |
| `pc-ventas` | `srv-wazuh` | puerto 443 | filtered |
| `pc-ventas` | `pc-admin` | cualquier puerto | filtered (por `ufw`) |
| `srv-citelis` | `pc-admin` | `ping -c 2 192.168.20.10` | Sin respuesta |
| LAN y servidores | Internet | `curl -I https://example.com` | Responde |
| `pc-cliente` | Internet | `curl -I https://example.com` | Responde |
| `pc-cliente` | `srv-citelis` | puerto 443 | filtered |
| `pc-cliente` | `pc-admin` | `ping -c 2 192.168.20.10` | Sin respuesta |
| `pc-admin` | `pc-cliente` | `ping -c 2 192.168.30.10` | Sin respuesta |
| LAN y servidores | Internet | `curl -m 5 -I https://example.com:8443` | Falla por tiempo |

Evidencia para el documento:
- Captura de cada prueba, guardada en `C:\Lab-Citelis\Evidencias\` y subida al repo.
- Captura de **Firewall → Log Files → Live View**, filtrando por acción "block", donde se vean los paquetes bloqueados.

## 6. Cómo defenderlo
- Hay dos segmentos por función (servidores y usuarios), unidos solo por `fw-citelis`.
- La política es denegar por defecto y abrir solo lo necesario, por equipo y por puerto.
- Las tres redes (trabajadores, clientes y servidores) están aisladas entre sí, y los clientes solo pueden navegar en internet, así que nadie ajeno puede interceptar información de la empresa.
- Solo `pc-admin` administra servidores y ve el dashboard de Wazuh.
- La base de datos no es accesible desde la LAN.
- Dentro de cada segmento, `ufw` evita el movimiento lateral entre equipos.
- Los bloqueos quedan registrados y Wazuh monitorea los equipos con agentes.

## 7. Cambios propuestos a `CONTEXTO.md` (sección 6, para que Vane revise)
- Agregar la red de clientes: `red-clientes` 192.168.30.0/24, interfaz `em3` (192.168.30.1) en `fw-citelis` y el equipo `pc-cliente` (192.168.30.10).
- Agregar las reglas de clientes: DNS 53 y navegación 80/443 permitidos, todo lo demás bloqueado.
- Agregar `pc-admin` → `fw-citelis` panel TCP 443 y LAN/servidores → `fw-citelis` DNS 53.
- Agregar una nota sobre el uso de `ufw` en cada equipo.
- Decidir qué se hace con FTP (hoy no tiene regla).
