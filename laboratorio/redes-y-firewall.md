# Redes, direccionamiento y firewall

> ✅ **Vigente.** Redes virtuales, IPs y MACs, las 10 reglas de `fw-citelis` y la matriz de qué puede hablar con qué. Es la referencia para el diagrama final (CEO), la revisión de controles (CISO) y los puertos del servidor (Aplicaciones).
> Volver al [resumen](README.md) · [Índice por rol](../INDICE.md)
> Los datos comunes (nombres e IPs) siguen mandados por [CONTEXTO.md](../CONTEXTO.md). Si algo aquí lo contradice, gana `CONTEXTO.md`.

## 1. Redes

Todas las redes de abajo son **redes virtuales de libvirt dentro de `vm-citelis` (L1)**.

| Red | Rango | Puente en L1 | Tipo | Quién está conectado | IP de L1 |
|---|---|---|---|---|---|
| `default` (**WAN**) | `192.168.122.0/24` | `virbr0` | NAT hacia Internet, con DHCP | `fw-citelis` (`vtnet0`) | `.1` (también hace de DNS) |
| `red-servidores` (**segmento 1**) | `192.168.10.0/24` | `virbr-cit-srv` | Aislada, sin salida propia | `fw-citelis` `.1`, `srv-wazuh` `.10`, `srv-citelis` `.20` | **ninguna** |
| `red-lan` (**segmento 2**) | `192.168.20.0/24` | `virbr-cit-lan` | Aislada, sin salida propia | `fw-citelis` `.1`, `pc-admin` `.10`, `pc-ventas` `.11` | **ninguna** |
| `mgmt-citelis` (**gestión**) | `192.168.57.0/24` | `virbr-cit-mgmt` | Aislada, sin NAT | **solo** la NIC2 de `pc-admin` (`.10`) | `.1` |
| `prov-citelis` (temporal) | `192.168.58.0/24` | `virbr-cit-prov` | Aislada, sin Internet | *(retirada: ninguna VM la tiene, la red está inactiva y sin arranque automático)* | `.1` |

Otras redes que aparecen en el entorno:

| Rango | Uso |
|---|---|
| `10.10.1.0/30` | Enlace entre el servidor físico (L0) y `vm-citelis` (L1) |
| `10.99.1.0/24` | Direcciones de WireGuard de los integrantes de Citelis (solo alcanzan `10.10.1.2/32`) |

**Por qué `red-servidores` y `red-lan` no tienen IP en L1:** si L1 tuviera dirección en esas redes, podría hablar con las máquinas **sin pasar por el firewall**, y ninguna prueba de filtrado sería creíble. Por eso L1 solo tiene IP en `default` (WAN) y en `mgmt-citelis`.

## 2. Equipos, tarjetas y direcciones

### 2.1 Esquema de MAC

Las MAC son fijas y siguen el patrón **`52:54:00:c1:<red>:<equipo>`**. Sirve para que cloud-init y `netplan` configuren cada tarjeta **por MAC** (no por nombre, que puede cambiar) y para leer una MAC y saber de qué red es.

| Byte `<red>` | Red |
|---|---|
| `00` | WAN (`default`) |
| `10` | `red-servidores` |
| `20` | `red-lan` |
| `57` | `mgmt-citelis` |
| `58` | `prov-citelis` (retirada) |

### 2.2 Tabla de equipos

| Equipo | Tarjeta | Red | IP | MAC |
|---|---|---|---|---|
| `fw-citelis` | `vtnet0` (**WAN**) | `default` | DHCP (`192.168.122.x`) | `52:54:00:c1:00:01` |
| | `vtnet1` (**SERVIDORES**, `opt1`) | `red-servidores` | `192.168.10.1/24` | `52:54:00:c1:10:01` |
| | `vtnet2` (**LAN**, `lan`) | `red-lan` | `192.168.20.1/24` | `52:54:00:c1:20:01` |
| `srv-wazuh` | NIC única | `red-servidores` | `192.168.10.10/24`, gateway `192.168.10.1` | `52:54:00:c1:10:10` |
| `srv-citelis` | NIC única | `red-servidores` | `192.168.10.20/24`, gateway `192.168.10.1` | `52:54:00:c1:10:20` |
| `pc-admin` | NIC1 | `red-lan` | `192.168.20.10/24`, gateway `192.168.20.1` | `52:54:00:c1:20:10` |
| | NIC2 | `mgmt-citelis` | `192.168.57.10/24` (sin ruta por defecto; **`ip_forward=0`**) | `52:54:00:c1:57:10` |
| `pc-ventas` | NIC única | `red-lan` | `192.168.20.11/24`, gateway `192.168.20.1` | `52:54:00:c1:20:11` |

**Trampa de nombres en OPNsense:** el firewall llama **`lan`** a la interfaz de la red de usuarios (`vtnet2`) y **`opt1`** a la de servidores (`vtnet1`). En las reglas verás `lan` y `opt1`; en el diagrama, «LAN» y «SERVIDORES». El número de cada tarjeta virtual (`vtnet0`, `vtnet1`, `vtnet2`) lo define el **orden en que se conectan a la VM** (WAN, servidores, LAN) en el script de creación de redes y máquinas; el asistente de OPNsense las recibe en ese orden. Si alguien cambia el orden de las NIC, las reglas quedarían en la interfaz equivocada, por eso la verificación en vivo (§5) comprueba direcciones y reglas por interfaz.

Inicio de sesión de las máquinas (solo para operación; **las contraseñas no están en el repositorio**): `pc-admin` usa el usuario `vboxuser`; `pc-ventas`, el usuario `pc-ventas`; las máquinas con acceso solo por llave se alcanzan con la llave del laboratorio (ver [acceso §3](acceso-y-operacion.md#3-secretos-qué-hay-y-dónde-viven)).

## 3. Firewall `fw-citelis`

OPNsense 26.7. **Política de base: todo lo que no esté permitido explícitamente se bloquea.** Las reglas se evalúan de arriba abajo y la primera que coincide se aplica (`quick`).

### 3.1 Alias

| Alias | Tipo | Valor | Uso |
|---|---|---|---|
| `SRV_CITELIS` | Host | `192.168.10.20` | Servidor de la empresa |
| `SRV_WAZUH` | Host | `192.168.10.10` | SIEM Wazuh |
| `PC_ADMIN` | Host | `192.168.20.10` | Estación de administración |
| `WAZUH_AGENTES` | Puerto | `1514`, `1515` | Comunicación y alta de agentes Wazuh |
| `WEB` | Puerto | `80`, `443` | Navegación y actualizaciones |

### 3.2 Reglas (las «10 reglas»; no se modifican sin avisar al CISO)

**Interfaz LAN** (`lan`, entrada desde `red-lan`):

| # | Acción | Protocolo | Origen | Destino | Puerto | Qué permite o evita |
|---|---|---|---|---|---|---|
| **LAN-1** | Permitir | TCP | `PC_ADMIN` | `SRV_CITELIS` | 22 | Solo `pc-admin` administra el servidor por SSH |
| **LAN-2** | Permitir | TCP | `PC_ADMIN` | `SRV_WAZUH` | 443 | Solo `pc-admin` abre el dashboard de Wazuh |
| **LAN-3** | Permitir | TCP | red LAN | `SRV_CITELIS` | 443 | Todos los usuarios usan el ERP/ventas por HTTPS |
| **LAN-4** | Permitir | TCP | red LAN | `SRV_WAZUH` | `WAZUH_AGENTES` | Los agentes de los clientes reportan al SIEM |
| **LAN-5** | **Bloquear** | cualquiera | red LAN | red SERVIDORES | todos | Nada más de la LAN llega a los servidores |
| **LAN-6** | Permitir | TCP/UDP | red LAN | este firewall | 53 | Resolución de nombres |
| **LAN-7** | Permitir | TCP | red LAN | cualquiera | `WEB` | Navegación a Internet |

**Interfaz SERVIDORES** (`opt1`, entrada desde `red-servidores`):

| # | Acción | Protocolo | Origen | Destino | Puerto | Qué permite o evita |
|---|---|---|---|---|---|---|
| **SRV-1** | **Bloquear** | cualquiera | red SERVIDORES | red LAN | todos | Un servidor comprometido **no puede iniciar** conexiones hacia los usuarios |
| **SRV-2** | Permitir | TCP/UDP | red SERVIDORES | este firewall | 53 | Resolución de nombres |
| **SRV-3** | Permitir | TCP | red SERVIDORES | cualquiera | `WEB` | Solo actualizaciones (HTTP/HTTPS) |

**WAN:** sin reglas de entrada. Lo que llega desde Internet se bloquea (además, el NAT de libvirt no reenvía nada hacia dentro).

### 3.3 Qué más hace el firewall (y por qué importa)

| Elemento | Estado | Motivo |
|---|---|---|
| Dos reglas «Default allow LAN» (IPv4 e IPv6) | **Eliminadas** | Son reglas «permitir todo» que anularían LAN-5 |
| Regla automática *anti-lockout* | Activa | Evita quedar fuera del panel (acceso a `22/80/443` del propio firewall desde la LAN). **Riesgo aceptado:** cualquier equipo de la LAN puede ver la pantalla de acceso del panel; solo entra quien tenga la contraseña de `root`, que es aleatoria y vive en un archivo 600 |
| Panel web | Restringido a la interfaz LAN | No se ofrece en servidores ni en WAN |
| SSH del firewall | **Apagado** tras el cierre del aprovisionamiento | Se usó solo para configurar; se quitaron la interfaz temporal, la regla y la llave de `root` |
| NAT de salida | Automático | Las dos redes salen a Internet con la IP de la WAN |
| `dnsmasq` | Deshabilitado | Traía DHCP en la LAN y DNS alterno, que no queremos |
| Unbound (DNS) | Activo en LAN y SERVIDORES, **reenviando a `192.168.122.1`** | Si recursara desde los servidores raíz se saturaba (~4 s por consulta); reenviar baja a ~150 ms |

## 4. Matriz de comunicación (qué puede hablar con qué)

Leer como «origen → destino». ✅ permitido · ❌ bloqueado · ➖ no pasa por el firewall.

| Origen ↓ / Destino → | `srv-citelis` | `srv-wazuh` | Firewall (53 / panel) | Internet | Otra red interna |
|---|---|---|---|---|---|
| **`pc-admin`** | ✅ 22 (LAN-1), ✅ 443 (LAN-3) | ✅ 443 (LAN-2), ✅ 1514/1515 (LAN-4) | ✅ 53 (LAN-6) y panel (anti-lockout) | ✅ 80/443 (LAN-7) | — |
| **`pc-ventas`** | ✅ 443 (LAN-3) · ❌ 22 | ✅ 1514/1515 (LAN-4) · ❌ 443 · ❌ 55000 | ✅ 53 (LAN-6) | ✅ 80/443 (LAN-7) | — |
| **`srv-citelis`** | — | ➖ mismo segmento | ✅ 53 (SRV-2) | ✅ 80/443 (SRV-3) | ❌ hacia la LAN (SRV-1) |
| **`srv-wazuh`** | ➖ mismo segmento | — | ✅ 53 (SRV-2) | ✅ 80/443 (SRV-3) | ❌ hacia la LAN (SRV-1) |
| **Internet** | ❌ | ❌ | ❌ | — | ❌ (sin reglas de entrada) |
| **L1 (`vm-citelis`) por `mgmt-citelis`** | ❌ directo | ❌ directo | ❌ | — | ✅ **solo** hacia `pc-admin` NIC2 (`192.168.57.10`) |

Puntos finos para defender:

1. **Los dos servidores comparten segmento**, así que el tráfico entre `srv-citelis` y `srv-wazuh` (incluidos los agentes 1514/1515 de `srv-citelis`) **no atraviesa el firewall**. La protección ahí es el filtrado local de cada servidor (`ufw`), activo desde el 2-dic ([pruebas §5.1](pruebas-y-evidencias.md)).
2. `pc-admin` tiene dos tarjetas pero **no enruta** (`ip_forward=0`): la red de gestión no se convierte en un puente hacia la LAN.
3. «Bloqueado» en las pruebas significa que el comando **se ejecutó y el destino no respondió** (código de salida de comando). Un fallo de SSH, de transporte o «comando no encontrado» **no cuenta como bloqueado** ([pruebas §1](pruebas-y-evidencias.md#1-cómo-se-decide-que-una-prueba-pasa)).

## 5. Cómo verificar el firewall en vivo

Leer el XML de configuración **no basta**: puede decir «OK» aunque las reglas no estén activas. Se verifica en el propio firewall:

| Qué | Cómo |
|---|---|
| Reglas realmente cargadas | `pfctl -sr`: cada regla trae como etiqueta un UUID **determinista** (generado a partir de su nombre `LAN-1`…`SRV-3`), así se compara una por una |
| Interfaces y direcciones | `ifconfig`, `netstat -rn` |
| Qué escucha y en qué dirección | `sockstat -4 -l` |
| DNS | `drill` |

El script `36-verificar-fw-vivo.py` ejecuta **25 comprobaciones** de ese tipo y `40-opnsense-citelis.py --verificar` compara regla por regla campo por campo ([despliegue](despliegue-paso-a-paso.md)). Para ver el panel gráfico hay que entrar desde una máquina de la LAN (en la práctica `pc-admin`, que además es la **única** con acceso al dashboard de Wazuh por LAN-2); los puertos `18443` (OPNsense) y `19443` (Wazuh) de la laptop están reservados para túneles `ssh -L` encadenados a través de `pc-admin`. *El túnel completo desde la laptop aún no se ha abierto como prueba formal; el camino de red que usa sí está probado (P01 y P03).*

## 6. Referencias históricas

- [red/reglas-firewall.md](../red/reglas-firewall.md): las mismas reglas con los nombres del montaje en VirtualBox (`em0/em1/em2`, NAT `10.0.2.15`).
- [red/segmentacion.md](../red/segmentacion.md): propuesta de **tres** segmentos. **Descartada**: el profesor pidió dos.
