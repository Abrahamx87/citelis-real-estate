[diagrama-rednuebo.drawio](https://github.com/user-attachments/files/35657301/diagrama-rednuebo.drawio)
# red/

Aquí van el diagrama de red, la configuración del firewall, el filtrado entre segmentos y la instalación de Wazuh.

Archivos esperados: `guia-infraestructura.md` (ya está), `diagrama-red.drawio` y `.png`, y `evidencias/` (capturas de las pruebas)
Responsables: Infraestructura (configuración) y CEO (diagrama final).
<mxfile host="app.diagrams.net"><diagram name="Red Citelis" id="red-citelis"><mxGraphModel dx="1800" dy="1100" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1800" pageHeight="1100" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/><mxCell id="band0" value="RED DE SERVIDORES&lt;br&gt;192.168.10.0/24 (red-servidores)" style="rounded=0;whiteSpace=wrap;html=1;fillColor=#E3F3E0;strokeColor=none;verticalAlign=top;align=left;spacingLeft=10;fontStyle=1;fontSize=13;spacingTop=6;" vertex="1" parent="1"><mxGeometry x="9" y="341" width="603" height="737" as="geometry"/></mxCell><mxCell id="band1" value="RED DE TRABAJADORES&lt;br&gt;192.168.20.0/24 (red-lan)" style="rounded=0;whiteSpace=wrap;html=1;fillColor=#EEE6F8;strokeColor=none;verticalAlign=top;align=left;spacingLeft=10;fontStyle=1;fontSize=13;spacingTop=6;" vertex="1" parent="1"><mxGeometry x="621" y="341" width="603" height="737" as="geometry"/></mxCell><mxCell id="band2" value="RED DE CLIENTES&lt;br&gt;192.168.30.0/24 (red-clientes)" style="rounded=0;whiteSpace=wrap;html=1;fillColor=#E0F0F8;strokeColor=none;verticalAlign=top;align=left;spacingLeft=10;fontStyle=1;fontSize=13;spacingTop=6;" vertex="1" parent="1"><mxGeometry x="1233" y="341" width="558" height="737" as="geometry"/></mxCell><mxCell id="sep0" style="endArrow=none;dashed=1;html=1;strokeColor=#777777;strokeWidth=1.5;" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="612" y="22" as="sourcePoint"/><mxPoint x="612" y="1050" as="targetPoint"/></mxGeometry></mxCell><mxCell id="sep1" style="endArrow=none;dashed=1;html=1;strokeColor=#777777;strokeWidth=1.5;" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="1224" y="22" as="sourcePoint"/><mxPoint x="1224" y="1050" as="targetPoint"/></mxGeometry></mxCell><mxCell id="title" value="Diagrama de red final: Citelis Real Estate" style="text;html=1;align=center;verticalAlign=middle;fontSize=26;fontStyle=1;" vertex="1" parent="1"><mxGeometry x="450" y="13" width="900" height="40" as="geometry"/></mxCell><mxCell id="visit" value="Visitantes web&lt;br&gt;(usuarios de internet)" style="image;aspect=fixed;html=1;image=img/lib/clip_art/computers/Monitor_128x128.png;verticalLabelPosition=bottom;verticalAlign=top;align=center;fontSize=11;" vertex="1" parent="1"><mxGeometry x="1584" y="71" width="72" height="77" as="geometry"/></mxCell><mxCell id="internet" value="Internet" style="ellipse;shape=cloud;whiteSpace=wrap;html=1;fillColor=#E6E6E6;strokeColor=#666666;fontStyle=1;fontSize=14;" vertex="1" parent="1"><mxGeometry x="819" y="63" width="234" height="93" as="geometry"/></mxCell><mxCell id="waf" value="Cloudflare (WAF)&lt;br&gt;plan gratuito&lt;br&gt;dominio por definir" style="image;aspect=fixed;html=1;image=img/lib/clip_art/networking/Firewall_02_128x128.png;verticalLabelPosition=bottom;verticalAlign=top;align=center;fontSize=11;" vertex="1" parent="1"><mxGeometry x="423" y="71" width="72" height="77" as="geometry"/></mxCell><mxCell id="portal" value="portal-citelis&lt;br&gt;Portal de Citelis&lt;br&gt;(nube)" style="image;aspect=fixed;html=1;image=img/lib/clip_art/computers/Server_128x128.png;verticalLabelPosition=bottom;verticalAlign=top;align=center;fontSize=11;" vertex="1" parent="1"><mxGeometry x="144" y="71" width="72" height="77" as="geometry"/></mxCell><mxCell id="router" value="Router de salida&lt;br&gt;(NAT hacia internet)" style="image;aspect=fixed;html=1;image=img/lib/clip_art/networking/Router_Icon_128x128.png;labelPosition=right;verticalLabelPosition=middle;align=left;verticalAlign=middle;spacingLeft=6;fontSize=11;" vertex="1" parent="1"><mxGeometry x="900" y="225" width="72" height="77" as="geometry"/></mxCell><mxCell id="fw" value="fw-citelis (OPNsense)&lt;br&gt;filtra entre las 3 redes" style="image;aspect=fixed;html=1;image=img/lib/clip_art/networking/Firewall_02_128x128.png;labelPosition=right;verticalLabelPosition=middle;align=left;verticalAlign=middle;spacingLeft=6;fontSize=11;" vertex="1" parent="1"><mxGeometry x="900" y="379" width="72" height="77" as="geometry"/></mxCell><mxCell id="sw1" value="switch virtual&lt;br&gt;red-servidores" style="image;aspect=fixed;html=1;image=img/lib/clip_art/networking/Switch_128x128.png;labelPosition=right;verticalLabelPosition=middle;align=left;verticalAlign=middle;spacingLeft=6;fontSize=11;" vertex="1" parent="1"><mxGeometry x="270" y="517" width="72" height="77" as="geometry"/></mxCell><mxCell id="sw2" value="switch virtual&lt;br&gt;red-lan" style="image;aspect=fixed;html=1;image=img/lib/clip_art/networking/Switch_128x128.png;labelPosition=right;verticalLabelPosition=middle;align=left;verticalAlign=middle;spacingLeft=6;fontSize=11;" vertex="1" parent="1"><mxGeometry x="900" y="517" width="72" height="77" as="geometry"/></mxCell><mxCell id="sw3" value="switch virtual&lt;br&gt;red-clientes" style="image;aspect=fixed;html=1;image=img/lib/clip_art/networking/Switch_128x128.png;labelPosition=right;verticalLabelPosition=middle;align=left;verticalAlign=middle;spacingLeft=6;fontSize=11;" vertex="1" parent="1"><mxGeometry x="1494" y="517" width="72" height="77" as="geometry"/></mxCell><mxCell id="wazuh" value="srv-wazuh&lt;br&gt;192.168.10.10&lt;br&gt;Wazuh (XDR)" style="image;aspect=fixed;html=1;image=img/lib/clip_art/computers/Server_128x128.png;verticalLabelPosition=bottom;verticalAlign=top;align=center;fontSize=11;" vertex="1" parent="1"><mxGeometry x="125" y="682" width="72" height="77" as="geometry"/></mxCell><mxCell id="srvc" value="srv-citelis&lt;br&gt;192.168.10.20&lt;br&gt;ERP/ventas, FTP,&lt;br&gt;SSH, base de datos" style="image;aspect=fixed;html=1;image=img/lib/clip_art/computers/Server_128x128.png;verticalLabelPosition=bottom;verticalAlign=top;align=center;fontSize=11;" vertex="1" parent="1"><mxGeometry x="414" y="682" width="72" height="77" as="geometry"/></mxCell><mxCell id="padmin" value="pc-admin&lt;br&gt;192.168.20.10&lt;br&gt;Administración&lt;br&gt;y finanzas" style="image;aspect=fixed;html=1;image=img/lib/clip_art/computers/Laptop_128x128.png;verticalLabelPosition=bottom;verticalAlign=top;align=center;fontSize=11;" vertex="1" parent="1"><mxGeometry x="738" y="682" width="72" height="77" as="geometry"/></mxCell><mxCell id="pventas" value="pc-ventas&lt;br&gt;192.168.20.11&lt;br&gt;Ventas y&lt;br&gt;arrendamientos" style="image;aspect=fixed;html=1;image=img/lib/clip_art/computers/Laptop_128x128.png;verticalLabelPosition=bottom;verticalAlign=top;align=center;fontSize=11;" vertex="1" parent="1"><mxGeometry x="1062" y="682" width="72" height="77" as="geometry"/></mxCell><mxCell id="pccli" value="pc-cliente&lt;br&gt;192.168.30.10&lt;br&gt;(VM de prueba)" style="image;aspect=fixed;html=1;image=img/lib/clip_art/computers/Laptop_128x128.png;verticalLabelPosition=bottom;verticalAlign=top;align=center;fontSize=11;" vertex="1" parent="1"><mxGeometry x="1368" y="682" width="72" height="77" as="geometry"/></mxCell><mxCell id="movil" value="Móviles de clientes&lt;br&gt;(Wi-Fi invitados)" style="image;aspect=fixed;html=1;image=img/lib/clip_art/telecommunication/iPhone_128x128.png;verticalLabelPosition=bottom;verticalAlign=top;align=center;fontSize=11;" vertex="1" parent="1"><mxGeometry x="1638" y="682" width="72" height="77" as="geometry"/></mxCell><mxCell id="ufw1" value="ufw: acepta 1514/1515&lt;br&gt;(srv-citelis y trabajadores)&lt;br&gt;y 443 (solo pc-admin)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#B03030;dashed=1;fontSize=10;" vertex="1" parent="1"><mxGeometry x="35" y="885" width="252" height="66" as="geometry"/></mxCell><mxCell id="ufw2" value="ufw: acepta 443 (trabajadores)&lt;br&gt;y 22 (solo pc-admin)&lt;br&gt;BD solo en localhost" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#B03030;dashed=1;fontSize=10;" vertex="1" parent="1"><mxGeometry x="324" y="885" width="252" height="66" as="geometry"/></mxCell><mxCell id="ufw3" value="ufw: no acepta&lt;br&gt;conexiones entrantes" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#B03030;dashed=1;fontSize=10;" vertex="1" parent="1"><mxGeometry x="648" y="885" width="252" height="66" as="geometry"/></mxCell><mxCell id="ufw4" value="ufw: no acepta&lt;br&gt;conexiones entrantes" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#B03030;dashed=1;fontSize=10;" vertex="1" parent="1"><mxGeometry x="972" y="885" width="252" height="66" as="geometry"/></mxCell><mxCell id="rules0" value="&lt;b&gt;Máquinas de la empresa (servidores)&lt;/b&gt;&lt;br&gt;Solo sirven información a los trabajadores.&lt;br&gt;No inician conexiones hacia trabajadores ni clientes.&lt;br&gt;Salida a internet solo para actualizaciones (80/443)." style="rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#7DB77A;strokeWidth=2;align=left;verticalAlign=middle;spacingLeft=8;fontSize=11;" vertex="1" parent="1"><mxGeometry x="18" y="968" width="585" height="99" as="geometry"/></mxCell><mxCell id="rules1" value="&lt;b&gt;Trabajadores&lt;/b&gt;&lt;br&gt;Acceden a servidores solo por los puertos necesarios.&lt;br&gt;ERP 443; pc-admin además SSH 22 y dashboard 443.&lt;br&gt;Navegación limitada (80/443). Sin acceso a clientes." style="rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#9B82C9;strokeWidth=2;align=left;verticalAlign=middle;spacingLeft=8;fontSize=11;" vertex="1" parent="1"><mxGeometry x="630" y="968" width="585" height="99" as="geometry"/></mxCell><mxCell id="rules2" value="&lt;b&gt;Clientes (Wi-Fi invitados)&lt;/b&gt;&lt;br&gt;Solo navegan en internet (DNS, 80 y 443).&lt;br&gt;Sin acceso a trabajadores ni a servidores.&lt;br&gt;Filtro DNS opcional: adultos, apuestas y malware." style="rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#6AAED0;strokeWidth=2;align=left;verticalAlign=middle;spacingLeft=8;fontSize=11;" vertex="1" parent="1"><mxGeometry x="1242" y="968" width="540" height="99" as="geometry"/></mxCell><mxCell id="edge0" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="visit" target="internet"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge1" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="internet" target="waf"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge2" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="waf" target="portal"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge3" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;startArrow=classic;" edge="1" parent="1" source="internet" target="router"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge4" value="WAN em0 (NAT)" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="router" target="fw"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge5" value="em1 · 192.168.10.1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="fw" target="sw1"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge6" value="em2 · 192.168.20.1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="fw" target="sw2"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge7" value="em3 · 192.168.30.1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="fw" target="sw3"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge8" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="sw1" target="wazuh"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge9" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="sw1" target="srvc"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge10" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="sw2" target="padmin"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge11" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="sw2" target="pventas"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge12" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="sw3" target="pccli"><mxGeometry relative="1" as="geometry"/></mxCell><mxCell id="edge13" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeWidth=2;strokeColor=#555555;endArrow=classic;fontSize=11;labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="sw3" target="movil"><mxGeometry relative="1" as="geometry"/></mxCell></root></mxGraphModel></diagram></mxfile>
[segmentacion.md](https://github.com/user-attachments/files/35657433/segmentacion.md)
<img width="1698" height="1041" alt="diagrama-red" src="https://github.com/user-attachments/assets/6bc78d0a-aa82-4fec-acdc-15c5bba617da" />
# Segmentación de la red: Citelis Real Estate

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
