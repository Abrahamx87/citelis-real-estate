# Plan de respuesta a incidentes — Citelis Real Estate

**Responsable:** Vane (CISO)
**Fecha:** 2026-12-01
**Base:** `CONTEXTO.md`, `documento/analisis-riesgos-inventario.xlsx`, `documento/controles.md`, `red/reglas-firewall.md`, `red/servidores.md`

> Las etapas siguen el ciclo de NIST SP 800-61 (preparación; detección y análisis; contención, erradicación y recuperación; actividades posteriores). Si en clase se vieron otras etapas (por ejemplo las 6 de SANS: preparación, identificación, contención, erradicación, recuperación y lecciones aprendidas), se ajustan los nombres sin cambiar el contenido.

## 1. Objetivo y alcance
Responder de forma ordenada a cualquier incidente que afecte los datos de clientes e inquilinos, el ERP, el portal web o los equipos de Citelis Real Estate. Cubre los equipos del laboratorio: `fw-citelis`, `srv-wazuh`, `srv-citelis`, `pc-admin`, `pc-ventas` y `portal-citelis` (Cloudflare).

## 2. Equipo de respuesta
| Rol | Persona | Qué hace en un incidente |
|---|---|---|
| Coordinador del incidente (CISO) | Vane | Declara el incidente, asigna tareas, decide la severidad y lleva el registro |
| Contención de red y monitoreo | Abraham (Infraestructura) | Aísla equipos en `fw-citelis`, revisa alertas en Wazuh, restaura o reconstruye VMs |
| Aplicaciones y portal | Edgar (Aplicaciones) | Atiende `srv-citelis`, la base de datos, el ERP y las reglas del WAF de Cloudflare |
| Dirección y comunicación | Moy (CEO) | Aprueba decisiones mayores (apagar servicios) y comunica a clientes o autoridades |

## 3. Severidades
| Severidad | Ejemplo | Aviso | Tiempo de respuesta |
|---|---|---|---|
| Crítica | Ransomware en `srv-citelis`, robo de datos personales | Todo el equipo y CEO | Inmediato |
| Alta | Equipo de usuario comprometido, acceso indebido al panel del firewall | CISO, Infraestructura y CEO | Menos de 1 hora |
| Media | Ataque web bloqueado por el WAF de forma repetida, phishing sin clics | CISO y responsable del activo | Mismo día |
| Baja | Escaneo de puertos bloqueado por el firewall | CISO | Se registra y se revisa |

## 4. Etapas generales

### 4.1 Preparación
- Herramientas listas: Wazuh (`https://192.168.10.10`, solo desde `pc-admin`), panel de OPNsense, panel de Cloudflare.
- Agentes Wazuh en `srv-citelis`, `pc-ventas` y `pc-admin`.
- Respaldo diario del ERP en `srv-citelis` (`/var/backups/citelis`, restauración probada el 2-dic) y scripts de reconstrucción del laboratorio (servidor dedicado con KVM; ver `laboratorio/acceso-y-operacion.md`).
- Contraseñas en el gestor de cada responsable, nunca en el repo.
- Carpeta de evidencias: `red/evidencias/`.

### 4.2 Detección y análisis
- Fuentes: alertas de Wazuh, registros del firewall (reglas de bloqueo con registro), eventos del WAF en Cloudflare y reportes de usuarios.
- El CISO confirma si es un incidente real, identifica el activo afectado (ver inventario) y asigna la severidad.

### 4.3 Contención, erradicación y recuperación
- **Contener:** aislar el equipo o servicio (regla de bloqueo en `fw-citelis`, desconectar la interfaz virtual con `virsh domif-setlink <vm> <interfaz> down`, regla de bloqueo en Cloudflare).
- **Erradicar:** quitar la causa (malware, cuenta comprometida, vulnerabilidad) y cambiar contraseñas.
- **Recuperar:** restaurar desde respaldo (o reconstruir la VM con los scripts), comprobar que funcione y vigilar en Wazuh durante 24 horas.

### 4.4 Actividades posteriores
- Reunión de lecciones aprendidas en menos de 5 días.
- Actualizar el análisis de riesgos, los controles y este plan.
- Llenar el reporte de incidente (sección 6).

## 5. Escenarios

### Escenario 1: Ransomware en `pc-admin` (Severidad crítica)
| Etapa | Acciones | Responsable |
|---|---|---|
| Detección | Wazuh alerta de muchos archivos modificados o un proceso sospechoso en `pc-admin`; el usuario ve archivos cifrados o una nota de rescate | Abraham, Vane |
| Contención | Bloquear `pc-admin` (192.168.20.10) en `fw-citelis` y desconectar su interfaz virtual (`virsh domif-setlink`); revisar en Wazuh si `srv-citelis` muestra actividad anormal | Abraham |
| Erradicación | No pagar el rescate. Identificar el malware con la alerta de Wazuh y cambiar las contraseñas usadas en `pc-admin` (SSH, Wazuh, OPNsense) | Abraham, Vane |
| Recuperación | Reinstalar o restaurar `pc-admin`, reinstalar el agente Wazuh y, si `srv-citelis` fue afectado, restaurar el respaldo de la base de datos (`/var/backups/citelis`, ver `apps/erp-desplegado.md`) | Abraham, Edgar |
| Posterior | Revisar cómo entró (correo, descarga) y reforzar respaldos fuera del servidor | Vane |

### Escenario 2: Phishing a Finanzas (Severidad alta)
| Etapa | Acciones | Responsable |
|---|---|---|
| Detección | Un empleado de Finanzas reporta un correo falso de "cobranza" o "pago de renta" con un enlace; o Wazuh alerta de un inicio de sesión raro | Vane |
| Contención | Bloquear el dominio del enlace (lista de bloqueo en el DNS de `fw-citelis` o regla de firewall); si el usuario dio su contraseña, cambiarla de inmediato | Abraham |
| Erradicación | Revisar `pc-admin` con Wazuh por descargas o procesos nuevos; eliminar el correo de otros buzones | Abraham |
| Recuperación | Confirmar que no hubo pagos ni cambios de datos bancarios en el ERP | Edgar, Moy |
| Posterior | Capacitación breve al área de Finanzas con este ejemplo | Vane |

### Escenario 3: Ataque al portal web (Severidad media o alta)
| Etapa | Acciones | Responsable |
|---|---|---|
| Detección | Cloudflare muestra eventos del WAF (SQL injection, XSS) o un pico de tráfico; el portal va lento o no carga | Edgar |
| Contención | Activar una regla personalizada para bloquear las IPs o países de origen, endurecer el rate limiting y, si hace falta, activar el modo "Bajo ataque" de Cloudflare | Edgar |
| Erradicación | Corregir el formulario o la página vulnerable y validar las entradas | Edgar |
| Recuperación | Comprobar que el portal carga y que el WAF sigue bloqueando la prueba de ataque | Edgar, Vane |
| Posterior | Guardar captura de los eventos de Cloudflare en `red/evidencias/` y revisar las reglas del WAF | Vane |

## 6. Reporte de incidente (plantilla)
| Campo | Contenido |
|---|---|
| Fecha y hora de detección | |
| Quién lo detectó y cómo | |
| Activo afectado | |
| Severidad | |
| Acciones de contención, erradicación y recuperación | |
| Evidencias (capturas, logs) | |
| Causa raíz | |
| Lección aprendida y cambios | |
