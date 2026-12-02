# Reglas y alias de `fw-citelis` (OPNsense)

> 🕓 **Nombres de dispositivo históricos.** Las **reglas y alias** de abajo son las mismas **10 reglas** que están vigentes en Scaleway (LAN-1…LAN-7, SRV-1…SRV-3). Lo que cambió: las interfaces ya no son `em0/em1/em2` sino `vtnet0/1/2`, la WAN ya no es la NAT de VirtualBox `10.0.2.15` sino la NAT de libvirt (`192.168.122.0/24`), y el DNS de reenvío ya no es `10.0.2.3` sino `192.168.122.1`. Versión vigente con la matriz de comunicación: [laboratorio/redes-y-firewall.md](../laboratorio/redes-y-firewall.md).

Estado real configurado el 2026-11-30. Sigue el diseño de [guia-infraestructura.md](guia-infraestructura.md), secciones 2.5 a 2.7. Todo lo no permitido queda bloqueado.

## Interfaces
| Interfaz | Dispositivo | Red | IP del firewall |
|---|---|---|---|
| WAN | em0 | NAT de VirtualBox | 10.0.2.15 (DHCP) |
| SERVIDORES (OPT1) | em1 | red-servidores 192.168.10.0/24 | 192.168.10.1 |
| LAN | em2 | red-lan 192.168.20.0/24 | 192.168.20.1 |

Hostname: `fw-citelis`. Unbound DNS escucha en LAN y SERVIDORES. NAT saliente: automático.

**DNS (ajuste del 2026-12-01):** Unbound resolvía desde los servidores raíz y se saturaba (~4 s por consulta); los clientes daban "Temporary failure in name resolution". Se agregó el reenvío a la DNS de VirtualBox con el archivo `/usr/local/etc/unbound.opnsense.d/fwd.conf`:

```
forward-zone:
 name: "."
 forward-addr: 10.0.2.3
```

Aplicar con `configctl unbound restart`. Con esto la consulta tarda ~150 ms.

## Alias
| Alias | Tipo | Valor |
|---|---|---|
| SRV_CITELIS | Host | 192.168.10.20 |
| SRV_WAZUH | Host | 192.168.10.10 |
| PC_ADMIN | Host | 192.168.20.10 |
| WAZUH_AGENTES | Puerto | 1514, 1515 |
| WEB | Puerto | 80, 443 |

## Reglas en LAN (de arriba hacia abajo)
| # | Acción | Protocolo | Origen | Destino | Puerto |
|---|---|---|---|---|---|
| 1 | Permitir | TCP | PC_ADMIN | SRV_CITELIS | 22 |
| 2 | Permitir | TCP | PC_ADMIN | SRV_WAZUH | 443 |
| 3 | Permitir | TCP | LAN net | SRV_CITELIS | 443 |
| 4 | Permitir | TCP | LAN net | SRV_WAZUH | WAZUH_AGENTES |
| 5 | **Bloquear** | cualquiera | LAN net | SERVIDORES net | todos |
| 6 | Permitir | TCP/UDP | LAN net | este firewall | 53 |
| 7 | Permitir | TCP | LAN net | cualquiera | WEB |

Se eliminaron las reglas por defecto "Default allow LAN to any" (IPv4) y "Default allow LAN IPv6 to any". Queda la regla automática anti-lockout de OPNsense (acceso al panel desde LAN).

## Reglas en SERVIDORES
| # | Acción | Protocolo | Origen | Destino | Puerto |
|---|---|---|---|---|---|
| 1 | **Bloquear** | cualquiera | SERVIDORES net | LAN net | todos |
| 2 | Permitir | TCP/UDP | SERVIDORES net | este firewall | 53 |
| 3 | Permitir | TCP | SERVIDORES net | cualquiera | WEB |

## WAN
Sin reglas de entrada. Todo lo que llega desde internet queda bloqueado.

## Pendiente
- Snapshot `reglas-base` de `fw-citelis` (después de comprobar el panel desde `pc-admin`).
- Las 11 pruebas de filtrado cuando existan `srv-wazuh`, `srv-citelis` y `pc-ventas`.
