# Resultados finales del laboratorio de Citelis Real Estate (2 de diciembre de 2026)

Fuente: ejecución real en el laboratorio. Todo lo que aquí aparece fue comprobado; lo no comprobado se marca como pendiente.

## 1. Dónde corre
- Servidor físico dedicado rentado por horas (Scaleway Elastic Metal): Intel Xeon E5-2620 v2 (Ivy Bridge), discos en RAID-1, Ubuntu 24.04, una IPv4 pública. Solo expone SSH con llave y una VPN WireGuard.
- VM dedicada `vm-citelis` (KVM con virtualización anidada; 48 GiB de RAM, 10 vCPU, 300 GiB) que contiene las 5 VMs del laboratorio en KVM/libvirt.
- Acceso del equipo: WireGuard (un perfil por integrante, solo llega a `vm-citelis`) y SSH con llave. Ningún puerto del laboratorio se publica en Internet.
- Etapa previa (30-nov y 1-dic): el mismo diseño en VirtualBox sobre una laptop; se probó parcialmente y se eliminó el 1-dic sin copia (lección aprendida). VirtualBox anidado tardó 88.96 s en la compuerta de arranque frente a 16.5 s de KVM (límite 45 s), por eso el laboratorio final usa KVM.

## 2. Máquinas
| VM | Función | IP | Recursos | Software |
|---|---|---|---|---|
| fw-citelis | Firewall, router, DNS (Unbound), NAT | WAN vtnet0 · vtnet1 192.168.10.1 · vtnet2 192.168.20.1 | 1 vCPU / 2 GB / 16 GB | OPNsense 26.7 |
| srv-wazuh | XDR/SIEM todo-en-uno | 192.168.10.10 | 4 / 8 GB / 60 GB | Ubuntu Server 26.04.1 + Wazuh 4.14.11 (indexer `wazuh-citelis-idx`) |
| srv-citelis | Servidor de la empresa | 192.168.10.20 | 2 / 4 GB / 40 GB | Ubuntu Server 26.04.1 + Dolibarr 24.0.2, Apache, PHP 8.5, MariaDB 11.8, SFTP |
| pc-admin | Administración y Finanzas | 192.168.20.10 | 1 / 3 GB / 25 GB | Ubuntu 24.04 + escritorio mínimo + agente Wazuh |
| pc-ventas | Ventas y Arrendamientos | 192.168.20.11 | 2 / 3 GB / 25 GB | Ubuntu 24.04 + escritorio mínimo + agente Wazuh |

## 3. Filtrado
- `fw-citelis`: denegación por defecto y 10 reglas (LAN-1 a LAN-7 y SRV-1 a SRV-3, ver `repo/red/reglas-firewall.md`), escritas en el formato MVC de OPNsense 26.7. Se eliminaron las reglas de fábrica «Default allow LAN». Verificación en vivo de `pf`: 25/25.
- `ufw` en los 4 equipos (2-dic), con entrada denegada por defecto:
  - srv-citelis: 22 solo desde pc-admin; 443 y 80 (redirige a 443) desde la LAN.
  - srv-wazuh: 1514/1515 desde srv-citelis y la LAN; 443 solo desde pc-admin; 22 desde srv-citelis y pc-admin (ruta de operación).
  - pc-ventas: 22 solo desde pc-admin. pc-admin: 22 solo por la interfaz de gestión.

## 4. Pruebas automáticas (`60-pruebas-citelis.sh`, 2-dic 02:07–02:09 CST, código de salida 0)
Entra a cada máquina solo por la ruta de operación (gestión → pc-admin → reglas del firewall). En las pruebas de bloqueo, un fallo de transporte de SSH no cuenta como bloqueo.

| ID | Desde → hacia | Esperado | Resultado |
|---|---|---|---|
| PRE (16) | Sin interfaces, redes, semillas ni IPs de aprovisionamiento | Ninguno | OK |
| TOPO | La red de gestión solo llega a pc-admin | Sí | OK |
| P01 | pc-admin → srv-citelis:22 (LAN-1) | Conecta | OK |
| P02 | pc-ventas → srv-citelis:22 | Bloqueado | OK |
| P03 | pc-admin → https://192.168.10.10 (LAN-2) | Conecta | OK |
| P04 | pc-ventas → srv-wazuh:443 | Bloqueado | OK |
| P05 | pc-ventas → srv-wazuh:1514 (LAN-4) | Conecta | OK |
| P06 | pc-ventas → srv-wazuh:55000 (API) | Bloqueado | OK |
| P07 | pc-ventas → https://192.168.10.20 (ERP, LAN-3) | Conecta | OK |
| P08 | srv-citelis → ping 192.168.20.10 (SRV-1) | Bloqueado | OK |
| P09 | srv-citelis → apt-get update (SRV-2/3) | Funciona | OK |
| P10 | pc-ventas → HTTPS a Internet (LAN-6/7) | Funciona | OK |
| P11/V1 | Manager: 000 + 3 agentes Active (srv-citelis 001, pc-ventas 002, pc-admin 003) | 4 entradas | OK |
| V4 | Huellas de `client.keys` y de la CA de Citelis registradas | — | OK |
| V5 | Evento benigno con marcador único desde pc-ventas → alerta de la regla 100101 en srv-wazuh | Alerta | OK |
| V6 | Indexer `wazuh-citelis-idx` en verde, solo agentes de Citelis | — | OK |
| V8 | El registro de agentes (authd) rechaza una contraseña inválida | Rechazo | OK |

## 5. Pruebas manuales del 2-dic
| Desde | Prueba | Resultado |
|---|---|---|
| pc-ventas | ERP https://192.168.10.20 | 200 y formulario de login |
| srv-citelis | Login `admin` correcto / contraseña incorrecta | Aceptado / rechazado |
| pc-ventas | https://192.168.10.20/install/ | 403 (instalador bloqueado) |
| pc-ventas | srv-citelis:22 y :3306 | Bloqueados |
| pc-ventas | srv-citelis:80 | Sin respuesta (el firewall solo permite 443) |
| pc-ventas | pc-admin:22 (movimiento lateral) | Bloqueado por ufw |
| pc-ventas | example.com:8443 | Bloqueado |
| pc-ventas | Panel del firewall 192.168.20.1:443 | **Responde: hallazgo pendiente (riesgo R8)** |
| pc-admin | SFTP con llave a `sftp-ventas` | Entra a /docs, sube un archivo, no ve /etc; shell rechazada |
| srv-citelis | Respaldo + restauración en BD temporal | Conteos iguales (2 terceros, 1 usuario, 275 tablas) |

## 6. Problemas encontrados y soluciones (laboratorio final)
1. VirtualBox anidado demasiado lento (88.96 s) → cambio a KVM (16.5 s).
2. En OPNsense 26.7 las reglas viven en el modelo MVC; escribirlas en `<filter>` habría dejado la LAN abierta y «verificada OK» → reglas en MVC y verificación en vivo con `pf`.
3. pc-ventas y pc-admin sin IPv4 tras instalar el escritorio (NetworkManager) → `netplan apply` y reinicio de comprobación.
4. Prueba TOPO con falso fallo (el script contaba la red en `net-list`) → corrección del script y repetición.
5. El `ossec.conf` real de Wazuh tiene 2 bloques raíz; un parser XML estándar habría fallado → edición por expresiones y validación con `wazuh-analysisd -t`.
6. El instalador de Dolibarr exige `conf.php` escribible → permiso temporal solo durante la instalación; después solo lectura e instalador bloqueado.
7. Riesgo de quedarse sin acceso al activar `ufw` → reversión automática a 5 minutos en cada cambio.
8. Pérdida total del laboratorio de la etapa previa por borrarlo sin copia → reconstrucción por scripts en una noche; queda pendiente la copia externa.

## 7. Pendiente real
- Portal web detrás del WAF de Cloudflare (falta dominio).
- Panel de OPNsense accesible desde toda la LAN (R8).
- Registros de fw-citelis hacia Wazuh (R9).
- Copia de respaldos y discos de VMs fuera del servidor (R1, R11).
- Ensayo de ataque del equipo contrario (lo hace el profesor en la evaluación).
