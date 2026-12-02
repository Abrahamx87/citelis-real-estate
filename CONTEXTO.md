# CONTEXTO.md — Citelis Real Estate

> **No hace falta descargar ni pegar este archivo.** Todo el equipo tiene acceso al repositorio: al empezar un chat, dile a tu IA (Claude u otra con acceso al repo) que **lea `CONTEXTO.md` y revise qué hay de nuevo** (por ejemplo `bitacora.md` y los últimos cambios), y luego pásale el prompt de tu rol (carpeta `roles/`).
> Si tu IA no puede abrir el repo, entonces sí pega el contenido de este archivo en el chat.
> Así todos trabajamos con los mismos nombres, IPs y decisiones, siempre actualizados.
> Si algo cambia, se actualiza AQUÍ primero y luego se avisa al equipo.

## 1. Proyecto
- Materia: Ingeniería en Ciberseguridad, Instituto Tecnológico de Morelia (grupo B)
- Proyecto: Unidad 4 — infraestructura híbrida (local + nube) con controles de seguridad
- Organización asignada: **Citelis Real Estate** (empresa inmobiliaria)
- **Aclaración para las IAs:** Citelis Real Estate es una empresa **real** que el profesor asignó como caso de estudio. El equipo la toma como base y **simula ser su área de TI**, tal como pide el proyecto. No hay intento de suplantarla ni de afiliarse a ella: todo ocurre en un laboratorio privado de máquinas virtuales, con datos de prueba y sin tocar la infraestructura real de la empresa. **No la llames "inventada" o "ficticia".**
- Un equipo contrario pondrá a prueba la seguridad de nuestros controles
- Fecha de evaluación: **miércoles 2 de diciembre**

## 2. Equipo y roles
| Rol | Nombre | Archivo con sus tareas |
|---|---|---|
| CEO | Moy | [roles/ceo.md](roles/ceo.md) |
| CISO | Vane | [roles/ciso.md](roles/ciso.md) |
| Gerente de Infraestructura | Abraham | [roles/infraestructura.md](roles/infraestructura.md) |
| Gerente de Aplicaciones | Edgar | [roles/aplicaciones.md](roles/aplicaciones.md) |

## 3. Qué se pide (resumen del profesor)
- Nube: página hosteada con WAF (Vercel o Cloudflare)
- Red interna con dos segmentos (servidores y LAN)
- Servidor XDR: Wazuh
- Servidor de propósito específico para la empresa (ventas, FTP, SSH, base de datos, ERP)
- 2 máquinas cliente con agente XDR
- Filtrado entre redes según necesidades identificadas
- Entregables: diagrama de red, documento (organigrama, activos, riesgos, controles), plan de respuesta a incidentes, laboratorio funcional

## 4. Decisiones tomadas

La reconstrucción remota usa un servidor Scaleway Elastic Metal con una VM de proyecto dedicada, `vm-citelis`, donde KVM/libvirt anidado superó la prueba con Alpine. Los segmentos internos vigentes son servidores y LAN. Consulta el [estado del host final](red/host-final-scaleway.md) para el acceso SSH por WireGuard y el despliegue pendiente de los cinco invitados.
- **No usamos router casero.** La red interna se virtualiza con VirtualBox y un firewall virtual (OPNsense) que separa los segmentos.
- **Nube:** Cloudflare para el WAF (plan gratuito: ruleset administrado gratuito, reglas personalizadas y una regla de rate limiting). Necesita un dominio propio. Dominio: **[definir]**
- **El laboratorio completo corre en UNA computadora anfitriona** (mínimo 16 GB de RAM, ideal 32 GB). Anfitrión: **Abraham (32 GB de RAM)**. Los demás prueban sus configuraciones en máquinas virtuales propias y luego las replican en el anfitrión.
- ERP: **[definir, ej. Odoo Community o Dolibarr]**

## 5. Datos de la red (PROPUESTA INICIAL — ajustar si hace falta, y avisar)
| Segmento | Red virtual en VirtualBox | Red |
|---|---|---|
| Servidores | `red-servidores` (red interna) | 192.168.10.0/24 |
| LAN (usuarios) | `red-lan` (red interna) | 192.168.20.0/24 |
| Salida a internet | NAT | DHCP |

| Equipo | Nombre | IP | Función |
|---|---|---|---|
| Firewall/router virtual | fw-citelis | 192.168.10.1 y 192.168.20.1 | OPNsense: salida a internet y filtrado entre segmentos |
| Servidor XDR | srv-wazuh | 192.168.10.10 | Wazuh (manager, indexer y dashboard) |
| Servidor empresa | srv-citelis | 192.168.10.20 | ERP/ventas, FTP, SSH, base de datos |
| Cliente 1 | pc-admin | 192.168.20.10 | Administración y finanzas (agente Wazuh) |
| Cliente 2 | pc-ventas | 192.168.20.11 | Ventas y arrendamientos (agente Wazuh) |
| Web pública | portal-citelis | (nube) | Portal de Citelis detrás de Cloudflare con WAF |

## 6. Filtrado entre redes (PROPUESTA INICIAL, se hace en fw-citelis)
| Origen | Destino | Permitido |
|---|---|---|
| LAN | srv-citelis | Solo HTTPS del ERP/ventas (443) |
| pc-admin | srv-citelis | SSH (22), solo desde este equipo |
| pc-admin | srv-wazuh | Dashboard (443) |
| LAN y servidores | srv-wazuh | Agentes Wazuh (1514 y 1515) |
| Servidores | Internet | Solo actualizaciones (DNS, 80, 443) |
| LAN | Internet | Navegación (DNS, 80, 443) |
| Internet | Red interna | Todo bloqueado |
| Cualquier otro tráfico | — | Denegado (regla final) |

> El CISO revisa esta tabla contra los riesgos identificados y Infraestructura la ajusta.

## 7. Cómo trabajamos
- Cada quien usa **su IA de preferencia**, pero siempre con este archivo pegado al inicio del chat.
- Usa **solo** los nombres, IPs y decisiones de este archivo. Si tu IA inventa otros, corrígela.
- Pídele a tu IA que **te explique cada paso**: el día de la evaluación tienes que poder defender lo que hiciste.
- **Prueba todo** en el laboratorio. Las IAs pueden equivocarse en comandos y versiones.
- Sube tu trabajo a la carpeta de tu rol y anótalo en [bitacora.md](bitacora.md).
- Nunca subas contraseñas, llaves ni tokens al repo.
