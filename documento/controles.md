# Selección de controles — Citelis Real Estate

**Responsable:** Vane (CISO)
**Fecha:** 2026-12-01
**Base:** `documento/analisis-riesgos-inventario.xlsx` (hoja "Evaluación de Riesgos"), `red/reglas-firewall.md`, `red/servidores.md`, `red/segmentacion.md`
**Marco:** ISO/IEC 27001:2022, Anexo A

## Cómo leer esta tabla
- **Tipo:** *preventivo* evita que el incidente ocurra, *detectivo* avisa cuando ocurre y *correctivo* ayuda a recuperarse.
- **Estado:** *Implementado* (hay evidencia en el repo), *Parcial* o *Pendiente*.
- La columna **R#** corresponde a la fila del riesgo en el Excel (R1 = fila 2).

## Controles por riesgo

| R# | Riesgo | Control | Tipo | Anexo A | Dónde se aplica | Estado |
|---|---|---|---|---|---|---|
| R1 | Ransomware en la base de datos | Segmentación: la LAN solo llega a `srv-citelis` por 443 (regla LAN-3) y lo demás se bloquea (LAN-5) | Preventivo | 8.22 | `fw-citelis` | Implementado |
| R1 | Ransomware en la base de datos | Respaldo diario de la base de datos fuera de `srv-citelis` y prueba de restauración | Correctivo | 8.13 | `srv-citelis` | Parcial: respaldo diario de BD y documentos (`citelis-respaldo.timer`, 7 copias) y restauración probada el 2-dic con conteos iguales; falta copia fuera del servidor |
| R1 | Ransomware en la base de datos | Monitoreo de integridad de archivos (FIM) con el agente Wazuh | Detectivo | 8.16 | Wazuh, agente en `srv-citelis` | Implementado: FIM en tiempo real sobre `htdocs/conf` del ERP y `/etc/ssh/sshd_config.d` (2-dic) |
| R2 | Filtración de datos personales | Base de datos escuchando solo en 127.0.0.1 | Preventivo | 8.3 | `srv-citelis` | Implementado: MariaDB en 127.0.0.1:3306; desde la LAN el 3306 no responde (2-dic) |
| R2 | Filtración de datos personales | Usuario de base de datos con mínimos privilegios y respaldos cifrados | Preventivo | 8.2, 8.24 | `srv-citelis` | Parcial: `dolibarr_user` solo con permisos sobre la BD `dolibarr`; respaldos con permisos 600 pero sin cifrar |
| R2 | Filtración de datos personales | Aviso de privacidad y tratamiento conforme a la LFPDPPP | Preventivo | 5.34 | Portal y ERP | Pendiente |
| R3 | Fuerza bruta a SSH | SSH permitido solo desde `pc-admin` (LAN-1); prueba 2 OK | Preventivo | 8.20 | `fw-citelis` | Implementado |
| R3 | Fuerza bruta a SSH | SSH solo con llaves y sin acceso root | Preventivo | 8.5 | `srv-citelis` | Implementado: `PasswordAuthentication no`, `PermitRootLogin no`, `MaxAuthTries 3` y Fail2ban (jaula `sshd`) |
| R3 | Fuerza bruta a SSH | Alerta de Wazuh por intentos fallidos de SSH | Detectivo | 8.16 | Wazuh | Parcial (agente activo) |
| R4 | SQL injection o XSS en el portal | Portal en la nube, sin conexión a la red interna | Preventivo | 8.22 | Cloudflare | Implementado (por diseño) |
| R4 | SQL injection o XSS en el portal | WAF de Cloudflare: ruleset administrado gratuito y reglas personalizadas | Preventivo | 8.26 | Cloudflare | Pendiente (Edgar) |
| R5 | DDoS o bots contra el portal | Proxy de Cloudflare y regla de rate limiting | Preventivo | 8.20 | Cloudflare | Pendiente (Edgar) |
| R6 | Phishing a Finanzas | Capacitación contra phishing al personal de Finanzas y Ventas | Preventivo | 6.3 | Personas | Pendiente |
| R6 | Phishing a Finanzas | La LAN solo navega por 80/443 (LAN-7); opcional, listas de bloqueo en el DNS | Preventivo | 8.23 | `fw-citelis` | Implementado (navegación); DNS opcional |
| R6 | Phishing a Finanzas | Agente Wazuh en los equipos de usuarios | Detectivo | 8.7, 8.16 | `pc-admin`, `pc-ventas` | Implementado: 3 agentes *Active* (`srv-citelis` 001, `pc-ventas` 002, `pc-admin` 003) |
| R7 | Movimiento lateral desde la LAN | LAN bloqueada hacia SERVIDORES (LAN-5) y SERVIDORES bloqueados hacia la LAN (SRV-1); pruebas 2, 4 y 6 OK | Preventivo | 8.22 | `fw-citelis` | Implementado |
| R7 | Movimiento lateral desde la LAN | Firewall `ufw` en cada equipo (el tráfico dentro de la LAN no pasa por `fw-citelis`) | Preventivo | 8.20 | Todos los equipos | Implementado (2-dic): entrada denegada por defecto en `srv-citelis`, `srv-wazuh`, `pc-admin` y `pc-ventas`, abiertos solo los puertos del diagrama |
| R8 | Acceso no autorizado al panel de OPNsense | Reglas por defecto "LAN a cualquiera" eliminadas; contraseña de root fuera del repo | Preventivo | 8.9, 5.17 | `fw-citelis` | Implementado |
| R8 | Acceso no autorizado al panel de OPNsense | Panel solo desde `pc-admin` (desactivar anti-lockout) y quitar el reenvío temporal 8443 | Preventivo | 8.2 | `fw-citelis` | Parcial: el reenvío 8443 ya no existe (el laboratorio corre en KVM sin exposición a Internet); falta limitar el panel a `pc-admin` |
| R9 | Caída o compromiso de Wazuh | Dashboard solo desde `pc-admin` (prueba 4 OK) y API 55000 bloqueada (prueba 6 OK) | Preventivo | 8.20 | `fw-citelis` | Implementado |
| R9 | Caída o compromiso de Wazuh | Enviar los logs de `fw-citelis` a Wazuh y revisar las alertas a diario | Detectivo | 8.15, 8.16 | `fw-citelis`, Wazuh | Pendiente |
| R10 | Vulnerabilidades sin parchear | Actualizaciones semanales (servidores salen por 80/443, prueba 9 OK) y detección de vulnerabilidades de Wazuh | Preventivo | 8.8 | Servidores y clientes | Parcial |
| R11 | Falla de la laptop anfitriona | Laboratorio movido a un servidor dedicado (discos en RAID-1) y reconstruible con scripts; los snapshots de VirtualBox ya no existen | Correctivo | 8.13 | Servidor del laboratorio | Implementado |
| R11 | Falla de la laptop anfitriona | Copia de los discos de las VMs fuera del servidor | Correctivo | 8.13, 8.14 | Servidor del laboratorio | Pendiente |
| R12 | Contraseñas expuestas en el repo o en chats | Regla del equipo de no subir secretos; gestor de contraseñas; revisión antes de cada subida | Preventivo | 5.17 | Equipo y repositorio | Implementado (regla); gestor pendiente |
| R13 | Secuestro de la cuenta de Cloudflare | MFA en Cloudflare y en el registrador del dominio | Preventivo | 5.17, 8.5 | Cloudflare | Pendiente (Edgar) |

## Resumen
- **Implementados con evidencia:** segmentación y reglas de `fw-citelis`; accesos restringidos a SSH, dashboard y API de Wazuh; 3 agentes Wazuh activos; FIM del ERP; MariaDB solo local; SSH solo con llaves y Fail2ban; `ufw` en los 4 equipos; respaldo diario del ERP con restauración probada.
- **Pendientes:** panel del firewall solo desde `pc-admin` (R8), WAF y rate limiting (R4, R5), logs del firewall a Wazuh (R9) y copia de respaldos fuera del servidor (R1, R11).
- **Actualización del 2-dic:** los estados se revisaron contra el laboratorio desplegado en el servidor dedicado (KVM); la evidencia está en `laboratorio/pruebas-y-evidencias.md` y `apps/erp-desplegado.md`.
- **Riesgo que se acepta por ahora:** la capacitación contra phishing (R6) y la LFPDPPP (R2) no se pueden demostrar en el laboratorio; quedan como controles de política.
