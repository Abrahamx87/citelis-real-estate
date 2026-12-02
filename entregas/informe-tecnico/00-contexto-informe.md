# Contexto para la redacción del informe — Citelis Real Estate (Proyecto Unidad 4)

> Preparado el 2026-12-01 a partir de una revisión completa del repositorio
> `https://github.com/Abrahamx87/citelis-real-estate`.
> **El clon es solo de lectura para este trabajo:** no hacer commits, push ni cambios de rama en él.
> El informe técnico se redactó en esta carpeta.

---

## 1. Qué es el proyecto

- **Materia:** Ingeniería en Ciberseguridad, Instituto Tecnológico de Morelia (grupo B).
- **Proyecto:** Unidad 4. Infraestructura híbrida (local + nube) con controles de seguridad.
- **Caso de estudio:** Citelis Real Estate, inmobiliaria. Es una **empresa real asignada por el profesor**. El equipo simula ser su área de TI en un laboratorio privado de máquinas virtuales con datos de prueba. **No llamarla "ficticia" ni "inventada"** (regla explícita de `CONTEXTO.md`).
- **Evaluación:** miércoles **2 de diciembre de 2026**. Un equipo contrario pondrá a prueba los controles.
- **Qué pide el profesor:** página en la nube con WAF (Vercel o Cloudflare); red interna con **dos segmentos** (servidores y LAN); servidor XDR Wazuh; servidor de propósito específico (ventas, FTP, SSH, base de datos, ERP); 2 clientes con agente XDR; filtrado entre redes.
- **Entregables:** (1) diagrama de red, (2) documento con organigrama, activos, riesgos y controles, (3) plan de respuesta a incidentes, (4) laboratorio funcional.

### Equipo
| Rol | Persona | Carpeta |
|---|---|---|
| CEO | Moy | `documento/` (organigrama), `red/` (diagrama final) |
| CISO | Vane | `documento/`, `incidentes/` |
| Gerente de Infraestructura | Abraham (anfitrión del laboratorio) | `red/` |
| Gerente de Aplicaciones | Edgar | `apps/` |

Forma de trabajo: cada integrante usa una IA (todos usaron Claude) que lee `CONTEXTO.md` del repo. Cada avance se registra en `bitacora.md`. Regla: nunca subir contraseñas, llaves ni tokens.

---

## 2. Fuentes y cómo leerlas

**Rama `main`** (56 commits, 30-nov y 1-dic-2026):

| Archivo | Contenido | Uso en el informe |
|---|---|---|
| `README.md` | Plan, roles, entregables, orden del laboratorio, cronograma | Introducción, metodología |
| `CONTEXTO.md` | Datos maestros: red, IPs, decisiones, filtrado propuesto | Diseño original |
| `bitacora.md` | 30 filas de avance (la mayoría de Abraham) | Implementación, problemas, cronología |
| `documento/organigrama.md` + `.png` | Organigrama propuesto (5 áreas + TI) | Organización |
| `documento/analisis-riesgos-inventario.xlsx` | Plantilla del profesor: 15 activos, 13 riesgos (versión anterior, ver rama) | Activos y riesgos |
| `red/guia-infraestructura.md` | Guía de 8 fases: VMs, OPNsense, Wazuh, clientes, 11 pruebas | Implementación (diseño) |
| `red/reglas-firewall.md` | **Estado real** de alias y reglas de `fw-citelis` + ajuste de DNS | Filtrado (fuente de verdad) |
| `red/servidores.md` | Inventario real de VMs, versiones, estado de las 11 pruebas, snapshots | Implementación, pruebas |
| `red/segmentacion.md` | Matriz de comunicación, `ufw` por equipo, pruebas con `nmap` | Filtrado (**ver inconsistencia 1**) |
| `red/diagrama-red.png` / `.drawio` | Diagrama final con 2 segmentos | Arquitectura (insertar como figura) |
| `red/evidencias/*.jpg` | Capturas de pruebas 2, 4, 5, 6 (`nc`) y 10 (`wget`) | Evidencias |
| `roles/*.md` | Tareas y prompt de cada rol | Metodología |
| `apps/`, `incidentes/` | **Solo README** en `main` | — |

**Rama `origin/claude/project-thread-q76m97` (NO fusionada en `main`)**: 4 commits del 1-dic con el trabajo del CISO. Leer con `git show`:

```powershell
git show main:documento/controles.md
git show main:incidentes/plan-respuesta.md
```

| Archivo (solo en la rama) | Contenido |
|---|---|
| `documento/controles.md` | 26 controles para los 13 riesgos, tipo, referencia ISO/IEC 27001:2022 Anexo A, dónde se aplica y estado |
| `incidentes/plan-respuesta.md` | Plan con etapas NIST SP 800-61, equipo de respuesta, 4 severidades, 3 escenarios (ransomware en `pc-admin`, phishing a Finanzas, ataque al portal) y plantilla de reporte |
| `documento/soa.xlsx` | Declaración de Aplicabilidad: 93 controles del Anexo A con status (escala Inexistente…Optimizado) y justificación; según la bitácora, 2 "No Aplica" y 11 por confirmar |
| `documento/analisis-riesgos-inventario.xlsx` | Versión actualizada del Excel (agente Wazuh activo en `pc-ventas`) → **usar esta versión** |

Los `.xlsx` binarios se extraen con `git show origin/claude/project-thread-q76m97:<ruta> > <archivo>` a una carpeta temporal y se leen con `openpyxl` (instalado en el Python del usuario; ejecutar el script desde fuera del repo).

---

## 3. Datos maestros (estado real al 1-dic-2026)

### Anfitrión
Laptop de Abraham, 32 GB de RAM, Windows, **VirtualBox 7.2.22**, carpeta `C:\Lab-Citelis\` (`ISOs`, `VMs`, `Evidencias`…). VirtualBox corre sobre el hipervisor de Windows (motor "native API"), lo que hace muy lentas las VMs (VBS no se pudo desactivar).

### Segmentos
| Segmento | Red interna VirtualBox | Red | Gateway/DNS |
|---|---|---|---|
| SERVIDORES | `red-servidores` | 192.168.10.0/24 | 192.168.10.1 |
| LAN (usuarios) | `red-lan` | 192.168.20.0/24 | 192.168.20.1 |
| WAN | NAT de VirtualBox | 10.0.2.15 (DHCP) | — |
| Nube | Cloudflare | `portal-citelis` | **no implementado** |

### Máquinas virtuales
| VM | Función | SO / software | IP | Recursos |
|---|---|---|---|---|
| `fw-citelis` | Firewall/router | OPNsense 26.7 (UFS) | em0 WAN 10.0.2.15 · em1 SERVIDORES 192.168.10.1 · em2 LAN 192.168.20.1 | 1 CPU, 2 GB, 16 GB |
| `srv-wazuh` | SIEM/XDR | Ubuntu Server 26.04.1 + Wazuh 4.14.11 todo-en-uno (indexer, manager, filebeat, dashboard) | 192.168.10.10 | 4 CPU, 8192 MB al crearla (ver inconsistencia 5), 60 GB, `/` 57.9 GB LVM |
| `srv-citelis` | Servidor de la empresa | Ubuntu Server 26.04.1 + agente Wazuh 4.14.11 (ID 001). **Sin ERP ni base de datos todavía** | 192.168.10.20 | 2 CPU, 4 GB, 40 GB, `/` 37.9 GB |
| `pc-admin` | Administración y Finanzas; único con SSH y dashboard | Ubuntu Desktop 24.04.5 + agente | 192.168.20.10 | 1 CPU, 3 GB, I/O APIC off, paravirt. Ninguno, VBoxSVGA 128 MB |
| `pc-ventas` | Ventas y Arrendamientos | Ubuntu Desktop 24.04.5.1 + agente (ID 002) | 192.168.20.11 (estática con `nmcli`) | 2 CPU, 3 GB, 25 GB |

Usuarios documentados (sin contraseñas): `admincitelis` en servidores, `vboxuser` en `pc-admin`, `pc-ventas` en `pc-ventas`, `admin` en el dashboard de Wazuh. **Ninguna contraseña está en el repo y ninguna debe aparecer en el informe.**

### Firewall `fw-citelis` (fuente: `red/reglas-firewall.md`)
- Alias: `SRV_CITELIS` 192.168.10.20 · `SRV_WAZUH` 192.168.10.10 · `PC_ADMIN` 192.168.20.10 · `WAZUH_AGENTES` 1514,1515 · `WEB` 80,443.
- **LAN (7 reglas, en orden):** 1 Pass TCP PC_ADMIN→SRV_CITELIS:22 · 2 Pass TCP PC_ADMIN→SRV_WAZUH:443 · 3 Pass TCP LAN net→SRV_CITELIS:443 · 4 Pass TCP LAN net→SRV_WAZUH:WAZUH_AGENTES · 5 **Block** LAN net→SERVIDORES net · 6 Pass TCP/UDP LAN net→firewall:53 · 7 Pass TCP LAN net→cualquiera:WEB.
- **SERVIDORES (3 reglas):** 1 **Block** SERVIDORES net→LAN net · 2 Pass TCP/UDP →firewall:53 · 3 Pass TCP →cualquiera:WEB.
- **WAN:** sin reglas de entrada. NAT saliente automático.
- Se eliminaron "Default allow LAN to any" (IPv4 e IPv6). **La regla anti-lockout sigue activa** (cualquier equipo de la LAN puede llegar al panel).
- **DNS:** Unbound en LAN y SERVIDORES. El 1-dic se saturaba recursando desde los servidores raíz (~4 s/consulta). Se agregó reenvío a 10.0.2.3 en `/usr/local/etc/unbound.opnsense.d/fwd.conf` → ~150 ms.
- **Acceso temporal:** reenvío de puerto en VirtualBox `panel-opnsense` 127.0.0.1:8443 → 10.0.2.15:443 (solo localhost del anfitrión). **Sigue configurado**; está pendiente quitarlo.

### Pruebas de filtrado (Fase 7, fuente: `red/servidores.md` + bitácora)
| # | Prueba | Esperado | Estado |
|---|---|---|---|
| 1 | pc-admin → SSH 192.168.10.20 | conecta | Pendiente |
| 2 | pc-ventas → 192.168.10.20:22 | bloqueado | **OK** (timed out, evidencia) |
| 3 | pc-admin → https://192.168.10.10 | abre | Pendiente |
| 4 | pc-ventas → 192.168.10.10:443 | bloqueado | **OK** (evidencia) |
| 5 | pc-ventas → 192.168.10.10:1514 | conecta | **OK** (succeeded, evidencia) |
| 6 | pc-ventas → 192.168.10.10:55000 | bloqueado | **OK** (evidencia) |
| 7 | pc-ventas → https://192.168.10.20 (ERP) | abre | Pendiente (no hay ERP) |
| 8 | srv-citelis → ping 192.168.20.10 | bloqueado | Pendiente |
| 9 | srv-citelis → `apt update` | funciona | **OK** (sin captura) |
| 10 | pc-ventas → HTTPS a Internet | funciona | **OK** (`wget`, 200 OK, evidencia) |
| 11 | 3 agentes Active | 3 activos | Parcial: `agent_control -l` listó 000, 001 y 002; el servicio de `pc-admin` quedó `active` pero falta verlo en el manager/dashboard |

Pruebas adicionales positivas registradas en la bitácora: el instalador de Ubuntu en `srv-wazuh` alcanzó `archive.ubuntu.com` (reglas SRV-2/3); `srv-wazuh` descargó el instalador de Wazuh por 443; `pfctl -si` confirmó el filtro activo; ping de `srv-wazuh` al firewall sin respuesta (esperado: SRV-2 solo permite DNS).

### Snapshots
`fw-citelis`=`reglas-base`; `srv-wazuh`=`wazuh-instalado-con-agente`; `srv-citelis`=`citelis-instalado-con-agente`. Pendiente `demo-lista`. Respaldos `.ova` **descartados** por decisión de Abraham (1-dic).

### Análisis de riesgos (Excel, hoja "Evaluación de Riesgos")
Metodología de la plantilla: Exposición = f(Probabilidad, Vulnerabilidad); Riesgo = matriz Exposición × Impacto (escala 1 Insignificante … 8 Catastrófico). Valoración de activos por Disponibilidad/Integridad/Confidencialidad (Bajo, Medio, Medio-Alto, Alto).

| R# | Riesgo | Prob. | Impacto | Inherente | Eficacia ctrl. | Residual actual | Residual objetivo |
|---|---|---|---|---|---|---|---|
| R1 | Ransomware en la BD de `srv-citelis` | Media | Alta | Alta | Medio | 5 | 5 |
| R2 | Filtración de datos personales | Media | Media | Media | Medio-Alto | 5 | 4 |
| R3 | Fuerza bruta a SSH | Alta | Media | Alta | Medio | 5 | 3 |
| R4 | SQLi/XSS al portal | Alta | Media | Alta | Bajo | 4 | 3 |
| R5 | DoS/bots al portal | Media | Alta | Alta | Bajo | 4 | 3 |
| R6 | Phishing a Finanzas (`pc-admin`) | Alta | Alta | **Muy Alta** | Bajo | 5 | 5 |
| R7 | Movimiento lateral desde `pc-ventas` | Media | Media | Media | Medio-Alto | 5 | 2 |
| R8 | Acceso no autorizado al panel OPNsense | Media | Alta | Alta | Bajo | 4 | 4 |
| R9 | Caída/compromiso de `srv-wazuh` | Media | Media | Media | Medio-Alto | 5 | 3 |
| R10 | Vulnerabilidades sin parchear | Media | Media | Media | Medio | 4 | 3 |
| R11 | Falla de la laptop anfitriona | Media | Alta | Alta | Bajo | 4 | 5 |
| R12 | Secretos expuestos en repo o chats con IA | Media | Media | Media | Medio-Alto | 5 | 3 |
| R13 | Secuestro de la cuenta de Cloudflare/dominio | Baja | Alta | Media | Bajo | 3 | 4 |

Hojas "Plan Seguridad Información" e "Indicadores": **plantillas vacías**.

---

## 4. Estado de cada entregable

| Entregable | Estado | Detalle |
|---|---|---|
| Diagrama de red | **Hecho** | `red/diagrama-red.png`, 2 segmentos, reglas y `ufw` anotados |
| Organigrama | **Hecho** | Propuesta base, ligada a los equipos del laboratorio |
| Activos y riesgos | **Hecho (borrador)** | Excel con 15 activos y 13 riesgos; celdas amarillas por confirmar |
| Controles | **Borrador en rama no fusionada** | `controles.md` (26 controles) + `soa.xlsx` |
| Plan de incidentes | **Borrador en rama no fusionada** | Etapas NIST; confirmar si en clase se vieron otras (p. ej. SANS, 6 etapas) |
| Red + firewall | **Hecho** | Reglas reales aplicadas y probadas parcialmente |
| Wazuh + agentes | **Casi hecho** | Manager OK; 3 agentes instalados; falta confirmar 3 Active en dashboard |
| Servidor de la empresa | **No iniciado** | Sin ERP, BD, FTP ni endurecimiento; ERP "por definir" (Odoo o Dolibarr) |
| Página con WAF | **No iniciado** | Sin dominio, sin Cloudflare; `apps/` vacía; Edgar sin entradas en la bitácora |
| `ufw` por equipo | Pendiente | Diseñado en `segmentacion.md`, no aplicado |
| Endurecimiento | Pendiente | Quitar 8443, anti-lockout, SSH con llaves, logs del firewall a Wazuh |

---

## 5. Inconsistencias que el informe debe resolver o señalar

1. **`red/segmentacion.md` en `main` describe 3 redes** (incluye `red-clientes` 192.168.30.0/24, `pc-cliente`, interfaz CLIENTES y "tres redes aisladas"). Claude lo había corregido a 2 segmentos (commit `f1918f2`), pero una subida posterior de Moy (`221dc11`) lo restauró. El proyecto pide 2 segmentos y el diagrama final tiene 2. **El informe describe 2 segmentos**; la red de clientes puede mencionarse como mejora futura.
2. **Dos versiones de las reglas:** `segmentacion.md` usa alias en minúscula (`srv_citelis`, `redes_privadas`…), 8 reglas en LAN y destino invertido de redes privadas. Lo realmente configurado es `reglas-firewall.md` (7 LAN + 3 SERVIDORES, bloqueos explícitos). **Usar `reglas-firewall.md`.**
3. **`CONTEXTO.md` §6 (propuesta) ≠ configuración real:** la real agrega DNS 53 al firewall y conserva el anti-lockout; las reglas se escribieron como bloqueos explícitos entre segmentos.
4. **Versión de Ubuntu Server:** la guía dice 24.04; se instaló **26.04.1** (Wazuh 4.14.11 la aceptó). Los clientes sí son 24.04.5.
5. **RAM de `srv-wazuh`:** la bitácora dice 8192 MB al crearla; `red/servidores.md` dice 4 GB. Confirmar con Abraham o reportar 8 GB (dato de creación) señalando la duda.
6. **Fórmulas del Excel:** el "Riesgo residual actual" usa la "Eficacia de controles" como si fuera impacto (más eficacia da un riesgo más alto, ej. R7 con eficacia Medio-Alto = 5 vs R4 con Bajo = 4). Además, algunos residuales objetivo salen mayores que los actuales (R11 4→5, R13 3→4). Vane lo detectó y quedó por confirmar con el profesor. **No "corregir" en silencio:** presentar los valores y explicar la limitación de la plantilla.
7. **FTP:** el proyecto lo pide y el diagrama lo muestra en `srv-citelis`, pero ninguna regla abre el 21 y no hay servicio. Recomendación documentada: SFTP por el 22.
8. **El trabajo del CISO no está en `main`.** El informe lo usa, pero debe avisarse al usuario que hay que fusionar la rama antes de la entrega.
9. **`README.md`:** la casilla de entregables sigue sin marcar y el cronograma pone tres metas el mismo día (1-dic).

---

## 6. Problemas encontrados y lecciones (material para el informe)

- `pc-admin`: RCU stalls y kernel panic ("IO-APIC + timer doesn't work") → estable con 1 CPU, I/O APIC off, paravirtualización Ninguno, PAE/NX. Con más de 1 CPU VirtualBox exige I/O APIC, así que no se puede usar 2 CPU.
- Lentitud extrema: VirtualBox sobre el hipervisor de Windows ("native API", VMM 74 %). No se resolvió desactivando Hyper-V/VBS.
- Pantalla gris con VMSVGA → VBoxSVGA. El escritorio tarda de 4 a 6 min en cargar.
- Contraseña de root de OPNsense perdida → restablecida en modo de un solo usuario.
- Panel de OPNsense inaccesible por la lentitud → reenvío temporal 8443 desde el anfitrión con `pfctl -d` mientras se configuraba, y `pfctl -e` al terminar.
- DNS saturado (Unbound en modo recursivo) → reenvío a 10.0.2.3.
- Arranque simultáneo de 5 VMs satura la laptop → encender escalonadas (fw → srv-wazuh → resto), con la laptop al cargador (bajó de 97 % a 37 % en ~25 min). Encender 20 a 30 min antes de la demo.
- Tráfico dentro del mismo segmento no pasa por el firewall (srv-citelis↔srv-wazuh, pc-admin↔pc-ventas) → justifica `ufw` por equipo.
- Tiempos: Ubuntu Server ~30 min, Wazuh ~55 min.

---

## 7. Reglas de redacción

- **Idioma:** español, registro académico claro; el equipo debe poder defenderlo.
- **Estado real vs. diseño:** distinguir siempre lo implementado y probado (con evidencia), lo configurado sin probar y lo pendiente. No presentar como hecho el ERP, el dominio, el WAF, `ufw` ni el endurecimiento.
- **Sin secretos:** ni contraseñas ni contenido de `wazuh-install-files.tar`. Los nombres de usuario pueden aparecer.
- **No inventar** el ERP, el dominio ni resultados de pruebas pendientes. Usar "por definir" o "pendiente".
- **Citar evidencia:** referenciar las capturas de `red/evidencias/` y el diagrama como figuras (copiarlas a `informe-citelis/figuras/` si hace falta).
- **Empresa real:** describir a Citelis Real Estate como caso de estudio asignado. No usar su logotipo ni presentar el informe como documento oficial de la empresa.

---

## 8. Estructura propuesta del informe

0. Portada (institución, materia, grupo B, proyecto, equipo y roles, fecha)
1. Resumen ejecutivo
2. Introducción, objetivo y alcance (caso de estudio, qué pidió el profesor, nota sobre la empresa real)
3. Organización: organigrama, roles del área de TI y metodología de trabajo (repo, `CONTEXTO.md`, bitácora, IA)
4. Arquitectura de la solución: diagrama, segmentos, direccionamiento, inventario de VMs y recursos, componente en la nube
5. Implementación: anfitrión y VirtualBox, `fw-citelis`, `srv-wazuh`, `srv-citelis`, clientes y agentes, nube/WAF (estado)
6. Política de filtrado: principios (denegación por defecto, mínimo privilegio, separación por función), matriz de comunicación, reglas reales, `ufw` planificado
7. Activos y análisis de riesgos: metodología de la plantilla, 15 activos, 13 riesgos, limitaciones de la fórmula
8. Selección de controles: 26 controles ISO/IEC 27001:2022, resumen de la SoA
9. Plan de respuesta a incidentes: etapas, equipo, severidades, 3 escenarios
10. Pruebas y evidencias: tabla de las 11 pruebas con resultado y captura
11. Problemas encontrados y lecciones aprendidas
12. Estado actual y pendientes antes de la evaluación (lista priorizada)
13. Conclusiones
14. Anexos: comandos clave, bitácora resumida, referencias (documentación de OPNsense, Wazuh, ISO/IEC 27001:2022, NIST SP 800-61)

---

## 9. Decisiones abiertas (preguntar al usuario)

1. **Tipo de informe:** ¿el "documento" entregable (organigrama, activos, riesgos, controles + plan de incidentes) o un informe técnico integral del proyecto (estructura de la sección 8)? Por defecto: integral, que incluye el documento entregable.
2. **Formato final:** Markdown para el borrador. Al final: ¿Word (.docx), PDF o LaTeX?
3. **Contenido de la rama no fusionada:** por defecto se incluye, avisando que hay que fusionarla.
4. **Datos por confirmar:** ERP, dominio, RAM de `srv-wazuh`, etapas de incidentes vistas en clase y resultado de las pruebas 1, 3, 7, 8 y 11.
