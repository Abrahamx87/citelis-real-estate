# Organigrama — Citelis Real Estate

**Responsable:** Moy (CEO)
**Fecha:** 2026-11-30
**Imagen:** [organigrama.png](organigrama.png)

## Nota sobre la estructura
Citelis Real Estate es la empresa que el profesor asignó como caso de estudio. No se proporcionó información sobre su plantilla de personal, por lo que esta estructura es una **propuesta** de una inmobiliaria mediana. Las áreas se eligieron para que coincidan con los equipos y servicios del laboratorio descritos en `CONTEXTO.md`. El equipo simula ser el **área de TI** de la empresa.

## Estructura jerárquica

```
Dirección General (CEO: Moy)
├── Dirección de Ventas y Arrendamientos
│   ├── Asesores de ventas
│   └── Gestión de arrendamientos
├── Dirección de Administración y Finanzas
│   ├── Contabilidad y facturación
│   └── Cobranza y pagos
├── Administración de Propiedades
│   └── Mantenimiento y atención a inquilinos
├── Marketing y Atención al Cliente
│   └── Portal web y redes sociales
└── Área de TI
    ├── CISO (Vane)
    ├── Gerencia de Infraestructura (Abraham)
    └── Gerencia de Aplicaciones (Edgar)
```

## Áreas y relación con el laboratorio

| Área | Función principal | Recurso en el laboratorio |
|---|---|---|
| Dirección General (CEO) | Dirige la empresa, aprueba decisiones y coordina las áreas | n/a |
| Ventas y Arrendamientos | Promueve propiedades, atiende clientes y cierra contratos de venta y renta | `pc-ventas` (192.168.20.11) |
| Administración y Finanzas | Pagos, facturación, contabilidad y cobranza | `pc-admin` (192.168.20.10) |
| Administración de Propiedades | Mantenimiento de inmuebles y relación con inquilinos | n/a |
| Marketing y Atención al Cliente | Portal web, publicidad y contacto con clientes | `portal-citelis` (nube, Cloudflare con WAF) |
| TI | Seguridad, red y aplicaciones de la empresa | `fw-citelis`, `srv-wazuh`, `srv-citelis` |

## Roles del área de TI

| Puesto | Responsable | Responsabilidad |
|---|---|---|
| CISO | Vane | Activos, riesgos, controles y plan de respuesta a incidentes |
| Gerente de Infraestructura | Abraham | Red virtual, firewall, filtrado y Wazuh |
| Gerente de Aplicaciones | Edgar | Servidor de la empresa y portal web con WAF |

## Áreas con mayor exposición de datos
- **Administración y Finanzas:** manejo de pagos, facturación y datos fiscales.
- **Ventas y Arrendamientos:** datos personales de clientes y contratos.
- **Marketing y Atención al Cliente:** portal público expuesto a internet.

Estas áreas son la base para que el CISO identifique activos y riesgos.
