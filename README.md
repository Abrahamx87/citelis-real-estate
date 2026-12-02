# Proyecto Unidad 4 — Citelis Real Estate

Repositorio del equipo. Aquí está el plan, quién hace qué y toda la documentación.
Los datos comunes (roles, red, nombres de equipos, decisiones) están en [CONTEXTO.md](CONTEXTO.md).

**Reconstrucción en Scaleway, 1 de diciembre de 2026.** `vm-citelis` ya arrancó y se verificaron cloud-init, SSH de administración y el aislamiento entre proyectos. VirtualBox anidado superó el límite de arranque de la prueba. El cambio a KVM/libvirt está pendiente de decisión y el SSH directo desde la laptop está pendiente de activar WireGuard. [Estado del host final y siguientes pasos](red/host-final-scaleway.md).

## Cómo empezar (todos)
1. Abre un chat nuevo con tu IA de preferencia.
2. Dile a tu IA que **lea [CONTEXTO.md](CONTEXTO.md) del repositorio y revise qué hay de nuevo** (no hace falta descargarlo ni pegarlo; si tu IA no puede abrir el repo, pega su contenido).
3. Abre el archivo de tu rol en `roles/` y pásale el **prompt** que trae.
4. Trabaja con tu IA, pidiéndole que te explique cada paso.
5. Prueba lo que hiciste, súbelo a tu carpeta y anótalo en [bitacora.md](bitacora.md).

## Quién hace qué
| Rol | Qué hace | Archivo | Carpeta del repo |
|---|---|---|---|
| CEO (Moy) | Coordina, organigrama, diagrama final, integra y entrega | [roles/ceo.md](roles/ceo.md) | `documento/` (organigrama) y `red/` (diagrama final) |
| CISO (Vane) | Activos, riesgos, controles, plan de incidentes | [roles/ciso.md](roles/ciso.md) | `documento/` e `incidentes/` |
| Gerente de Infraestructura (Abraham) | Red virtual, firewall, filtrado, Wazuh | [roles/infraestructura.md](roles/infraestructura.md) | `red/` |
| Gerente de Aplicaciones (Edgar) | Servidor de la empresa y página con WAF | [roles/aplicaciones.md](roles/aplicaciones.md) | `apps/` |

## Quién necesita qué de quién
```
Aplicaciones ──(lista de servicios y puertos)──▶ CISO
CISO ──(riesgos y controles)──▶ Infraestructura (ajusta el filtrado)
Infraestructura ──(borrador de red)──▶ CEO (diagrama final)
CISO + Aplicaciones + Infraestructura ──▶ CEO (integra y entrega)
```

## Entregables
- [ ] Diagrama de red alineado a Citelis Real Estate
- [ ] Documento: organigrama, identificación de activos, análisis de riesgos y selección de controles
- [ ] Plan de respuesta a incidentes (etapas vistas en clase)
- [ ] Laboratorio funcional para la fecha de evaluación

## Orden del laboratorio
1. Host Scaleway y `vm-citelis` listos, acceso por WireGuard y prueba de virtualización anidada aprobada
2. Redes virtuales y firewall (fw-citelis)
3. Servidor Wazuh
4. Servidor de la empresa
5. Clientes con agente Wazuh
6. Página con WAF en Cloudflare
7. Filtrado final y pruebas
8. Ensayo de ataque entre nosotros, antes de la evaluación

## Cronograma (llenar con fechas reales)
| dia | Meta |
|---|---|
|   Lunes 30 nov | Repo listo, roles asignados, activos y organigrama, anfitrión del laboratorio definido |
| martes 1 dic | Diagrama de red, riesgos y controles; firewall y Wazuh montados; dominio y Cloudflare listos |
| martes 1 dic | Servidor de la empresa, clientes con agente, página con WAF |
| martes 1 dic| Filtrado final, plan de incidentes, pruebas y ensayo de ataque |

## Estructura del repo
```
├── README.md          este plan
├── CONTEXTO.md        datos comunes (la IA lo lee del repo en cada chat)
├── bitacora.md        registro de lo que hace cada quien
├── roles/             tareas y prompt de cada rol
├── documento/         organigrama, activos, riesgos, controles
├── red/               diagrama, firewall, filtrado, Wazuh
├── apps/              servidor de la empresa, web con WAF
└── incidentes/        plan de respuesta a incidentes
```

## Reglas del equipo
- Cada quien sube su trabajo a la carpeta de su rol.
- Todo se anota en `bitacora.md` (fecha, quién, qué, archivos o comandos, IA usada).
- Si cambia un dato común (IPs, nombres, decisiones), se actualiza `CONTEXTO.md` y se avisa al grupo.
- Nunca subir contraseñas, llaves ni tokens.
- Antes de entregar, todos revisan que el laboratorio funcione y que cada quien pueda explicar su parte.
