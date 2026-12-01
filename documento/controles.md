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
| R1 | Ransomware en la base de datos | Respaldo diario de la base de datos fuera de `srv-citelis` y prueba de restauración | Correctivo | 8.13 | `srv-citelis` | Pendiente |
| R1 | Ransomware en la base de datos | Monitoreo de integridad de archivos (FIM) con el agente Wazuh | Detectivo | 8.16 | Wazuh, agente en `srv-citelis` | Parcial (agente activo) |
| R2 | Filtración de datos personales | Base de datos escuchando solo en 127.0.0.1 | Preventivo | 8.3 | `srv-citelis` | Pendiente (lo confirma Edgar) |
| R2 | Filtración de datos personales | Usuario de base de datos con mínimos privilegios y respaldos cifrados | Preventivo | 8.2, 8.24 | `srv-citelis` | Pendiente |
| R2 | Filtración de datos personales | Aviso de privacidad y tratamiento conforme a la LFPDPPP | Preventivo | 5.34 | Portal y ERP | Pendiente |
| R3 | Fuerza bruta a SSH | SSH permitido solo desde `pc-admin` (LAN-1); prueba 2 OK | Preventivo | 8.20 | `fw-citelis` | Implementado |
| R3 | Fuerza bruta a SSH | SSH solo con llaves y sin acceso root | Preventivo | 8.5 | `srv-citelis` | Pendiente (lo confirma Abraham) |
| R3 | Fuerza bruta a SSH | Alerta de Wazuh por intentos fallidos de SSH | Detectivo | 8.16 | Wazuh | Parcial (agente activo) |
| R4 | SQL injection o XSS en el portal | Portal en la nube, sin conexión a la red interna | Preventivo | 8.22 | Cloudflare | Implementado (por diseño) |
| R4 | SQL injection o XSS en el portal | WAF de Cloudflare: ruleset administrado gratuito y reglas personalizadas | Preventivo | 8.26 | Cloudflare | Pendiente (Edgar) |
| R5 | DDoS o bots contra el portal | Proxy de Cloudflare y regla de rate limiting | Preventivo | 8.20 | Cloudflare | Pendiente (Edgar) |
| R6 | Phishing a Finanzas | Capacitación contra phishing al personal de Finanzas y Ventas | Preventivo | 6.3 | Personas | Pendiente |
| R6 | Phishing a Finanzas | La LAN solo navega por 80/443 (LAN-7); opcional, listas de bloqueo en el DNS | Preventivo | 8.23 | `fw-citelis` | Implementado (navegación); DNS opcional |
| R6 | Phishing a Finanzas | Agente Wazuh en los equipos de usuarios | Detectivo | 8.7, 8.16 | `pc-admin`, `pc-ventas` | Parcial (activo en `pc-ventas`, falta `pc-admin`) |
| R7 | Movimiento lateral desde la LAN | LAN bloqueada hacia SERVIDORES (LAN-5) y SERVIDORES bloqueados hacia la LAN (SRV-1); pruebas 2, 4 y 6 OK | Preventivo | 8.22 | `fw-citelis` | Implementado |
| R7 | Movimiento lateral desde la LAN | Firewall `ufw` en cada equipo (el tráfico dentro de la LAN no pasa por `fw-citelis`) | Preventivo | 8.20 | Todos los equipos | Pendiente |
| R8 | Acceso no autorizado al panel de OPNsense | Reglas por defecto "LAN a cualquiera" eliminadas; contraseña de root fuera del repo | Preventivo | 8.9, 5.17 | `fw-citelis` | Implementado |
| R8 | Acceso no autorizado al panel de OPNsense | Panel solo desde `pc-admin` (desactivar anti-lockout) y quitar el reenvío temporal 8443 | Preventivo | 8.2 | `fw-citelis`, VirtualBox | Pendiente |
| R9 | Caída o compromiso de Wazuh | Dashboard solo desde `pc-admin` (prueba 4 OK) y API 55000 bloqueada (prueba 6 OK) | Preventivo | 8.20 | `fw-citelis` | Implementado |
| R9 | Caída o compromiso de Wazuh | Enviar los logs de `fw-citelis` a Wazuh y revisar las alertas a diario | Detectivo | 8.15, 8.16 | `fw-citelis`, Wazuh | Pendiente |
| R10 | Vulnerabilidades sin parchear | Actualizaciones semanales (servidores salen por 80/443, prueba 9 OK) y detección de vulnerabilidades de Wazuh | Preventivo | 8.8 | Servidores y clientes | Parcial |
| R11 | Falla de la laptop anfitriona | Snapshots de VirtualBox (`reglas-base`, `wazuh-instalado-con-agente`, `citelis-instalado-con-agente`) | Correctivo | 8.13 | VirtualBox | Implementado |
| R11 | Falla de la laptop anfitriona | Copia de los snapshots a un disco externo y laptop conectada al cargador | Correctivo | 8.13, 8.14 | Laptop de Abraham | Pendiente |
| R12 | Contraseñas expuestas en el repo o en chats | Regla del equipo de no subir secretos; gestor de contraseñas; revisión antes de cada subida | Preventivo | 5.17 | Equipo y repositorio | Implementado (regla); gestor pendiente |
| R13 | Secuestro de la cuenta de Cloudflare | MFA en Cloudflare y en el registrador del dominio | Preventivo | 5.17, 8.5 | Cloudflare | Pendiente (Edgar) |

## Resumen
- **Implementados con evidencia:** segmentación y reglas de `fw-citelis`, accesos restringidos a SSH, dashboard y API de Wazuh, agente Wazuh en `srv-citelis` y `pc-ventas`, y snapshots.
- **Prioridad antes de la evaluación:** panel del firewall solo desde `pc-admin` y quitar el 8443 (R8), SSH con llaves (R3), WAF y rate limiting (R4, R5), agente en `pc-admin` (R6) y logs del firewall a Wazuh (R9).
- **Riesgo que se acepta por ahora:** la capacitación contra phishing (R6) y la LFPDPPP (R2) no se pueden demostrar en el laboratorio; quedan como controles de política.
