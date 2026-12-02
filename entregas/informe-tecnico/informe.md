# Proyecto Unidad 4 — Infraestructura híbrida con controles de seguridad

## Caso de estudio: Citelis Real Estate

| | |
|---|---|
| **Institución** | Instituto Tecnológico de Morelia |
| **Programa / grupo** | Ingeniería en Ciberseguridad, grupo B |
| **Materia y docente** | [PENDIENTE: nombre exacto de la materia y del profesor] |
| **Proyecto** | Unidad 4: infraestructura híbrida (local + nube) con controles de seguridad |
| **Organización asignada** | Citelis Real Estate (empresa inmobiliaria real, asignada como caso de estudio) |
| **Fecha de evaluación** | Miércoles 2 de diciembre de 2026 |
| **Versión** | Versión 3, 2 de diciembre de 2026 (laboratorio final en servidor dedicado, ERP desplegado) |

**Equipo (área de TI simulada)**

| Rol | Integrante | Responsabilidad principal |
|---|---|---|
| Director General (CEO) | Moy [PENDIENTE: nombre completo y número de control] | Coordinación, organigrama, diagrama final, integración y entrega |
| Director de Seguridad de la Información (CISO) | Vane [PENDIENTE: nombre completo y número de control] | Activos, riesgos, controles y plan de respuesta a incidentes |
| Gerente de Infraestructura | Abraham [PENDIENTE: nombre completo y número de control] | Red virtual, firewall, filtrado, Wazuh; anfitrión del laboratorio |
| Gerente de Aplicaciones | Edgar [PENDIENTE: nombre completo y número de control] | Servidor de la empresa y portal web con WAF |

> **Nota sobre esta versión.** Se redactó a partir del repositorio del equipo (`github.com/Abrahamx87/citelis-real-estate`, rama `main` al 2 de diciembre de 2026), que ya incluye los entregables del CISO (selección de controles, plan de respuesta a incidentes, Declaración de Aplicabilidad y Excel de riesgos actualizado). Los datos que faltan se marcan con [PENDIENTE: …]. Este informe distingue lo **implementado y probado**, lo **configurado sin probar** y lo **pendiente**.
>
> **Dos etapas del laboratorio.** La **etapa 1** (30-nov y 1-dic) se construyó en VirtualBox sobre una laptop; se probó parcialmente y se eliminó la tarde del 1-dic. La **etapa 2** (noche del 1-dic y madrugada del 2-dic) es el **laboratorio final**: las mismas 5 máquinas, redes y reglas, reconstruidas con scripts sobre un **servidor físico dedicado rentado por horas, con KVM/libvirt**, donde se aprobaron todas las pruebas (sección 5.10 y 10). Las secciones 4 a 9 conservan el diseño y la historia de la etapa 1 cuando ayudan a explicar decisiones.

---

## Índice

1. Resumen ejecutivo
2. Introducción, objetivo y alcance
3. Organización
4. Arquitectura de la solución
5. Implementación
6. Política de filtrado
7. Activos y análisis de riesgos
8. Selección de controles
9. Plan de respuesta a incidentes
10. Pruebas y evidencias
11. Problemas encontrados y lecciones aprendidas
12. Estado actual y pendientes antes de la evaluación
13. Conclusiones
14. Anexos

---

## 1. Resumen ejecutivo

El equipo asumió el papel del área de TI de Citelis Real Estate, una inmobiliaria real asignada por el profesor como caso de estudio. Diseñó y construyó una infraestructura híbrida con controles de seguridad. El trabajo se hizo en un **laboratorio privado de máquinas virtuales con datos de prueba**, sin tocar la infraestructura real de la empresa.

El laboratorio final corre en un **servidor físico dedicado** (Intel Xeon E5-2620 v2, discos en RAID-1, una IPv4 pública) con **KVM/libvirt anidado**: una VM dedicada (`vm-citelis`) y, dentro de ella, las cinco máquinas de Citelis. El acceso es solo por **VPN WireGuard** y SSH con llave; nada del laboratorio se publica en Internet. La red interna se divide en dos segmentos: **SERVIDORES** (192.168.10.0/24) y **LAN de usuarios** (192.168.20.0/24). Los une el firewall **OPNsense 26.7** (`fw-citelis`), con denegación por defecto y 10 reglas: 7 en la LAN y 3 en SERVIDORES. **Wazuh 4.14.11** (`srv-wazuh`) es la plataforma XDR/SIEM, con los **3 agentes *Active*** (`srv-citelis`, `pc-ventas` y `pc-admin`).

En `srv-citelis` está desplegado el **ERP Dolibarr 24.0.2** por HTTPS, con MariaDB solo en local, SFTP enjaulado con llave, Fail2ban y respaldo diario con restauración probada. Cada equipo tiene además **`ufw`** con entrada denegada por defecto. La batería automática de pruebas (`60-pruebas-citelis.sh`) **pasó completa** el 2-dic, después de todos los cambios: precondiciones sin accesos residuales, topología, las **11 pruebas de filtrado** y las verificaciones de independencia del SIEM.

La etapa 1 en VirtualBox sobre una laptop se eliminó el 1-dic sin copia, y eso materializó el riesgo R11. La reconstrucción con scripts en el servidor dedicado tomó una noche y quedó documentada para repetirse.

**Queda pendiente** el portal web detrás del WAF de Cloudflare, que necesita un dominio propio.

En gestión de la seguridad, el CISO identificó **15 activos** y **13 riesgos** con la plantilla del profesor. Seleccionó **26 controles** del Anexo A de ISO/IEC 27001:2022; con la evidencia del laboratorio final, al 2-dic hay 13 implementados, 6 parciales y 7 pendientes y llenó una Declaración de Aplicabilidad de **93 controles**. También redactó un plan de respuesta a incidentes con tres escenarios. El riesgo más alto es el **phishing al área de Finanzas**: su riesgo inherente es *Muy Alta* y sigue siendo *Significativo* después de los controles propuestos.

**Estado por entregable**

| Entregable | Estado | Sección |
|---|---|---|
| Diagrama de red | **Implementado** (2 segmentos, reglas y firewall por equipo) | 4 |
| Organigrama | **Implementado** (propuesta base) | 3 |
| Activos y análisis de riesgos | **Implementado** (borrador con datos por confirmar) | 7 |
| Selección de controles y SoA | **Implementado** (en `main`; estados revisados el 2-dic con la evidencia) | 8 |
| Plan de respuesta a incidentes | **Implementado** (en `main`; 3 escenarios) | 9 |
| Red, firewall y filtrado | **Implementado y probado** (11/11 pruebas) | 5, 6, 10 |
| Wazuh y agentes | **Implementado y probado** (3 agentes *Active*) | 5 |
| Servidor de la empresa (ERP, BD, SFTP) | **Implementado y probado** (Dolibarr 24.0.2) | 5.4, 5.10 |
| Filtrado local (`ufw`) en los 4 equipos | **Implementado y probado** | 6.5 |
| Portal web con WAF en Cloudflare | **Pendiente** (falta dominio) | 5.7 |
| Laboratorio funcional para la evaluación | **Operativo** en el servidor dedicado | 5.10, 12 |

---

## 2. Introducción, objetivo y alcance

### 2.1 Contexto

Citelis Real Estate es una empresa inmobiliaria **real**. El profesor la asignó como caso de estudio del Proyecto de la Unidad 4. El equipo la toma como base y **simula ser su área de TI**, como pide el proyecto. No hay ningún intento de suplantar a la empresa ni de afiliarse a ella. Todo ocurre en un laboratorio privado de máquinas virtuales, con datos de prueba y sin acceso a la infraestructura real de Citelis. El profesor no entregó datos internos de la empresa (plantilla, oficinas, sistemas), así que el organigrama y el inventario de activos son **propuestas** coherentes con una inmobiliaria mediana.

El día de la evaluación, un **equipo contrario** pondrá a prueba los controles implementados.

### 2.2 Requisitos del proyecto y cómo se atendieron

| Requisito del profesor | Solución del equipo | Estado |
|---|---|---|
| Página hospedada en la nube con WAF (Vercel o Cloudflare) | `portal-citelis` detrás de Cloudflare (plan gratuito: ruleset administrado, reglas personalizadas y una regla de rate limiting) | **Pendiente** [PENDIENTE: dominio y hosting] |
| Red interna con dos segmentos (servidores y LAN) | `red-servidores` 192.168.10.0/24 y `red-lan` 192.168.20.0/24 (redes libvirt aisladas), unidas por OPNsense | **Implementado** |
| Servidor XDR | Wazuh 4.14.11 todo-en-uno en `srv-wazuh` | **Implementado** |
| Servidor de propósito específico (ventas, FTP, SSH, base de datos, ERP) | `srv-citelis` con Ubuntu Server 26.04.1: ERP Dolibarr 24.0.2 (HTTPS), MariaDB, SFTP y SSH con llave | **Implementado y probado** |
| 2 máquinas cliente con agente XDR | `pc-admin` y `pc-ventas` con agente Wazuh 4.14.11 | **Implementado** (ambos *Active*) |
| Filtrado entre redes según necesidades | 10 reglas en `fw-citelis` con denegación por defecto y `ufw` en cada equipo | **Implementado y probado** |
| Diagrama de red | `red/diagrama-red.png` (actualizado el 2-dic) | **Implementado** |
| Documento: organigrama, activos, riesgos y controles | Este informe, secciones 3, 7 y 8 | **Implementado** |
| Plan de respuesta a incidentes | Sección 9 | **Implementado** |
| Laboratorio funcional | 5 VMs en KVM sobre servidor dedicado; todas las pruebas aprobadas el 2-dic | **Operativo** |

### 2.3 Objetivos

**Objetivo general.** Diseñar, implementar y documentar una infraestructura híbrida para Citelis Real Estate que proteja la información de clientes, contratos y cobranza con segmentación de red, filtrado, monitoreo XDR y un WAF en la nube, respaldada por un análisis de riesgos y un plan de respuesta a incidentes.

**Objetivos específicos**
1. Separar los servidores de los equipos de usuario y permitir solo las comunicaciones necesarias (mínimo privilegio).
2. Monitorear servidores y equipos de usuario con Wazuh.
3. Identificar los activos de información de la empresa y valorar sus riesgos con la metodología del curso.
4. Seleccionar controles de ISO/IEC 27001:2022 para cada riesgo y documentar su aplicabilidad.
5. Definir un plan de respuesta a incidentes para los escenarios más probables.
6. Comprobar los controles con pruebas reproducibles y conservar la evidencia.

### 2.4 Alcance y limitaciones

- **Dentro del alcance:** red interna virtualizada, firewall, XDR, servidor de la empresa, dos equipos de usuario, portal en la nube con WAF, documentación de seguridad.
- **Fuera del alcance:** la infraestructura real de Citelis, controles físicos de sus oficinas (en la SoA quedan como *Desconocido*), correo corporativo y datos reales de clientes.
- **Limitaciones:**
  - La etapa 1 corría en **una sola laptop**, un punto único de falla (riesgo R11). Al cerrarla el 1-dic se borró sin copia y el riesgo se materializó. El laboratorio final vive en un servidor con RAID-1, pero **los discos de las VMs todavía no tienen copia fuera de él**.
  - El servidor dedicado es un **Xeon de 2013 (Ivy Bridge) sin VMCS shadowing**: la virtualización anidada funciona, pero es lenta (sección 5.10).
  - El servidor se **cobra por hora** hasta que se elimina en el portal del proveedor; apagarlo no detiene el cobro.
  - El organigrama y el inventario son propuestas, porque no se tuvo información interna de la empresa.

---

## 3. Organización

### 3.1 Organigrama

![Figura 1. Organigrama propuesto de Citelis Real Estate](figuras/organigrama.png)

*Figura 1. Organigrama propuesto de Citelis Real Estate. Los recursos entre corchetes son los equipos del laboratorio. Fuente: `documento/organigrama.png`.*

El profesor asignó la empresa sin datos de su plantilla. Por eso la estructura es una **propuesta base** de una inmobiliaria mediana, con áreas alineadas a los equipos del laboratorio:

```
Dirección General (CEO)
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
    ├── CISO
    ├── Gerencia de Infraestructura
    └── Gerencia de Aplicaciones
```

| Área | Función principal | Recurso en el laboratorio |
|---|---|---|
| Dirección General | Dirige la empresa, aprueba decisiones y coordina las áreas | n/a |
| Ventas y Arrendamientos | Promueve propiedades, atiende clientes y cierra contratos de venta y renta | `pc-ventas` (192.168.20.11) |
| Administración y Finanzas | Pagos, facturación, contabilidad y cobranza | `pc-admin` (192.168.20.10) |
| Administración de Propiedades | Mantenimiento de inmuebles y relación con inquilinos | n/a |
| Marketing y Atención al Cliente | Portal web, publicidad y contacto con clientes | `portal-citelis` (nube, Cloudflare con WAF) |
| TI | Seguridad, red y aplicaciones | `fw-citelis`, `srv-wazuh`, `srv-citelis` |

**Áreas con mayor exposición de datos.** Administración y Finanzas maneja pagos, facturación y datos fiscales. Ventas y Arrendamientos maneja datos personales de clientes y contratos. Marketing administra el único servicio expuesto a internet. Estas tres áreas son la base del inventario de activos y del análisis de riesgos (sección 7).

### 3.2 Roles del área de TI

| Puesto | Responsable | Responsabilidades | Entregables |
|---|---|---|---|
| CEO | Moy | Coordina, define el anfitrión del laboratorio, integra el documento y organiza el ensayo de ataque | Organigrama, diagrama final, documento integrado |
| CISO | Vane | Activos, riesgos, controles, revisión del filtrado, plan de incidentes | Excel de riesgos, controles, SoA, plan de respuesta |
| Gerente de Infraestructura | Abraham | Red virtual, firewall, filtrado, Wazuh y agentes; anfitrión del laboratorio | `red/` (guía, reglas, servidores, evidencias) |
| Gerente de Aplicaciones | Edgar | ERP, base de datos, SFTP y SSH en `srv-citelis`; portal con WAF | `apps/` [PENDIENTE: sin entregables todavía] |

**Dependencias entre roles**

```
Aplicaciones ──(lista de servicios y puertos)──▶ CISO
CISO ──(riesgos y controles)──▶ Infraestructura (ajusta el filtrado)
Infraestructura ──(borrador de red)──▶ CEO (diagrama final)
CISO + Aplicaciones + Infraestructura ──▶ CEO (integra y entrega)
```

### 3.3 Metodología de trabajo

- **Repositorio único** en GitHub con una carpeta por rol: `documento/`, `red/`, `apps/`, `incidentes/`.
- **`CONTEXTO.md` como fuente única de datos comunes**: nombres de equipos, IPs, decisiones y filtrado. Si un dato cambia, se actualiza primero ahí.
- **Bitácora** (`bitacora.md`): una fila por avance con fecha, responsable, IA usada, acción, archivos o comandos y pendientes. Es parte de la documentación y sirvió de fuente principal para las secciones 5, 10 y 11.
- **Uso de inteligencia artificial:** cada integrante trabajó con una IA (en la bitácora consta Claude). La IA leía `CONTEXTO.md` del repositorio y recibía un *prompt* por rol (carpeta `roles/`). Las reglas fueron:
  - usar solo los nombres e IPs de `CONTEXTO.md`;
  - no inventar versiones ni comandos;
  - explicar cada paso, para que cada integrante pueda defender su parte;
  - probar todo en el laboratorio.
- **Gestión de secretos:** nunca se suben contraseñas, llaves ni tokens. El repositorio solo contiene nombres de usuario y las contraseñas se guardan en gestores personales.

**Cronología resumida** (detalle en el Anexo B)

| Fecha | Hitos |
|---|---|
| 30-nov-2026 | Repositorio y roles; preparación del anfitrión; `fw-citelis` instalado y configurado (alias y 10 reglas); `pc-admin` estabilizada; organigrama; `srv-wazuh` con Wazuh 4.14.11; `srv-citelis` con agente; `pc-ventas` instalada; pruebas 2, 4, 5, 6, 9 y 10 |
| 1-dic-2026 | Ajuste a 2 segmentos; apagado ordenado y snapshots; análisis de riesgos (15 activos, 13 riesgos); corrección del DNS del firewall; agentes en `pc-ventas` y `pc-admin`; diagrama final; controles, SoA y plan de incidentes (rama del CISO) |
| 2-dic-2026 | Evaluación con el equipo contrario |

---

## 4. Arquitectura de la solución

### 4.1 Diagrama de red

![Figura 2. Diagrama de red final de Citelis Real Estate](figuras/diagrama-red.png)

*Figura 2. Diagrama de red final: dos segmentos unidos por `fw-citelis`, firewall `ufw` por equipo (cajas rojas con guiones) y portal en la nube detrás de Cloudflare. Fuente: `red/diagrama-red.png`.*

> El diagrama se actualizó el 2-dic con el laboratorio final: interfaces `vtnet0/1/2` de OPNsense en KVM, servicios reales de `srv-citelis` (ERP Dolibarr, SFTP, SSH y MariaDB solo local) y salida NAT del servidor del laboratorio. El `ufw` por equipo está **aplicado** (sección 6.5). Solo el **portal con WAF** sigue sin implementarse.

### 4.2 Segmentos y direccionamiento

| Segmento | Red interna en VirtualBox | Red | Puerta de enlace y DNS | Equipos |
|---|---|---|---|---|
| SERVIDORES | `red-servidores` | 192.168.10.0/24 | 192.168.10.1 (`fw-citelis`, em1) | `srv-wazuh`, `srv-citelis` |
| LAN (usuarios) | `red-lan` | 192.168.20.0/24 | 192.168.20.1 (`fw-citelis`, em2) | `pc-admin`, `pc-ventas` |
| WAN (salida a internet) | NAT de VirtualBox | 10.0.2.0/24 (DHCP) | 10.0.2.15 en `fw-citelis` (em0) | — |
| Nube | Externa | — | — | `portal-citelis` (Cloudflare) [PENDIENTE] |

La tabla describe la etapa 1. En el laboratorio final (sección 5.10) las direcciones de SERVIDORES y LAN son **las mismas**, las redes son redes aisladas de libvirt con los mismos nombres, las interfaces de OPNsense son `vtnet1` (SERVIDORES) y `vtnet2` (LAN), y la WAN es `vtnet0` con NAT de libvirt (192.168.122.0/24). En la etapa 1, las redes internas de VirtualBox se formaban cuando varias VMs usaban el mismo nombre de red interna. Por eso los nombres se respetaron exactamente (minúsculas y con guion). No hay DHCP en las redes internas: todas las IPs son estáticas.

**Sobre el número de segmentos.** Durante el proyecto se propuso una tercera red para clientes e invitados (`red-clientes`, 192.168.30.0/24). Se descartó porque el profesor pide **dos segmentos** (servidores y LAN). El diagrama final tiene dos segmentos y este informe describe solo dos. La red de invitados queda como mejora futura (sección 13). Ver la inconsistencia I-1 en el Anexo C.

### 4.3 Inventario de máquinas virtuales

| VM | Función | Sistema y software | IP | vCPU / RAM / disco |
|---|---|---|---|---|
| `fw-citelis` | Firewall y router entre segmentos; DNS (Unbound); NAT de salida | OPNsense 26.7 (UFS) | WAN `vtnet0` (etapa 1: `em0` 10.0.2.15) · `vtnet1` 192.168.10.1 · `vtnet2` 192.168.20.1 | 1 / 2 GB / 16 GB |
| `srv-wazuh` | XDR/SIEM: manager, indexer, filebeat y dashboard | Ubuntu Server 26.04.1 + Wazuh 4.14.11 | 192.168.10.10/24 | 4 / 8 GB / 60 GB |
| `srv-citelis` | Servidor de la empresa (ERP/ventas, BD, SFTP, SSH) | Ubuntu Server 26.04.1 + Dolibarr 24.0.2 (Apache, PHP 8.5, MariaDB 11.8) + OpenSSH + agente Wazuh 4.14.11 | 192.168.10.20/24 | 2 / 4 GB / 40 GB |
| `pc-admin` | Administración y Finanzas; único equipo con SSH y dashboard de Wazuh | Ubuntu Desktop 24.04.5 + agente Wazuh 4.14.11 | 192.168.20.10/24 | 1 / 3 GB / 25 GB |
| `pc-ventas` | Ventas y Arrendamientos | Ubuntu Desktop 24.04.5.1 + agente Wazuh 4.14.11 | 192.168.20.11/24 | 2 / 3 GB / 25 GB |
| `portal-citelis` | Portal público (espacios disponibles y contacto) | [PENDIENTE: hosting] detrás de Cloudflare | Nube | — |

Usuarios administrativos documentados: `admincitelis` en ambos servidores, `vboxuser` en `pc-admin`, `pc-ventas` en `pc-ventas` y `admin` en el dashboard de Wazuh. **Las contraseñas no se documentan**: se guardan en el gestor de contraseñas del responsable.

### 4.4 Componente en la nube (diseño)

El portal de Citelis es el **único servicio expuesto a internet** y **no tiene conexión con la red interna**. El diseño es el siguiente:

- dominio propio [PENDIENTE: dominio];
- DNS administrado en Cloudflare con el proxy activado (nube naranja);
- ruleset administrado gratuito del WAF;
- reglas personalizadas;
- una regla de rate limiting.

Así, un ataque al portal no da acceso a los datos de `srv-citelis`.

### 4.5 Decisiones de diseño

| Decisión | Motivo |
|---|---|
| No usar router casero; virtualizar la red con VirtualBox y OPNsense | Permite segmentar y filtrar con reglas por equipo y puerto, y presentar todo en una sola máquina |
| OPNsense como único firewall | Una sola herramienta con interfaz web, alias, registros y DNS (Unbound) |
| Todo el laboratorio en una computadora anfitriona (32 GB de RAM) | El laboratorio completo pide unos 20 GB de RAM; solo la laptop de Abraham los tenía |
| La LAN de OPNsense es la red de usuarios | OPNsense permite administrar el panel desde la interfaz LAN, así se administra desde `pc-admin` |
| Wazuh todo-en-uno | Para 1 a 25 agentes, la documentación oficial recomienda 4 vCPU, 8 GiB de RAM y 50 GB de disco en un solo nodo |
| Cloudflare (plan gratuito) para el WAF | Ofrece ruleset administrado, reglas personalizadas y rate limiting sin costo |

### 4.6 Recursos planeados y reales

| VM | Planeado (guía) | Real | Diferencia |
|---|---|---|---|
| `fw-citelis` | 1 vCPU, 2 GB, 16 GB, OPNsense | Igual | — |
| `srv-wazuh` | 4 vCPU, 8 GB, 60 GB, Ubuntu Server 24.04 | 4 vCPU, 8 GB (8192 MB, confirmado), 60 GB, **Ubuntu Server 26.04.1** | Versión del SO |
| `srv-citelis` | 2 vCPU, 4 GB, 40 GB, Ubuntu Server 24.04 | 2 vCPU, 4 GB, 40 GB, **Ubuntu Server 26.04.1** | Versión del SO |
| `pc-admin` | 2 vCPU, 3 GB, 25 GB | **1 vCPU**, 3 GB, I/O APIC desactivado | Estabilidad (sección 11) |
| `pc-ventas` | 2 vCPU, 3 GB, 25 GB | Igual | — |
| **Total** | 11 vCPU, 20 GB RAM, ~166 GB | 10 vCPU, 20 GB RAM | Quedan ~12 GB para Windows |

---

## 5. Implementación

Las secciones 5.1 a 5.9 describen la **etapa 1** (laptop con VirtualBox), salvo donde se indica el estado final. La sección 5.10 describe el **laboratorio final** en el servidor dedicado.

### 5.1 Preparación del anfitrión (etapa 1)

| Paso | Detalle |
|---|---|
| Espacio en disco | Se liberó el disco C: de 68 GB a 132 GB libres |
| Carpeta del laboratorio | `C:\Lab-Citelis\` con `ISOs\`, `Instaladores\`, `VMs\`, `Documentacion\` y `Evidencias\` |
| Hipervisor | VirtualBox 7.2.22 (sin Extension Pack, que no hace falta). Carpeta de VMs: `C:\Lab-Citelis\VMs` |
| Imágenes | OPNsense 26.7 (descomprimida de `.bz2` a `.iso`); Ubuntu Server 26.04.1; Ubuntu Desktop 24.04.5 / 24.04.5.1 |
| Cierre (1-dic, tarde) | Se borraron las 5 VMs, sus snapshots, las ISOs y los instaladores de VirtualBox; el espacio libre en C: pasó de 24 GB a 131 GB. Se conservan `Documentacion`, `Evidencias` y los `LEEME.txt` |

### 5.2 Firewall `fw-citelis` (OPNsense 26.7)

**Instalación.** Se creó la VM con tipo FreeBSD de 64 bits y tres adaptadores Intel PRO/1000:

| Adaptador VirtualBox | Conectado a | Interfaz OPNsense | IP |
|---|---|---|---|
| 1 | NAT | WAN (`em0`) | 10.0.2.15 (DHCP) |
| 2 | Red interna `red-servidores` | SERVIDORES (OPT1, `em1`) | 192.168.10.1/24 |
| 3 | Red interna `red-lan` | LAN (`em2`) | 192.168.20.1/24 |

OPNsense se instaló en disco con UFS y se asignaron las interfaces desde la consola, sin DHCP en las redes internas.

**Configuración en el panel** (pasos 2.5 a 2.7 de la guía):
- nombre del equipo `fw-citelis`;
- OPT1 activada con la descripción `SERVIDORES`;
- Unbound DNS escuchando en LAN y SERVIDORES;
- NAT saliente automático;
- 5 alias y 10 reglas (sección 6.3);
- se **eliminaron** las reglas de fábrica *Default allow LAN to any* (IPv4 e IPv6), que habrían dejado pasar todo el tráfico de la LAN.

**Corrección del DNS (1-dic-2026).** Unbound resolvía de forma recursiva desde los servidores raíz y se saturaba: tardaba unos 4 s por consulta y los clientes recibían *Temporary failure in name resolution*. Se configuró el reenvío a la DNS de VirtualBox en `/usr/local/etc/unbound.opnsense.d/fwd.conf` y se aplicó con `configctl unbound restart`. Después del cambio, cada consulta tarda unos 150 ms.

```
forward-zone:
 name: "."
 forward-addr: 10.0.2.3
```

**Acceso temporal al panel.** `pc-admin` era demasiado lenta para usar el navegador. Para configurar el firewall se creó un reenvío de puerto en el adaptador NAT de VirtualBox: `panel-opnsense`, TCP 127.0.0.1:8443 → 10.0.2.15:443. Solo escucha en la interfaz local del anfitrión. Mientras se configuraba, el filtro se desactivó con `pfctl -d` y al terminar se reactivó con `pfctl -e`; `pfctl -si` confirmó que estaba activo. El reenvío se quitó al cerrar la etapa 1 y **no existe en el laboratorio final**, donde el panel no se publica en ningún puerto.

**Contraseña de root.** Se perdió durante la configuración y se restableció arrancando en modo de un solo usuario. La contraseña nueva no se documenta.

### 5.3 Servidor XDR `srv-wazuh`

- **Sistema:** Ubuntu Server 26.04.1, instalado con IP fija 192.168.10.10/24 (puerta de enlace y DNS 192.168.10.1), OpenSSH, sin snaps ni Ubuntu Pro, LVM con `/` ampliado a 57.9 GB. La instalación tardó unos 30 minutos por la lentitud de las VMs.
- **Prueba de red durante la instalación:** el instalador alcanzó `archive.ubuntu.com` desde SERVIDORES. Esto confirma que las reglas SRV-2 (DNS) y SRV-3 (web) funcionan.
- **Wazuh 4.14.11 todo-en-uno** (indexer, manager, filebeat y dashboard), instalado con el asistente oficial:
  ```bash
  curl -sO https://packages.wazuh.com/4.14/wazuh-install.sh
  sudo bash ./wazuh-install.sh -a
  ```
  La instalación tardó unos 55 minutos. Según la bitácora, la documentación oficial de Wazuh 4.x lista Ubuntu hasta 24.04, pero el asistente aceptó Ubuntu 26.04.1 y no hizo falta el plan B (reinstalar con 24.04).
- **Dashboard:** `https://192.168.10.10`, usuario `admin`. Solo es accesible desde `pc-admin` (regla LAN-2). La contraseña generada no se documenta: queda en el gestor del responsable y en el archivo `wazuh-install-files.tar` dentro de la VM.
- **Puertos de Wazuh**

| Función | Puerto | Quién puede llegar |
|---|---|---|
| Conexión de agentes | 1514/TCP | LAN (regla LAN-4) y `srv-citelis` (mismo segmento) |
| Registro de agentes | 1515/TCP | Igual que 1514 |
| Dashboard | 443/TCP | Solo `pc-admin` (LAN-2) |
| API | 55000/TCP | Nadie desde la LAN (bloqueado por LAN-5; prueba 6) |

### 5.4 Servidor de la empresa `srv-citelis`

**Implementado:**
- Ubuntu Server 26.04.1, IP 192.168.10.20/24, OpenSSH y `/` de 37.9 GB.
- Agente Wazuh 4.14.11, de la misma versión que el manager:
  ```bash
  wget -O w.deb https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.14.11-1_amd64.deb
  sudo WAZUH_MANAGER=192.168.10.10 dpkg -i ./w.deb
  sudo systemctl enable --now wazuh-agent
  ```
  El registro del agente mostró `Connected to the server ([192.168.10.10]:1514/tcp)` y el manager lo lista como **Active** (ID 001).
- `apt update` contacta los repositorios de Ubuntu sin error (prueba 9).

**Aplicaciones (desplegadas el 2-dic en el laboratorio final, siguiendo la preparación del Gerente de Aplicaciones en `apps/servidor.md`; detalle en `apps/erp-desplegado.md`):**

| Componente | Configuración | Prueba |
|---|---|---|
| ERP | **Dolibarr 24.0.2** (tarball oficial; mismo tamaño que el registrado por Aplicaciones, SHA-256 registrado). Código en `/var/www/dolibarr` propiedad de root; documentos fuera de la raíz web; `conf.php` de solo lectura | Formulario de login por HTTPS desde `pc-ventas`; login correcto aceptado y contraseña incorrecta rechazada |
| Web | Apache + PHP 8.5 en 443 con certificado de laboratorio, TLS 1.2/1.3, HSTS, `nosniff` y `SAMEORIGIN`; 80 redirige a 443 | 200 en 443 |
| Instalador | `/install` denegado en Apache y `install.lock` | 403 desde la LAN |
| Base de datos | MariaDB 11.8 solo en `127.0.0.1`; usuario `dolibarr_user` con permisos solo sobre la BD `dolibarr`; sin usuarios anónimos ni BD `test` | 3306 no responde desde `pc-ventas` |
| SFTP | Grupo `sftp-citelis`, `internal-sftp` enjaulado en `/srv/sftp/<usuario>`, solo con llave, sin shell ni reenvío | Desde `pc-admin`: entra a `/docs`, sube un archivo y no ve `/etc`; un intento de shell se rechaza |
| SSH | `PasswordAuthentication no`, `PermitRootLogin no`, `MaxAuthTries 3` | `sshd -t` correcto |
| Fail2ban | Jaula `sshd` (3 intentos en 10 min, bloqueo 30 min) | Servicio activo |
| Respaldo | `citelis-respaldo.timer` diario: `mariadb-dump`, documentos y `conf.php`, con SHA-256 y 7 copias | Restaurado en una BD temporal con conteos iguales (2 terceros, 1 usuario, 275 tablas) |
| Monitoreo | El agente Wazuh lee los logs del ERP y vigila con FIM en tiempo real `htdocs/conf` y `/etc/ssh/sshd_config.d` | Agente *Active* |
| Datos | 2 terceros ficticios con correos `@ejemplo.invalid` | — |

Las contraseñas del ERP y de la BD se generaron al azar y están solo en el servidor, en un archivo de root con permisos 600. FTP (21) no se usa: ninguna regla lo permite y se sustituyó por SFTP (ver I-7).

### 5.5 Equipos de usuario

| | `pc-admin` | `pc-ventas` |
|---|---|---|
| Sistema | Ubuntu Desktop 24.04.5 (instalación desatendida de VirtualBox) | Ubuntu Desktop 24.04.5.1 (instalación interactiva, zona horaria America/Mexico_City) |
| IP | 192.168.20.10/24, puerta de enlace y DNS 192.168.20.1 (configuración manual) | 192.168.20.11/24, puerta de enlace y DNS 192.168.20.1 (`nmcli con mod … ipv4.method manual`) |
| Configuración especial de VirtualBox | 1 vCPU, PAE/NX, paravirtualización *Ninguno*, I/O APIC desactivado, VBoxSVGA con 128 MB | 2 vCPU, paravirtualización *Ninguno* |
| Agente Wazuh | Instalado con `WAZUH_AGENT_NAME=pc-admin`; servicio `active` | Instalado con `WAZUH_AGENT_NAME=pc-ventas`; servicio `active` (ID 002) |

### 5.6 Estado de los agentes Wazuh

| Equipo | ID | Estado en el manager (`agent_control -l`) | Evidencia |
|---|---|---|---|
| `srv-wazuh` (el propio manager) | 000 | *Active/Local* | Prueba P11/V1, 2-dic 02:08 CST |
| `srv-citelis` | 001 | **Active** | Ídem |
| `pc-ventas` | 002 | **Active** | Ídem |
| `pc-admin` | 003 | **Active** | Ídem |

Estado del laboratorio final. La prueba exige exactamente 4 entradas (000 más los 3 agentes). En la etapa 1, `pc-admin` se había quedado en *Pending*.

### 5.7 Portal web y WAF en Cloudflare

**Estado: pendiente.** El repositorio no tiene configuración, capturas ni entradas de bitácora del portal. El diseño acordado se describe abajo.

| Elemento | Diseño | Estado |
|---|---|---|
| Portal `portal-citelis` | Página pública con espacios disponibles y formulario de contacto | [PENDIENTE: hosting y contenido] |
| Dominio | Dominio propio administrado en Cloudflare | [PENDIENTE: dominio] |
| Proxy | Registros DNS con proxy activado (oculta el origen) | [PENDIENTE] |
| WAF | Ruleset administrado gratuito de Cloudflare | [PENDIENTE] |
| Reglas personalizadas | P. ej. bloquear rutas sensibles y patrones de inyección | [PENDIENTE: reglas definidas] |
| Rate limiting | Una regla de límite de solicitudes por IP | [PENDIENTE: umbral] |
| Cuenta | MFA en Cloudflare y en el registrador del dominio (riesgo R13) | [PENDIENTE] |
| Prueba | Intento simple de SQL injection contra la página propia y captura del evento en Cloudflare | [PENDIENTE] |

### 5.8 Versiones de software

| Componente | Versión |
|---|---|
| Hipervisor | Etapa 1: VirtualBox 7.2.22. Final: KVM/libvirt (QEMU 8.2.2, libvirt 10.0.0) en Ubuntu 24.04 |
| OPNsense | 26.7 (imagen *nano* en el laboratorio final) |
| Ubuntu Server (servidores) | 26.04.1 |
| Ubuntu Desktop (clientes) | Etapa 1: 24.04.5 / 24.04.5.1. Final: Ubuntu 24.04 con `ubuntu-desktop-minimal` |
| Wazuh (manager, indexer, dashboard y agentes) | 4.14.11 |
| ERP | Dolibarr 24.0.2 con MariaDB 11.8 y PHP 8.5 |
| VPN de acceso | WireGuard |

### 5.9 Puntos de restauración

| VM | Snapshot | Contenido |
|---|---|---|
| `fw-citelis` | `reglas-base` | Reglas LAN-1 a LAN-7 y SRV-1 a SRV-3 aplicadas, filtro activo |
| `srv-wazuh` | `wazuh-instalado-con-agente` | Wazuh 4.14.11 instalado y funcionando |
| `srv-citelis` | `citelis-instalado-con-agente` | Ubuntu y agente conectado |
| Las 5 VMs | `demo-lista` | No se llegó a tomar |

Los respaldos `.ova` se **descartaron** (decisión del 1-dic-2026) porque no son obligatorios. Los snapshots estaban en la misma laptop y **se borraron junto con las VMs** al cerrar la etapa 1 (1-dic, tarde): el riesgo R11 se materializó.

En el laboratorio final, la recuperación se apoya en tres cosas: los **scripts de despliegue**, que reconstruyen todo en unas horas; el **RAID-1** del servidor; y el **respaldo diario del ERP**, con restauración probada. Falta una copia de los discos de las VMs fuera del servidor (sección 12).

### 5.10 Laboratorio final en servidor dedicado (KVM)

**Por qué se cambió.** Después de perder la etapa 1, el equipo rentó por horas un servidor físico dedicado para alojar el laboratorio de Citelis. Se eligió **KVM/libvirt** porque VirtualBox anidado no pasó la compuerta de rendimiento: una VM Alpine de prueba tardó **88.96 s** en llegar al login con VirtualBox, frente a **16.5 s** con KVM (mediana de 3; el límite era 45 s).

**Capas**

| Capa | Qué es | Detalle |
|---|---|---|
| L0 | Servidor físico | Intel Xeon E5-2620 v2 (Ivy Bridge, 2 nodos NUMA), discos en RAID-1, Ubuntu 24.04, una IPv4 pública. Solo expone SSH (llave) y WireGuard; `nftables` filtra todo lo demás |
| L1 | `vm-citelis` | VM KVM con virtualización anidada; aloja las 5 VMs de Citelis y sus redes libvirt |
| L2 | `fw-citelis`, `srv-wazuh`, `srv-citelis`, `pc-admin`, `pc-ventas` | Mismas funciones, IPs y reglas que en el diseño (secciones 4 y 6) |

**Acceso.** Cada integrante tiene un perfil de WireGuard que solo llega a `vm-citelis`. Desde ahí, la operación entra por una red de gestión conectada únicamente a `pc-admin` y salta a las demás máquinas **atravesando las reglas de `fw-citelis`**. Así, la administración usa los mismos caminos que se están evaluando. Ningún puerto del laboratorio se publica en Internet.

**Despliegue con scripts.** El firewall se configuró por consola serie, con las 10 reglas en el **formato MVC de OPNsense 26.7**. Este hallazgo fue importante: en 26.7 las reglas viven en `OPNsense/Firewall/Filter/rules` y no en la sección clásica `<filter>`; si se hubieran escrito en la sección clásica, la LAN habría quedado abierta con las reglas de fábrica. Los servidores y los equipos se crearon con cloud-init y Wazuh se instaló con el asistente oficial (22 min). Al final se **retiró todo acceso de aprovisionamiento** (interfaces, redes y llaves temporales) y se comprobó que no quedara ninguno.

**Identidad propia del SIEM.** El Wazuh de Citelis tiene su propio clúster de indexer (`wazuh-citelis-idx`), su propia CA y sus propias contraseñas. Se verificó que solo registra los agentes de Citelis y que rechaza contraseñas de registro inválidas (pruebas V1, V4, V5, V6 y V8).

**Cambios del 2-dic.** Se desplegaron las aplicaciones de `srv-citelis` (sección 5.4) y `ufw` en los 4 equipos (sección 6.5). Cada cambio de `ufw` se aplicó con una **reversión automática a 5 minutos**, que se canceló después de comprobar el acceso. Después se repitió completa la batería de pruebas (sección 10).

**Desviaciones declaradas**
- Los escritorios parten de la imagen *cloud* de Ubuntu 24.04 con `ubuntu-desktop-minimal`, no del ISO de escritorio.
- La CA de Wazuh conserva el nombre que pone el instalador; la independencia se demuestra con huellas distintas.
- Las VMs no arrancan solas al reiniciar el servidor: se encienden en orden con un script.

---

## 6. Política de filtrado

### 6.1 Principios

- **Denegación por defecto:** se bloquea todo lo que no se permite explícitamente.
- **Mínimo privilegio:** cada equipo solo llega a los servicios que necesita, por IP y por puerto.
- **Separación por función:** los usuarios no administran servidores. Solo `pc-admin` tiene SSH y acceso al dashboard.
- **Los servidores no inician conexiones hacia los usuarios.**
- **Nada entra desde internet:** la WAN no tiene reglas de entrada ni reenvíos de puerto en OPNsense.
- **Dos niveles de control:** entre segmentos con `fw-citelis`; dentro de cada segmento con `ufw` en cada equipo. Se necesitan los dos porque el tráfico entre equipos del mismo segmento no pasa por el firewall (sección 6.5).

### 6.2 Matriz de comunicación permitida

| Origen | Destino | Puerto | Para qué | Dónde se aplica |
|---|---|---|---|---|
| `pc-admin` | `srv-citelis` | TCP 22 | Administración remota (SSH) | `fw-citelis` (LAN-1) |
| `pc-admin` | `srv-wazuh` | TCP 443 | Dashboard de Wazuh | `fw-citelis` (LAN-2) |
| LAN | `srv-citelis` | TCP 443 | ERP/ventas por HTTPS | `fw-citelis` (LAN-3) |
| LAN | `srv-wazuh` | TCP 1514, 1515 | Agentes de Wazuh | `fw-citelis` (LAN-4) |
| `srv-citelis` | `srv-wazuh` | TCP 1514, 1515 | Agente de Wazuh (mismo segmento) | `ufw` en `srv-wazuh` (planeado) |
| LAN y SERVIDORES | `fw-citelis` | TCP/UDP 53 | DNS (Unbound) | `fw-citelis` (LAN-6, SRV-2) |
| LAN | Internet | TCP 80, 443 | Navegación | `fw-citelis` (LAN-7) |
| SERVIDORES | Internet | TCP 80, 443 | Solo actualizaciones | `fw-citelis` (SRV-3) |
| `pc-admin` | `fw-citelis` | TCP 443 | Panel de OPNsense | Hoy: regla anti-lockout (toda la LAN). Objetivo: solo `pc-admin` |
| LAN | SERVIDORES | Cualquier otro | **Bloqueado** | `fw-citelis` (LAN-5) |
| SERVIDORES | LAN | Todos | **Bloqueado** | `fw-citelis` (SRV-1) |
| Internet | Red interna | Todos | **Bloqueado** | WAN sin reglas de entrada |
| Equipos de la LAN entre sí | — | Todos | **Bloqueado** | `ufw` (planeado) |
| Cualquier otro tráfico | — | — | **Denegado** | Política por defecto de OPNsense |

**Servicios que no se exponen:**
- La **base de datos** (3306 o 5432) solo debe escuchar en `127.0.0.1` dentro de `srv-citelis`.
- **FTP (21)** no tiene regla para ningún origen. Si se necesita transferir archivos, se usa SFTP por el puerto 22, solo desde `pc-admin`.

### 6.3 Configuración real de `fw-citelis`

Esta sección toma como fuente `red/reglas-firewall.md`, que documenta el estado configurado el 30-nov-2026.

**Alias**

| Alias | Tipo | Valor |
|---|---|---|
| `SRV_CITELIS` | Host | 192.168.10.20 |
| `SRV_WAZUH` | Host | 192.168.10.10 |
| `PC_ADMIN` | Host | 192.168.20.10 |
| `WAZUH_AGENTES` | Puerto | 1514, 1515 |
| `WEB` | Puerto | 80, 443 |

**Reglas de la interfaz LAN.** Se evalúan de arriba hacia abajo y gana la primera que coincide.

| ID | Acción | Protocolo | Origen | Destino | Puerto | Propósito |
|---|---|---|---|---|---|---|
| LAN-1 | Permitir | TCP | `PC_ADMIN` | `SRV_CITELIS` | 22 | SSH solo desde admin |
| LAN-2 | Permitir | TCP | `PC_ADMIN` | `SRV_WAZUH` | 443 | Dashboard de Wazuh |
| LAN-3 | Permitir | TCP | LAN net | `SRV_CITELIS` | 443 | ERP/ventas |
| LAN-4 | Permitir | TCP | LAN net | `SRV_WAZUH` | `WAZUH_AGENTES` | Agentes de Wazuh |
| LAN-5 | **Bloquear** | Cualquiera | LAN net | SERVIDORES net | Todos | Resto del tráfico hacia servidores |
| LAN-6 | Permitir | TCP/UDP | LAN net | Este firewall | 53 | DNS |
| LAN-7 | Permitir | TCP | LAN net | Cualquiera | `WEB` | Navegación |

**Reglas de la interfaz SERVIDORES**

| ID | Acción | Protocolo | Origen | Destino | Puerto | Propósito |
|---|---|---|---|---|---|---|
| SRV-1 | **Bloquear** | Cualquiera | SERVIDORES net | LAN net | Todos | Los servidores no inician conexiones a usuarios |
| SRV-2 | Permitir | TCP/UDP | SERVIDORES net | Este firewall | 53 | DNS |
| SRV-3 | Permitir | TCP | SERVIDORES net | Cualquiera | `WEB` | Actualizaciones |

**Interfaz WAN:** sin reglas de entrada. NAT saliente en modo automático.

**Reglas automáticas que siguen activas:** la regla *anti-lockout* de OPNsense permite que **cualquier equipo de la LAN** llegue al panel de administración.

### 6.4 Diferencias entre la propuesta y la configuración real

| Aspecto | Propuesta (`CONTEXTO.md` §6 y `red/segmentacion.md`) | Configuración real (`red/reglas-firewall.md`) | Criterio de este informe |
|---|---|---|---|
| Nombres de alias | Minúsculas: `srv_citelis`, `puertos_agentes_wazuh`, `puertos_web`, `redes_privadas` | Mayúsculas: `SRV_CITELIS`, `WAZUH_AGENTES`, `WEB`; no existe `redes_privadas` | Se usa la configuración real |
| Reglas de la LAN | 8 reglas; la navegación usa destino invertido *!redes_privadas* y hay un bloqueo final con registro | 7 reglas; bloqueo explícito LAN→SERVIDORES (LAN-5) y navegación hacia *cualquiera* | Se usa la real; ver la observación 6.6 |
| Reglas de SERVIDORES | 3 reglas con destino invertido y bloqueo final con registro | Bloqueo explícito SERVIDORES→LAN (SRV-1) y web hacia *cualquiera* | Se usa la real |
| DNS hacia el firewall | No figura en `CONTEXTO.md` | Permitido (LAN-6, SRV-2) | Necesario; se documenta |
| Panel del firewall | Solo `pc-admin` (regla 5 propuesta) | Anti-lockout activo (toda la LAN) | Pendiente de endurecer |
| Número de segmentos | `segmentacion.md` describe 3 (incluye CLIENTES) | 2 interfaces internas | 2 segmentos (I-1) |

### 6.5 Filtrado dentro de cada segmento (`ufw`)

El tráfico entre `pc-admin` y `pc-ventas`, o entre `srv-citelis` y `srv-wazuh`, **no pasa por `fw-citelis`** porque está en la misma red. Para evitar el movimiento lateral se aplicó un firewall local en cada equipo el 2-dic. Cada cambio llevó una **reversión automática a 5 minutos** (`systemd-run … ufw disable`), que se canceló después de comprobar el acceso.

| Equipo | Reglas de entrada (con `default deny incoming` y `default allow outgoing`) |
|---|---|
| `srv-wazuh` | 1514 y 1515/TCP desde 192.168.10.20 y desde 192.168.20.0/24; 443/TCP solo desde 192.168.20.10; 22/TCP desde 192.168.10.20 y 192.168.20.10 (ruta de operación) |
| `srv-citelis` | 443 y 80/TCP desde 192.168.20.0/24 (80 solo redirige a 443); 22/TCP solo desde 192.168.20.10 |
| `pc-ventas` | 22/TCP solo desde `pc-admin` (ruta de operación) |
| `pc-admin` | 22/TCP solo por la interfaz de gestión; ninguna entrada desde la LAN |

Respecto al diseño, las únicas diferencias son las entradas de SSH para la ruta de operación del laboratorio (sección 5.10).

**Estado: implementado y probado.** Desde `pc-ventas`, el puerto 22 de `pc-admin` y el de `srv-wazuh` no responden. Después de activar `ufw` se repitieron las 11 pruebas de filtrado y todas pasaron (sección 10).

### 6.6 Observaciones técnicas para endurecer el filtrado

Estas observaciones salen del análisis de las reglas documentadas. La primera se **comprobó** el 2-dic: desde `pc-ventas`, `192.168.20.1:443` responde.

1. **Panel del firewall accesible desde toda la LAN (confirmado).** OPNsense publica su panel en el puerto 443 de sus propias direcciones. LAN-7 permite el tráfico de la LAN hacia *cualquier* destino en 80/443, y ese destino incluye la propia dirección del firewall (192.168.20.1). Por lo tanto, aunque se desactive la regla anti-lockout, `pc-ventas` podría seguir llegando al panel. Para restringirlo a `pc-admin` hay que hacer dos cosas antes de LAN-7: permitir `PC_ADMIN` → Este firewall:443 y bloquear LAN net → Este firewall:443. Otra opción es usar el destino invertido *!redes_privadas* de la propuesta original. Lo mismo aplica a SRV-3 con 192.168.10.1. [PENDIENTE: comprobar con `nc -zv -w 5 192.168.20.1 443` desde `pc-ventas` antes y después del ajuste]
2. **Registro de los bloqueos.** Para obtener la evidencia de *Firewall → Log Files → Live View* hay que activar el registro en LAN-5, SRV-1 y la política por defecto. [PENDIENTE: confirmar que el registro está activado y tomar la captura]
3. **Envío de los registros del firewall a Wazuh** (syslog remoto hacia `srv-wazuh`): pendiente (control del riesgo R9).
4. **Reenvío temporal 8443:** quitado al cerrar la etapa 1; el laboratorio final no publica el panel. La regla anti-lockout se debe desactivar solo **después** de tener la regla para `PC_ADMIN`, para no quedarse fuera.

---

## 7. Activos y análisis de riesgos

Fuente: `documento/analisis-riesgos-inventario.xlsx`, plantilla del profesor llenada por el CISO. Se usó la versión de la rama `claude/project-thread-q76m97`, que actualiza el estado del agente de `pc-ventas`. Las celdas amarillas del Excel marcan datos por confirmar.

### 7.1 Metodología

**Valoración de activos.** Cada activo se califica en **Disponibilidad, Integridad y Confidencialidad (D/I/C)** con cuatro niveles. *Bajo* es información pública o de impacto mínimo. *Medio* es de uso interno; si no está disponible, debe recuperarse en un día. *Medio-Alto* es de acceso restringido; si no está disponible, debe recuperarse en horas. *Alto* es confidencial, de integridad crítica o debe estar disponible siempre.

**Grado de exposición** (probabilidad de la amenaza × nivel de vulnerabilidad)

| Vulnerabilidad \ Probabilidad | Baja | Media | Alta |
|---|---|---|---|
| **Baja** | Muy baja | Baja | Media |
| **Media** | Baja | Media | Alta |
| **Alta** | Media | Alta | Muy alta |

**Matriz de riesgo** (impacto × exposición)

| Impacto \ Exposición | Muy baja | Baja | Media | Alta | Muy alta |
|---|---|---|---|---|---|
| **Bajo** | 1 | 2 | 3 | 4 | 5 |
| **Medio** | 2 | 3 | 4 | 5 | 6 |
| **Medio-Alto** | 3 | 4 | 5 | 6 | 7 |
| **Alto** | 4 | 5 | 6 | 7 | 8 |

**Niveles de riesgo**

| Nivel | Nombre | Interpretación |
|---|---|---|
| 1 a 3 | Insignificante, Trivial, Menor | No requiere acción |
| 4 | Poco significativo | Aceptable; se pueden tomar acciones |
| 5 | Significativo | Decidir caso por caso si se reduce |
| 6 | Importante | Debe reducirse o tratarse |
| 7 | Mayor | Debe reducirse en todas las circunstancias |
| 8 | Catastrófico | Reducción inmediata e indispensable |

### 7.2 Inventario de activos

Proceso: venta, arrendamiento y administración de inmuebles.

| # | Activo | Tipo | Ubicación | Responsable | Clasif. | D | I | C |
|---|---|---|---|---|---|---|---|---|
| 1 | Datos personales de clientes e inquilinos | Información | Base de datos en `srv-citelis` (solo 127.0.0.1) [PENDIENTE: la BD aún no existe] | Dir. Ventas y Arrendamientos | Alta | Medio-Alto | Alto | Alto |
| 2 | Contratos de arrendamiento y venta | Información | `srv-citelis` (ERP) y archivo físico | Dir. Ventas y Arrendamientos | Alta | Medio | Alto | Alto |
| 3 | Cobranza, pagos y facturación | Información | `srv-citelis` (ERP) | Dir. Administración y Finanzas | Alta | Medio-Alto | Alto | Alto |
| 4 | ERP / sistema de ventas | Software | `srv-citelis` 192.168.10.20, HTTPS 443 | Gerente de Aplicaciones | Alta | Alto | Alto | Medio-Alto |
| 5 | `srv-citelis` | Hardware (VM) | `red-servidores` 192.168.10.20 | Aplicaciones / Infraestructura | Alta | Alto | Alto | Alto |
| 6 | `srv-wazuh` | Hardware (VM) | `red-servidores` 192.168.10.10 | Gerente de Infraestructura | Alta | Medio-Alto | Alto | Medio-Alto |
| 7 | `fw-citelis` | Comunicaciones (VM) | WAN, SERVIDORES y LAN | Gerente de Infraestructura | Alta | Alto | Alto | Medio-Alto |
| 8 | `pc-admin` | Computadora (VM) | `red-lan` 192.168.20.10 | Dir. Administración y Finanzas | Alta | Medio-Alto | Medio-Alto | Alto |
| 9 | `pc-ventas` | Computadora (VM) | `red-lan` 192.168.20.11 | Dir. Ventas y Arrendamientos | Media | Medio | Medio | Medio-Alto |
| 10 | Portal web (`portal-citelis`) | Servicio | Nube (Cloudflare), sin conexión a la red interna | Marketing / Aplicaciones | Media | Alto | Alto | Bajo |
| 11 | Cuenta de Cloudflare y dominio | Servicio | Nube | Gerente de Aplicaciones | Alta | Medio-Alto | Alto | Alto |
| 12 | Credenciales administrativas | Información | Gestor de contraseñas (fuera del repositorio) | Gerente de Infraestructura | Alta | Medio-Alto | Alto | Alto |
| 13 | Snapshots y respaldos | Información | `C:\Lab-Citelis\VMs` en la laptop anfitriona | Gerente de Infraestructura | Alta | Medio-Alto | Alto | Medio-Alto |
| 14 | Computadora anfitriona del laboratorio | Hardware | Laptop de 32 GB con VirtualBox 7.2.22 | Gerente de Infraestructura | Alta | Alto | Medio-Alto | Medio-Alto |
| 15 | Personal de Finanzas y Ventas | Persona | Oficinas de Citelis | Dirección General | Media | Medio | Medio | Medio |

### 7.3 Evaluación de riesgos

| R# | Grupo | Amenaza | Prob. | Impacto | Riesgo inherente | Controles actuales | Tratamiento |
|---|---|---|---|---|---|---|---|
| R1 | Base de datos | Ransomware cifra la BD de clientes, contratos y cobranza en `srv-citelis` | Media | Alta | Alta | BD no expuesta a la LAN (LAN-5); agente Wazuh; snapshot | Reducir |
| R2 | Base de datos | Filtración o robo de datos personales | Media | Media | Media | BD solo en 127.0.0.1; LAN solo llega por 443 (LAN-3); SSH solo desde `pc-admin` (LAN-1) | Reducir |
| R3 | Servidores | Fuerza bruta a SSH de `srv-citelis` | Alta | Media | Alta | SSH solo desde `pc-admin`; prueba 2 aprobada | Reducir |
| R4 | Sitio web | SQL injection o XSS contra el portal | Alta | Media | Alta | Portal en la nube sin conexión a la red interna | Reducir |
| R5 | Sitio web | Denegación de servicio o bots contra el portal | Media | Alta | Alta | Ninguno configurado todavía | Reducir |
| R6 | Computadoras | Phishing a Finanzas: robo de credenciales o malware en `pc-admin` | Alta | Alta | **Muy Alta** | La LAN solo navega por 80/443 (LAN-7); agente Wazuh | Reducir |
| R7 | Computadoras | Movimiento lateral desde `pc-ventas` comprometida hacia los servidores | Media | Media | Media | LAN bloqueada hacia SERVIDORES salvo 443 y agentes (LAN-5); pruebas 2, 4 y 6 aprobadas | Reducir |
| R8 | Comunicaciones | Acceso no autorizado al panel de OPNsense | Media | Alta | Alta | Contraseña de root fuera del repositorio; reglas de fábrica eliminadas | Reducir |
| R9 | Servidores | Caída o compromiso de `srv-wazuh`: ataques sin detectar | Media | Media | Media | Dashboard solo desde `pc-admin`; API 55000 bloqueada (pruebas 4 y 6); snapshot | Reducir |
| R10 | Software | Vulnerabilidades sin parchear (Ubuntu 26.04 recién publicado, ERP, Wazuh) | Media | Media | Media | Los servidores pueden actualizar por 80/443 (SRV-3, prueba 9) | Reducir |
| R11 | Otros equipos | Falla o pérdida de la laptop anfitriona: se cae todo el laboratorio | Media | Alta | Alta | Snapshots en la misma laptop; `.ova` descartados | Reducir |
| R12 | Personas | Contraseñas o tokens expuestos en el repositorio o en chats con IA | Media | Media | Media | Regla del equipo de no subir secretos; el repositorio no tiene contraseñas | Reducir |
| R13 | Servicios | Secuestro de la cuenta de Cloudflare o del dominio | Baja | Alta | Media | Por definir (la cuenta aún no está documentada) | Reducir |

### 7.4 Riesgo residual

| R# | Eficacia de los controles actuales | Residual actual | Controles nuevos (resumen) | Exposición nueva | Impacto nuevo | Residual objetivo |
|---|---|---|---|---|---|---|
| R1 | Medio | 5 | Respaldo diario fuera del servidor y prueba de restauración; monitoreo de integridad (FIM) | Baja | Alto | **5** |
| R2 | Medio-Alto | 5 | Usuario de BD con mínimos privilegios, respaldos cifrados, aviso de privacidad (LFPDPPP) | Muy baja | Alto | 4 |
| R3 | Medio | 5 | SSH solo con llaves y sin root; alertas de Wazuh por intentos fallidos; bloqueo automático | Muy baja | Medio-Alto | 3 |
| R4 | Bajo | 4 | WAF de Cloudflare (ruleset administrado y reglas propias); validación de formularios | Baja | Medio | 3 |
| R5 | Bajo | 4 | Proxy de Cloudflare y rate limiting | Baja | Medio | 3 |
| R6 | Bajo | 5 | Capacitación contra phishing, filtrado de DNS, MFA, agente Wazuh activo | Media | Medio-Alto | **5** |
| R7 | Medio-Alto | 5 | `ufw` en cada equipo | Muy baja | Medio | 2 |
| R8 | Bajo | 4 | Panel solo desde `pc-admin`, quitar el reenvío 8443, registrar los accesos | Muy baja | Alto | 4 |
| R9 | Medio-Alto | 5 | Registros del firewall a Wazuh, revisión diaria de alertas, agentes en los 3 equipos | Muy baja | Medio-Alto | 3 |
| R10 | Medio | 4 | Actualizaciones semanales y detección de vulnerabilidades de Wazuh | Baja | Medio | 3 |
| R11 | Bajo | 4 | Copia de los snapshots a un disco externo; laptop conectada al cargador | Baja | Alto | **5** |
| R12 | Medio-Alto | 5 | Gestor de contraseñas para todo el equipo y revisión antes de cada subida | Muy baja | Medio-Alto | 3 |
| R13 | Bajo | 3 | MFA en Cloudflare y en el registrador del dominio | Muy baja | Alto | 4 |

**Interpretación**
- **Riesgo prioritario:** R6, phishing a Finanzas. Es el único con riesgo inherente *Muy Alta* y conserva un residual objetivo de 5 (*Significativo*), porque depende del factor humano. Por eso es el primer escenario de respuesta que se trabajó (sección 9).
- **R1 (ransomware) y R11 (falla de la laptop)** también quedan en 5 después de los controles nuevos. En ambos el impacto sigue siendo *Alto*: la mitigación depende de tener respaldos **fuera** del equipo afectado, y eso todavía no existe.
- **R7 (movimiento lateral)** es el que más baja, de 5 a 2, porque combina la segmentación del firewall, ya probada, con `ufw`, que falta aplicar.

### 7.5 Limitaciones de la plantilla

1. La columna *Riesgo residual actual* busca en la matriz de riesgo usando la **eficacia de los controles en el lugar del impacto**. Por eso, a mayor eficacia sale un riesgo **mayor**. Por ejemplo, R7, con eficacia *Medio-Alto*, da 5, y R4, con eficacia *Bajo*, da 4. El CISO lo detectó y quedó por confirmar con el profesor. [PENDIENTE: confirmar con el profesor la interpretación de la fórmula]
2. En R11 y R13, el residual objetivo (5 y 4) es **mayor** que el residual actual (4 y 3). Esto confirma que las dos columnas no se calculan sobre la misma base y no deben compararse directamente.
3. Este informe presenta los valores tal como los calcula la plantilla y **no los corrige**. Para defender la priorización se recomienda usar el *riesgo inherente* y el *residual objetivo*, que sí son coherentes con la matriz.
4. Las hojas *Plan de Seguridad de la Información* e *Indicadores* de la plantilla están **vacías**. [PENDIENTE: llenar el programa de trabajo y los indicadores, si el profesor los pide]

---

## 8. Selección de controles

Fuentes: `documento/controles.md` y `documento/soa.xlsx`, en la rama no fusionada `claude/project-thread-q76m97`. Marco: **ISO/IEC 27001:2022, Anexo A**.

### 8.1 Criterios

- **Tipo:** *preventivo* (evita que el incidente ocurra), *detectivo* (avisa cuando ocurre) o *correctivo* (ayuda a recuperarse).
- **Estado:** *Implementado* (con evidencia en el repositorio), *Parcial* o *Pendiente*.
- La columna **R#** remite al riesgo de la sección 7.3.

### 8.2 Controles por riesgo

| R# | Control | Tipo | Anexo A | Dónde se aplica | Estado |
|---|---|---|---|---|---|
| R1 | Segmentación: la LAN solo llega a `srv-citelis` por 443 (LAN-3) y se bloquea lo demás (LAN-5) | Preventivo | 8.22 | `fw-citelis` | **Implementado** |
| R1 | Respaldo diario de la BD y prueba de restauración (fuera del servidor: pendiente) | Correctivo | 8.13 | `srv-citelis` | Parcial: respaldo diario y restauración probada el 2-dic; falta la copia externa |
| R1 | Monitoreo de integridad de archivos (FIM) con el agente Wazuh | Detectivo | 8.16 | Wazuh, agente en `srv-citelis` | **Implementado**: FIM en tiempo real de `htdocs/conf` y `sshd_config.d` |
| R2 | BD escuchando solo en 127.0.0.1 | Preventivo | 8.3 | `srv-citelis` | **Implementado**: 3306 no responde desde la LAN |
| R2 | Usuario de BD con mínimos privilegios y respaldos cifrados | Preventivo | 8.2, 8.24 | `srv-citelis` | Parcial: usuario limitado a la BD `dolibarr`; respaldos sin cifrar (permisos 600) |
| R2 | Aviso de privacidad y tratamiento conforme a la LFPDPPP | Preventivo | 5.34 | Portal y ERP | Pendiente |
| R3 | SSH permitido solo desde `pc-admin` (LAN-1); pruebas P01 y P02 aprobadas | Preventivo | 8.20 | `fw-citelis` | **Implementado** |
| R3 | SSH solo con llaves, sin acceso de root, `MaxAuthTries 3` y Fail2ban | Preventivo | 8.5 | `srv-citelis` | **Implementado** |
| R3 | Alerta de Wazuh por intentos fallidos de SSH | Detectivo | 8.16 | Wazuh | Parcial (reglas por defecto activas; sin prueba dedicada) |
| R4 | Portal en la nube, sin conexión a la red interna | Preventivo | 8.22 | Cloudflare | **Implementado** (por diseño) |
| R4 | WAF de Cloudflare: ruleset administrado gratuito y reglas personalizadas | Preventivo | 8.26 | Cloudflare | Pendiente |
| R5 | Proxy de Cloudflare y regla de rate limiting | Preventivo | 8.20 | Cloudflare | Pendiente |
| R6 | Capacitación contra phishing al personal de Finanzas y Ventas | Preventivo | 6.3 | Personas | Pendiente |
| R6 | La LAN solo navega por 80/443 (LAN-7); listas de bloqueo en el DNS (opcional) | Preventivo | 8.23 | `fw-citelis` | **Implementado** (navegación); DNS opcional |
| R6 | Agente Wazuh en los equipos de usuario | Detectivo | 8.7, 8.16 | `pc-admin`, `pc-ventas` | **Implementado**: ambos *Active* (P11) |
| R7 | LAN bloqueada hacia SERVIDORES (LAN-5) y SERVIDORES hacia la LAN (SRV-1); pruebas P02, P04, P06 y P08 aprobadas | Preventivo | 8.22 | `fw-citelis` | **Implementado** |
| R7 | Firewall `ufw` en cada equipo | Preventivo | 8.20 | Todos los equipos | **Implementado**: `pc-ventas` ya no llega a `pc-admin:22` |
| R8 | Reglas de fábrica "LAN a cualquiera" eliminadas; contraseña de root fuera del repositorio | Preventivo | 8.9, 5.17 | `fw-citelis` | **Implementado** |
| R8 | Panel solo desde `pc-admin` (ajuste de 6.6) y sin reenvíos de puerto | Preventivo | 8.2 | `fw-citelis` | Parcial: ya no hay reenvío 8443, pero `pc-ventas` todavía llega a `192.168.20.1:443` (comprobado el 2-dic) |
| R9 | Dashboard solo desde `pc-admin` (P03/P04) y API 55000 bloqueada (P06) | Preventivo | 8.20 | `fw-citelis` | **Implementado** |
| R9 | Registros de `fw-citelis` hacia Wazuh y revisión diaria de alertas | Detectivo | 8.15, 8.16 | `fw-citelis`, Wazuh | Pendiente |
| R10 | Actualizaciones (P09) y detección de vulnerabilidades de Wazuh | Preventivo | 8.8 | Servidores y clientes | Parcial |
| R11 | Laboratorio en servidor dedicado con RAID-1 y reconstruible con scripts | Correctivo | 8.13 | Servidor del laboratorio | **Implementado** |
| R11 | Copia de los discos de las VMs fuera del servidor | Correctivo | 8.13, 8.14 | Servidor del laboratorio | Pendiente |
| R12 | Regla de no subir secretos, gestor de contraseñas y revisión antes de cada subida | Preventivo | 5.17 | Equipo y repositorio | Parcial (regla aplicada; gestor común pendiente) |
| R13 | MFA en Cloudflare y en el registrador del dominio | Preventivo | 5.17, 8.5 | Cloudflare | Pendiente |

Estados revisados el 2-dic-2026 contra el laboratorio final (secciones 5.4, 5.10 y 10).

### 8.3 Resumen de los controles

| | Implementado | Parcial | Pendiente | Total |
|---|---|---|---|---|
| Preventivo | 10 | 4 | 5 | 19 |
| Detectivo | 2 | 1 | 1 | 4 |
| Correctivo | 1 | 1 | 1 | 3 |
| **Total** | **13** | **6** | **7** | **26** |

> Nota: entre los implementados se cuenta el control de R4 "Portal sin conexión a la red interna", que se cumple por diseño. Como el portal todavía no existe, también puede defenderse como 12 implementados y 8 pendientes.

**Prioridad pendiente:**
1. Panel del firewall solo desde `pc-admin` (R8).
2. WAF y rate limiting (R4 y R5), con dominio propio.
3. Registros del firewall en Wazuh (R9).
4. Copia de respaldos y discos fuera del servidor (R1, R11).

**Controles de política que no se pueden demostrar en el laboratorio:** la capacitación contra phishing (R6) y el cumplimiento de la LFPDPPP (R2).

### 8.4 Declaración de Aplicabilidad (SoA)

La SoA califica los **93 controles** del Anexo A con la escala de madurez de la plantilla:
- *Desconocido*: aún no se ha revisado.
- *Inexistente*: no existe el control.
- *Inicial*: el desarrollo apenas empieza.
- *Limitado*: avanza bien pero no está completo.
- *Definido*: está casi completo, pero sin detalle o sin implementar.
- *Gestionado*: está implementado y empezó a operar.
- *Optimizado*: está plenamente operativo, supervisado y con evidencia.
- *No aplica*.

| Tema del Anexo A | Gestionado | Definido | Limitado | Inicial | Inexistente | Desconocido | No aplica | Total |
|---|---|---|---|---|---|---|---|---|
| A.5 Organizacionales | 3 | 10 | 6 | 14 | 4 | 0 | 0 | 37 |
| A.6 Personas | 0 | 1 | 0 | 1 | 5 | 0 | 1 | 8 |
| A.7 Físicos | 0 | 0 | 0 | 4 | 0 | 10 | 0 | 14 |
| A.8 Tecnológicos | 4 | 3 | 15 | 8 | 2 | 1 | 1 | 34 |
| **Total** | **7** | **14** | **21** | **27** | **11** | **11** | **2** | **93** |

- **Controles en nivel *Gestionado*:** 5.9 (inventario de activos), 5.15 (control de acceso), 5.37 (procedimientos operativos documentados), 8.9 (gestión de la configuración), 8.16 (actividades de supervisión: Wazuh), 8.20 (seguridad de redes) y 8.22 (segregación de redes). Todos tienen evidencia en el repositorio.
- **No aplica:** 6.7 (trabajo remoto: no hay VPN y la WAN no tiene reglas de entrada) y 8.30 (desarrollo tercerizado: el ERP es de código abierto y el portal lo hace el equipo).
- **Desconocido:** casi todos los controles físicos (7.1 a 7.7 y 7.12 a 7.14), porque no hay información de las oficinas reales de Citelis. También 8.17 (sincronización de reloj): [PENDIENTE: confirmar NTP en OPNsense y en los servidores, necesario para correlacionar registros en Wazuh].
- **Corrección necesaria:** la nota de 5.23 dice "El portal se publica con Cloudflare", pero el portal todavía no existe. [PENDIENTE: ajustar la nota cuando el portal esté publicado]

---

## 9. Plan de respuesta a incidentes

Fuente: `incidentes/plan-respuesta.md`, en la rama no fusionada `claude/project-thread-q76m97`. Responsable: CISO.

### 9.1 Objetivo y alcance

Responder de forma ordenada a cualquier incidente que afecte los datos de clientes e inquilinos, el ERP, el portal web o los equipos de Citelis Real Estate. Cubre `fw-citelis`, `srv-wazuh`, `srv-citelis`, `pc-admin`, `pc-ventas` y `portal-citelis`.

### 9.2 Etapas

El plan sigue el ciclo de vida de **NIST SP 800-61 (revisión 2)**. La revisión 3 (2025) reorganiza las recomendaciones según las funciones del NIST CSF 2.0; el ciclo de cuatro fases que se usa aquí corresponde a la revisión 2. [PENDIENTE: confirmar las etapas vistas en clase; si son las seis de SANS, solo se renombran según la tabla]

| NIST SP 800-61 | Equivalente SANS (6 etapas) |
|---|---|
| 1. Preparación | 1. Preparación |
| 2. Detección y análisis | 2. Identificación |
| 3. Contención, erradicación y recuperación | 3. Contención · 4. Erradicación · 5. Recuperación |
| 4. Actividades posteriores al incidente | 6. Lecciones aprendidas |

### 9.3 Equipo de respuesta

| Rol | Persona | Qué hace en un incidente |
|---|---|---|
| Coordinador del incidente (CISO) | Vane | Declara el incidente, asigna tareas, decide la severidad y lleva el registro |
| Contención de red y monitoreo | Abraham | Aísla equipos en `fw-citelis`, revisa alertas en Wazuh y restaura snapshots |
| Aplicaciones y portal | Edgar | Atiende `srv-citelis`, la BD, el ERP y las reglas del WAF |
| Dirección y comunicación | Moy | Aprueba decisiones mayores (p. ej. apagar servicios) y comunica a clientes o autoridades |

### 9.4 Severidades

| Severidad | Ejemplo | A quién se avisa | Tiempo de respuesta |
|---|---|---|---|
| Crítica | Ransomware en `srv-citelis`, robo de datos personales | Todo el equipo y el CEO | Inmediato |
| Alta | Equipo de usuario comprometido, acceso indebido al panel del firewall | CISO, Infraestructura y CEO | Menos de 1 hora |
| Media | Ataques web bloqueados por el WAF de forma repetida; phishing sin clics | CISO y responsable del activo | El mismo día |
| Baja | Escaneo de puertos bloqueado por el firewall | CISO | Se registra y se revisa |

### 9.5 Etapas generales

1. **Preparación.**
   - Herramientas listas: Wazuh (`https://192.168.10.10`, solo desde `pc-admin`), panel de OPNsense y panel de Cloudflare [PENDIENTE: cuenta de Cloudflare].
   - Agentes en `srv-citelis`, `pc-ventas` y `pc-admin`.
   - Snapshots como puntos de restauración.
   - Contraseñas en gestores personales.
   - Carpeta de evidencias `red/evidencias/`.
2. **Detección y análisis.**
   - Fuentes: alertas de Wazuh, registros del firewall, eventos del WAF y reportes de usuarios.
   - El CISO confirma si el incidente es real, identifica el activo afectado con el inventario (7.2) y asigna la severidad.
3. **Contención, erradicación y recuperación.**
   - *Contener:* regla de bloqueo en `fw-citelis`, desconectar la interfaz virtual de la VM (`virsh domif-setlink <vm> <interfaz> down`) o regla de bloqueo en Cloudflare.
   - *Erradicar:* eliminar la causa y cambiar las contraseñas.
   - *Recuperar:* restaurar desde un snapshot o un respaldo, comprobar que el servicio funciona y vigilarlo en Wazuh durante 24 horas.
4. **Actividades posteriores.** Reunión de lecciones aprendidas en menos de 5 días, actualización del análisis de riesgos, de los controles y de este plan, y reporte del incidente (9.7).

### 9.6 Escenarios

**Escenario 1. Ransomware en `pc-admin` (severidad crítica)**

| Etapa | Acciones | Responsable |
|---|---|---|
| Detección | Wazuh alerta de muchos archivos modificados o de un proceso sospechoso; el usuario ve archivos cifrados o una nota de rescate | Abraham, Vane |
| Contención | Bloquear 192.168.20.10 en `fw-citelis` y desconectar su interfaz virtual (`virsh domif-setlink`); revisar en Wazuh si `srv-citelis` muestra actividad anormal | Abraham |
| Erradicación | No pagar el rescate. Identificar el malware con la alerta de Wazuh y cambiar las contraseñas usadas en `pc-admin` (SSH, Wazuh, OPNsense) | Abraham, Vane |
| Recuperación | Reinstalar o restaurar `pc-admin` y su agente. Si `srv-citelis` fue afectado, restaurar `citelis-instalado-con-agente` o el respaldo de la BD | Abraham, Edgar |
| Posterior | Revisar cómo entró (correo, descarga) y reforzar los respaldos fuera del servidor | Vane |

**Escenario 2. Phishing a Finanzas (severidad alta)**

| Etapa | Acciones | Responsable |
|---|---|---|
| Detección | Un empleado reporta un correo falso de "cobranza" o "pago de renta" con un enlace, o Wazuh alerta de un inicio de sesión inusual | Vane |
| Contención | Bloquear el dominio del enlace (lista de bloqueo en el DNS de `fw-citelis` o regla de firewall). Si el usuario entregó su contraseña, cambiarla de inmediato | Abraham |
| Erradicación | Revisar `pc-admin` con Wazuh en busca de descargas o procesos nuevos; eliminar el correo de los demás buzones | Abraham |
| Recuperación | Confirmar que no hubo pagos ni cambios de datos bancarios en el ERP | Edgar, Moy |
| Posterior | Capacitación breve al área de Finanzas con este ejemplo | Vane |

**Escenario 3. Ataque al portal web (severidad media o alta)**

| Etapa | Acciones | Responsable |
|---|---|---|
| Detección | Cloudflare muestra eventos del WAF (SQL injection, XSS) o un pico de tráfico; el portal va lento o no carga | Edgar |
| Contención | Regla personalizada para bloquear las IP o los países de origen; endurecer el rate limiting; si hace falta, activar el modo "Bajo ataque" de Cloudflare | Edgar |
| Erradicación | Corregir el formulario o la página vulnerable y validar las entradas | Edgar |
| Recuperación | Comprobar que el portal carga y que el WAF sigue bloqueando la prueba de ataque | Edgar, Vane |
| Posterior | Guardar captura de los eventos de Cloudflare en `red/evidencias/` y revisar las reglas del WAF | Vane |

> El escenario 3 depende del portal y del WAF, que están pendientes (5.7). El escenario 2 menciona correo y ERP, que no existen en el laboratorio; en la demostración se puede simular con la alerta de Wazuh y el bloqueo de dominio en el DNS.

### 9.7 Plantilla del reporte de incidente

| Campo | Contenido |
|---|---|
| Fecha y hora de detección | |
| Quién lo detectó y cómo | |
| Activo afectado (según el inventario 7.2) | |
| Severidad | |
| Acciones de contención, erradicación y recuperación | |
| Evidencias (capturas, registros) | |
| Causa raíz | |
| Lección aprendida y cambios | |

---

## 10. Pruebas y evidencias

### 10.0 Resultado en el laboratorio final (2-dic-2026)

La batería automática `60-pruebas-citelis.sh` corre dentro de `vm-citelis` y entra a cada máquina **solo por la ruta de operación** (gestión → `pc-admin` → reglas de `fw-citelis`). En las pruebas de bloqueo, un fallo de transporte de SSH **no cuenta** como bloqueo, para evitar falsos positivos. Cada prueba deja un archivo de evidencia con su SHA-256.

| Grupo | Pruebas | Resultado 1-dic 21:52 | Resultado 2-dic 02:09 (con ERP y `ufw`) |
|---|---|---|---|
| Precondiciones | 16: ninguna interfaz, red, semilla ni IP de aprovisionamiento | OK | OK |
| Topología | La red de gestión solo llega a `pc-admin` | OK | OK |
| Filtrado | P01 a P10 (las mismas de la tabla 10.1) | 10/10 OK | 10/10 OK |
| Agentes | P11/V1: 000 + 3 agentes *Active* y ninguna entrada ajena | OK | OK |
| Independencia del SIEM | V4 (huellas de llaves y CA), V5 (alerta con marcador único), V6 (clúster `wazuh-citelis-idx`), V8 (registro con contraseña inválida rechazado) | OK | OK |

Resultado: **todas las pruebas aprobadas, código de salida 0.** P07 ya llega al ERP real. Las pruebas propias del ERP y del SFTP están en la sección 5.4.

**Pruebas adicionales del 2-dic (manuales):**

| Desde | Prueba | Resultado |
|---|---|---|
| `pc-ventas` | 22 de `pc-admin` (movimiento lateral) | Bloqueado (`ufw`) |
| `pc-ventas` | 3306 y 22 de `srv-citelis` | Bloqueados |
| `pc-ventas` | `example.com:8443` | Bloqueado (solo se navega por 80/443) |
| `pc-ventas` | Panel del firewall `192.168.20.1:443` | **Responde**: hallazgo pendiente R8 (6.6) |

### 10.1 Pruebas de filtrado y monitoreo (etapa 1, laptop)

Cómo leer los resultados de `nc`: *succeeded* significa que la conexión pasó; *timed out* significa que el firewall descartó el paquete sin responder.

| # | Desde | Prueba | Esperado | Resultado | Evidencia |
|---|---|---|---|---|---|
| 1 | `pc-admin` | `ssh admincitelis@192.168.10.20` | Conecta | [PENDIENTE] | — |
| 2 | `pc-ventas` | `nc -zv -w 5 192.168.10.20 22` | Bloqueado | **Aprobada**: *timed out* | Figura 3 |
| 3 | `pc-admin` | Navegador a `https://192.168.10.10` | Abre el dashboard | [PENDIENTE] | — |
| 4 | `pc-ventas` | `nc -zv -w 5 192.168.10.10 443` | Bloqueado | **Aprobada**: *timed out* | Figura 3 |
| 5 | `pc-ventas` | `nc -zv -w 5 192.168.10.10 1514` | Conecta | **Aprobada**: *succeeded* | Figura 3 |
| 6 | `pc-ventas` | `nc -zv -w 5 192.168.10.10 55000` | Bloqueado | **Aprobada**: *timed out* | Figura 3 |
| 7 | `pc-ventas` | `https://192.168.10.20` (ERP) | Abre | [PENDIENTE: depende del ERP] | — |
| 8 | `srv-citelis` | `ping -c 2 192.168.20.10` | Sin respuesta | [PENDIENTE] | — |
| 9 | `srv-citelis` | `sudo apt update` | Funciona | **Aprobada** (30-nov: los repositorios respondieron, 50 paquetes actualizables) | Bitácora (sin captura) |
| 10 | `pc-ventas` | `wget --spider https://www.google.com` (`curl` no viene instalado) | Funciona | **Aprobada**: DNS resuelve, `200 OK` | Figura 4 |
| 11 | `srv-wazuh` / dashboard | `agent_control -l` / panel de agentes | 3 agentes *Active* | **Parcial**: `srv-citelis` (001) y `pc-ventas` (002) *Active*; `pc-admin` (003) *Pending*; sin captura del dashboard | `red/servidores.md` y bitácora |

**Resumen de la etapa 1:** 6 aprobadas (2, 4, 5, 6, 9 y 10), 1 parcial (11) y 4 pendientes (1, 3, 7 y 8). Todas se aprobaron después en el laboratorio final (sección 10.0). Las Figuras 3 y 4 son capturas de la etapa 1.

![Figura 3. Pruebas 2, 4, 5 y 6 desde pc-ventas](figuras/pruebas-2-4-5-6-pc-ventas-nc.jpg)

*Figura 3. Desde `pc-ventas`: el puerto 1514 de `srv-wazuh` conecta (prueba 5); los puertos 55000 y 443 de `srv-wazuh` (pruebas 6 y 4) y el 22 de `srv-citelis` (prueba 2) agotan el tiempo de espera porque el firewall los bloquea.*

![Figura 4. Prueba 10: salida a internet desde pc-ventas](figuras/prueba-10-pc-ventas-internet.jpg)

*Figura 4. Configuración de la IP estática con `nmcli` y prueba 10: `wget --spider https://www.google.com` resuelve el nombre y recibe `200 OK` (30-nov-2026, 23:53).*

### 10.2 Otras verificaciones registradas en la bitácora

| Verificación | Resultado | Qué demuestra |
|---|---|---|
| El instalador de Ubuntu en `srv-wazuh` llegó a `archive.ubuntu.com` | Correcto | SRV-2 (DNS) y SRV-3 (web) funcionan |
| `srv-wazuh` descargó `wazuh-install.sh` por HTTPS | Correcto | Salida 443 desde SERVIDORES |
| `pfctl -si` en `fw-citelis` | Filtro **activo** | El filtro quedó encendido después de la configuración |
| `ping 192.168.10.1` desde `srv-wazuh` | Sin respuesta | Esperado: SRV-2 solo permite DNS hacia el firewall |
| `pc-admin` entra al panel `https://192.168.20.1` y sale a internet | Correcto | NAT de la WAN y anti-lockout |
| Registro del agente en `srv-citelis`: `Connected to the server ([192.168.10.10]:1514/tcp)` | Correcto | Comunicación agente-manager |

### 10.3 Pruebas adicionales recomendadas

| Desde | Prueba | Esperado | Para qué |
|---|---|---|---|
| `pc-admin` | `nmap -Pn -p 21,22,443,3306 192.168.10.20` | 22 y 443 pasan; 21 y 3306 *filtered* | Solo están abiertos los servicios autorizados |
| `pc-ventas` | `nc -zv -w 5 192.168.20.1 443` | Bloqueado (después del ajuste de 6.6) | Panel del firewall solo para `pc-admin` |
| `pc-admin` | *Firewall → Log Files → Live View* filtrado por acción *block* | Se ven los paquetes bloqueados | Evidencia de los bloqueos |
| Internet | Prueba simple de SQL injection contra el portal | Bloqueada por el WAF, con evento en Cloudflare | Funcionamiento del WAF |
| `srv-citelis` | Intentos fallidos de SSH | Alerta en Wazuh | Detección (R3) |

[PENDIENTE: ensayo de ataque entre los integrantes antes de la evaluación, coordinado por el CEO]

---

## 11. Problemas encontrados y lecciones aprendidas

| # | Problema | Causa | Solución aplicada | Lección |
|---|---|---|---|---|
| 1 | `pc-admin` se trababa al pasar a `red-lan` (*RCU stalls*) | Combinación de varios vCPU y paravirtualización con el motor de VirtualBox | 1 vCPU, paravirtualización *Ninguno* y PAE/NX | Empezar con la configuración mínima y subir recursos poco a poco |
| 2 | *Kernel panic* "IO-APIC + timer doesn't work" al reiniciar `pc-admin` | I/O APIC activo | I/O APIC desactivado. Con más de 1 vCPU, VirtualBox exige I/O APIC, así que `pc-admin` se quedó con 1 vCPU | Documentar la configuración estable y no cambiarla antes de la demostración |
| 3 | VMs extremadamente lentas (VMM al 74 % y el invitado al 1 %) | VirtualBox corre sobre el hipervisor de Windows (motor *native API*); la seguridad basada en virtualización (VBS) siguió activa aun después de desactivar Hyper-V, la plataforma de VM y la integridad de memoria | No se resolvió; se trabajó con las VMs lentas | Revisar el motor de ejecución antes de armar el laboratorio y prever tiempos largos (Ubuntu Server unos 30 min, Wazuh unos 55 min) |
| 4 | Pantalla gris en `pc-admin` | Controlador gráfico VMSVGA | VBoxSVGA con 128 MB | — |
| 5 | Panel de OPNsense inutilizable desde `pc-admin` (Firefox tardaba minutos en abrir) | Lentitud de la VM | Reenvío temporal 127.0.0.1:8443 desde el anfitrión, con el filtro apagado durante la configuración | Todo acceso temporal se documenta y se retira (retirado al cerrar la etapa 1) |
| 6 | Se perdió la contraseña de root del firewall | Contraseña temporal no guardada | Restablecimiento en modo de un solo usuario | Guardar las credenciales en un gestor desde el primer momento |
| 7 | Los clientes no resolvían nombres (*Temporary failure in name resolution*) | Unbound recursivo se saturaba (unos 4 s por consulta) | Reenvío a 10.0.2.3; unos 150 ms por consulta | Probar el DNS desde los clientes después de cada encendido |
| 8 | Laptop saturada al encender las 5 VMs a la vez; `pc-admin` quedó en pantalla negra y hubo servicios con *FAILED* por tiempo de espera | Arranque simultáneo | Reinicio de `pc-admin` | Encender en orden: `fw-citelis`, luego `srv-wazuh`, luego el resto; empezar 20 a 30 min antes de la demostración |
| 9 | La batería bajó del 97 % al 37 % en unos 25 min | Carga de las VMs | — | Mantener la laptop conectada al cargador |
| 10 | El teclado de VirtualBox no registraba lo enviado desde la IA y a veces perdía clics | VM lenta | Escribir a mano y verificar con zoom antes de pulsar Enter | — |
| 11 | El tráfico `srv-citelis` ↔ `srv-wazuh` no pasa por el firewall | Están en el mismo segmento (capa 2) | La regla LAN-4 se valida desde la LAN; `ufw` para el control dentro del segmento | La segmentación entre redes no protege dentro de una misma red |
| 12 | Diseño inicial con 3 redes | Interpretación amplia del requisito | Se ajustó a 2 segmentos, como pide el profesor | Contrastar cada decisión con el enunciado |
| 13 | Se perdió todo el laboratorio (VMs, snapshots, ISOs) un día antes de la evaluación | Se cerró y se borró por decisión propia sin conservar una copia, después de descartar los `.ova` | Reconstrucción completa con scripts en un servidor dedicado durante la noche del 1-dic (sección 5.10) | Antes de borrar un laboratorio, exportar una copia fuera del anfitrión y comprobar que se puede restaurar |
| 14 | VirtualBox anidado no pasó la prueba de rendimiento en el servidor dedicado (88.96 s frente al límite de 45 s) | CPU Ivy Bridge sin VMCS shadowing; VirtualBox anidado sobre KVM | Cambio a KVM/libvirt: 16.5 s con la misma imagen | Medir con una compuerta objetiva antes de construir encima |
| 15 | En OPNsense 26.7, unas reglas escritas en la sección clásica `<filter>` habrían dejado la LAN abierta y aun así «verificado OK» | 26.7 guarda las reglas en el modelo MVC (`Firewall/Filter/rules`) | Reglas reescritas en MVC y verificadas en vivo con `pf` (25/25) | Verificar el efecto real (`pfctl`, pruebas de red), no solo que el archivo de configuración contenga la regla |
| 16 | `pc-ventas` y `pc-admin` sin IPv4 después de instalar el escritorio | NetworkManager tomó la red sin aplicar el netplan | `netplan apply` y reinicio de comprobación | Repetir la prueba de red después de cada cambio de paquetes grandes |
| 17 | El instalador de Dolibarr se negaba a crear el esquema | Exige `conf.php` escribible durante la instalación | Permiso temporal solo durante la instalación; después, `conf.php` de solo lectura e instalador bloqueado | Leer el mensaje del instalador antes de dar permisos amplios |

---

## 12. Estado actual y pendientes antes de la evaluación

### 12.1 Pendientes técnicos (prioridad para el 2-dic-2026)

| Prioridad | Pendiente | Responsable | Riesgo o control |
|---|---|---|---|
| 0 | **Reconstruir el laboratorio** desde cero con el camino B de `red/retomar-desde-otro-equipo.md`: OPNsense 26.7 con las reglas y el reenvío DNS de `red/reglas-firewall.md`; Ubuntu Server 26.04.1 en `srv-wazuh` y `srv-citelis`; Wazuh 4.14.11; Ubuntu Desktop 24.04.5 en `pc-admin` y `pc-ventas`; agentes. Tiempo medido: unos 30 min por Ubuntu Server y unos 55 min para Wazuh, en total varias horas | Abraham | R11 |
| 1 | Confirmar 3 agentes *Active* en el dashboard y capturarlo (prueba 11) | Abraham | R6, R9 |
| 1 | Ejecutar las pruebas 1, 3 y 8 con captura | Abraham | R3, R7 |
| — | ~~Quitar el reenvío de puerto 8443 de VirtualBox~~ **Hecho** al cerrar el laboratorio (1-dic); no volver a crearlo en la reconstrucción | Abraham | R8 |
| 1 | Restringir el panel del firewall a `pc-admin` (anti-lockout y ajuste de LAN-7, sección 6.6) con un snapshot previo | Abraham | R8 |
| 1 | Captura de *Live View* con bloqueos (confirmar el registro en LAN-5 y SRV-1) | Abraham | Evidencia |
| 1 | Instalar el ERP, la BD (solo en 127.0.0.1) y SFTP en `srv-citelis`; ejecutar la prueba 7 | Edgar | R1, R2 |
| 1 | Portal en Cloudflare con WAF, reglas personalizadas, rate limiting y MFA; probar SQL injection | Edgar | R4, R5, R13 |
| 2 | SSH solo con llaves y sin root en `srv-citelis` | Edgar / Abraham | R3 |
| 2 | Aplicar `ufw` en los 4 equipos y probar `pc-ventas` → `pc-admin` | Abraham / Edgar | R7 |
| 2 | Enviar los registros de `fw-citelis` a Wazuh | Abraham | R9 |
| 2 | Snapshot `demo-lista` de las 5 VMs | Abraham | R11 |
| 2 | Copia del laboratorio reconstruido fuera de la laptop (carpeta de VMs en disco externo o exportación), con una prueba de restauración | Abraham / Vane | R11 |
| 3 | Confirmar NTP en el firewall y los servidores | Abraham | SoA 8.17 |
| 3 | Ensayo de ataque entre los integrantes | Moy | — |

### 12.2 Pendientes de documentación

| Pendiente | Responsable |
|---|---|
| **Fusionar la rama `claude/project-thread-q76m97` en `main`** (controles, plan de incidentes, SoA y Excel actualizado) | Vane / Moy |
| Corregir `red/segmentacion.md` para que describa 2 segmentos (I-1) | Moy |
| Definir en `CONTEXTO.md` el ERP y el dominio | Edgar / Moy |
| Confirmar las etapas de respuesta a incidentes vistas en clase | Vane |
| Confirmar con el profesor la fórmula del riesgo residual (I-6) | Vane |
| Actualizar `controles.md` (agente de `pc-admin`) y la nota de la SoA 5.23 | Vane |
| Documentar `apps/` (servidor, endurecimiento, portal, WAF, servicios y puertos) | Edgar |
| Marcar los entregables y corregir el cronograma de `README.md` (I-9) | Moy |
| Datos de la portada: materia, docente, nombres completos | Moy |

### 12.3 Logística para el día de la evaluación

- Laptop **conectada al cargador**.
- Encender las VMs **20 a 30 minutos antes**, de forma escalonada: `fw-citelis`, luego `srv-wazuh`, luego `srv-citelis`, `pc-ventas` y `pc-admin`.
- Comprobar desde los clientes el DNS, la salida a internet y la lista de agentes antes de empezar.
- Tener a la mano el snapshot `demo-lista` del laboratorio reconstruido y este informe.
- Seguir `red/checklist-demo.md` (encendido, verificaciones, qué mostrar y apagado ordenado).
- Si la reconstrucción no termina a tiempo, declararlo así ante el profesor y presentar lo que sí está demostrado: las capturas de las pruebas 2, 4, 5, 6 y 10 (Figuras 3 y 4), la bitácora y la guía de reconstrucción.

---

## 13. Conclusiones

1. **La segmentación funciona y está probada.** Con dos segmentos unidos por OPNsense y una política de denegación por defecto, un equipo de ventas no puede administrar los servidores ni ver el dashboard o la API de Wazuh, pero conserva el DNS, la navegación y el canal de los agentes. Las capturas de las pruebas 2, 4, 5, 6 y 10 lo respaldan.
2. **El monitoreo XDR llegó a operar.** Wazuh 4.14.11 recibió eventos de `srv-citelis` y `pc-ventas` (*Active*); `pc-admin` quedó en *Pending*. Falta convertirlo en capacidad de detección demostrable: registros del firewall, FIM y alertas de SSH.
3. **El análisis de riesgos orientó las decisiones.** El phishing a Finanzas, el ransomware y la pérdida del anfitrión siguen siendo los riesgos más altos, porque su mitigación depende de las personas y de tener respaldos fuera del laboratorio.
4. **La brecha principal está en aplicaciones y nube.** El servidor de la empresa sin ERP y el portal sin WAF son los requisitos del profesor que faltan, y de ellos dependen la prueba 7 y el escenario 3 del plan de incidentes.
5. **La documentación continua fue clave.** `CONTEXTO.md`, la bitácora y el uso de IA con reglas claras permitieron avanzar en paralelo y reconstruir qué se hizo, con qué comando y por qué. También permitieron detectar las inconsistencias del Anexo C.
6. **El riesgo de no tener respaldos se cumplió.** Al cerrar el laboratorio sin copia, todo lo construido se perdió un día antes de la evaluación. Gracias a la documentación se puede reconstruir, pero cuesta varias horas; una copia fuera del anfitrión lo habría evitado.

**Mejoras futuras:**
- red de invitados aislada (192.168.30.0/24);
- respaldos automáticos fuera del anfitrión;
- MFA en todas las cuentas administrativas;
- filtrado por categorías en el DNS;
- migrar el laboratorio a un anfitrión sin el hipervisor de Windows, para mejorar el rendimiento.

---

## 14. Anexos

### Anexo A. Comandos clave

**Wazuh (manager todo-en-uno)**
```bash
curl -sO https://packages.wazuh.com/4.14/wazuh-install.sh
sudo bash ./wazuh-install.sh -a
sudo /var/ossec/bin/agent_control -l                  # listar agentes
```

**Agente Wazuh en Ubuntu**
```bash
wget -O w.deb https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.14.11-1_amd64.deb
sudo WAZUH_MANAGER=192.168.10.10 WAZUH_AGENT_NAME=<nombre> dpkg -i ./w.deb
sudo systemctl enable --now wazuh-agent
grep -i connect /var/ossec/logs/ossec.log             # verificar la conexión
```

**IP estática en un cliente (`pc-ventas`)**
```bash
nmcli con mod "Wired connection 1" ipv4.method manual ipv4.addresses 192.168.20.11/24 ipv4.gateway 192.168.20.1 ipv4.dns 192.168.20.1
nmcli con up "Wired connection 1"
```

**OPNsense (consola, opción 8 *Shell*)**
```sh
pfctl -si | head -n 2          # estado del filtro
configctl unbound restart      # aplicar cambios del DNS
```

**Pruebas de filtrado**
```bash
nc -zv -w 5 192.168.10.10 1514     # debe conectar
nc -zv -w 5 192.168.10.10 55000    # debe agotar el tiempo
wget -t 1 -T 15 --spider https://www.google.com
```

**`ufw` (ejemplo para `srv-citelis`; planeado)**
```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 192.168.20.0/24 to any port 443 proto tcp
sudo ufw allow from 192.168.20.10 to any port 22 proto tcp
sudo ufw enable
```

### Anexo B. Bitácora resumida

| Fecha | Responsable | Avance |
|---|---|---|
| 30-nov | Abraham | Disco liberado (de 68 a 132 GB); carpeta `C:\Lab-Citelis`; ISOs; VirtualBox 7.2.22 |
| 30-nov | Abraham | VM `fw-citelis` creada; OPNsense 26.7 instalado; interfaces WAN, SERVIDORES y LAN asignadas |
| 30-nov | Abraham | `CONTEXTO.md` aclara que Citelis es una empresa real asignada; el flujo de trabajo pasa a "la IA lee el repositorio" |
| 30-nov | Abraham | `pc-admin` creada y estabilizada (1 vCPU, sin paravirtualización, I/O APIC desactivado, VBoxSVGA); diagnóstico de lentitud |
| 30-nov | Moy | Organigrama |
| 30-nov | Abraham | Reenvío temporal 8443; contraseña de root restablecida; panel configurado: 5 alias y 10 reglas, reglas de fábrica eliminadas |
| 30-nov | Abraham | VMs `srv-wazuh` y `srv-citelis` creadas; Ubuntu Server 26.04.1 en ambas; Wazuh 4.14.11 instalado |
| 30-nov | Abraham | Agente en `srv-citelis` (*Active*); prueba 9; snapshots; `red/servidores.md` |
| 30-nov | Abraham | `pc-ventas` instalada; pruebas 2, 4, 5, 6 y 10 aprobadas con capturas |
| 30-nov | Moy | Diagrama y guía de segmentación con 3 redes (después ajustado) |
| 1-dic | Abraham | Ajuste a 2 segmentos; apagado ordenado; se descartan los `.ova` |
| 1-dic | Vane | Excel de riesgos: 15 activos y 13 riesgos; observación sobre la fórmula del residual |
| 1-dic | Moy | Diagrama final con 2 segmentos; fecha de evaluación corregida |
| 1-dic | Abraham | DNS corregido (reenvío a 10.0.2.3); agente en `pc-ventas` |
| 1-dic | Abraham | Agente instalado en `pc-admin`; segundo encendido; servicio del agente `active`; lecciones de arranque escalonado |
| 1-dic | Vane (rama sin fusionar) | 26 controles, plan de respuesta a incidentes y SoA de 93 controles |
| 1-dic | Abraham | Laboratorio retomado; RAM de `srv-wazuh` corregida a 8192 MB en `red/servidores.md`; lecciones de memoria y arranque (commit `6c32d0a`) |
| 1-dic | Abraham | `red/checklist-demo.md` (encendido escalonado, qué mostrar, fallas conocidas) y diagnóstico de `pc-admin` (`bff972b`) |
| 1-dic | Abraham | `red/retomar-desde-otro-equipo.md`: estado real, caminos A y B, pendientes en orden (`b675791`); PR #3 fusionado en `main` (`1e17536`) |
| 1-dic | Abraham | **Cierre y limpieza**: se quitó el reenvío 8443, se apagaron y borraron las 5 VMs, las ISOs y los instaladores; no queda copia del laboratorio (`a7108c9`) |

### Anexo C. Inconsistencias detectadas en el repositorio y cómo se resolvieron

| ID | Inconsistencia | Resolución en este informe | Acción en el repositorio |
|---|---|---|---|
| I-1 | `red/segmentacion.md` en `main` describe 3 redes (CLIENTES, `pc-cliente`). Se había corregido a 2 en el commit `f1918f2`, pero una subida posterior (`221dc11`) lo restauró | Se describen 2 segmentos; la red de invitados es una mejora futura | Corregir el archivo (Moy) |
| I-2 | Dos versiones de las reglas: `segmentacion.md` (alias en minúsculas, 8 reglas, destinos invertidos) y `reglas-firewall.md` (configuración real) | Se usa `reglas-firewall.md`; las diferencias están en 6.4 | Unificar la documentación |
| I-3 | `CONTEXTO.md` §6 (propuesta) difiere de lo configurado (DNS al firewall, anti-lockout, bloqueos explícitos) | Se documenta la configuración real y la diferencia | Actualizar `CONTEXTO.md` §6 |
| I-4 | La guía indica Ubuntu Server 24.04; se instaló 26.04.1 | Se reporta 26.04.1 | Actualizar la guía |
| I-5 | RAM de `srv-wazuh`: 8192 MB al crearla (bitácora) y 4 GB en `red/servidores.md` | Se reporta 8 GB | **Resuelto**: `red/servidores.md` corregido a 8192 MB (commit `6c32d0a`) |
| I-6 | La fórmula del residual actual usa la eficacia como impacto; algunos objetivos salen mayores que el actual | Se presentan los valores sin corregir y se explica la limitación (7.5) | Confirmar con el profesor (Vane) |
| I-7 | FTP aparece en el requisito y en el diagrama, pero no hay servicio ni regla para el 21 | Se recomienda SFTP por el 22 (6.2, 5.4) | Decidir y documentar (Edgar / Vane) |
| I-8 | El trabajo del CISO (controles, plan de incidentes, SoA, Excel actualizado) está en una rama no fusionada (al 1-dic: 4 commits adelante y 16 atrás de `main`) | Se incluye con aviso en la nota inicial | **Fusionar en `main` antes de la entrega** (resolver primero las diferencias en `CONTEXTO.md`, `bitacora.md` y el Excel) |
| I-10 | Varios documentos describen el laboratorio como encendido, pero se eliminó el 1-dic | Este informe separa lo construido y probado de lo que hay que reconstruir | Actualizar `CONTEXTO.md` y `README.md` con el estado real |
| I-9 | En `README.md` las casillas de entregables siguen sin marcar y el cronograma pone tres metas el 1-dic | No afecta el contenido | Actualizar (Moy) |

### Anexo D. Glosario

| Término | Significado |
|---|---|
| WAF | *Web Application Firewall*: filtra ataques web (inyección SQL, XSS) antes de que lleguen al sitio |
| XDR / SIEM | Plataforma que recoge eventos de los equipos, los correlaciona y genera alertas (aquí, Wazuh) |
| NAT | Traducción de direcciones: permite que las redes internas salgan a internet con la IP de la WAN |
| Anti-lockout | Regla automática de OPNsense que siempre permite el acceso al panel desde la LAN, para no perder el acceso |
| Alias | Nombre que agrupa IPs o puertos en OPNsense para que las reglas se lean mejor |
| Snapshot | Copia del estado de una VM a la que se puede regresar |
| FIM | *File Integrity Monitoring*: detección de cambios en archivos |
| SoA | Declaración de Aplicabilidad: indica qué controles del Anexo A aplican y en qué estado están |
| LFPDPPP | Ley Federal de Protección de Datos Personales en Posesión de los Particulares (México) |

### Anexo E. Referencias

- OPNsense. *Documentación oficial, manual de instalación*. https://docs.opnsense.org/manual/install.html
- Wazuh. *Quickstart* (instalación todo-en-uno y requisitos). https://documentation.wazuh.com/current/quickstart.html
- Wazuh. *Instalación del agente Wazuh*. https://documentation.wazuh.com/current/installation-guide/wazuh-agent/index.html
- ISO/IEC 27001:2022. *Information security, cybersecurity and privacy protection — Information security management systems — Requirements*, Anexo A.
- NIST SP 800-61 Rev. 2 (2012). *Computer Security Incident Handling Guide*. Rev. 3 (2025): *Incident Response Recommendations and Considerations for Cybersecurity Risk Management*.
- Cloudflare. *Documentación del WAF y de rate limiting*. https://developers.cloudflare.com/waf/
- Repositorio del equipo: https://github.com/Abrahamx87/citelis-real-estate (`main` en el commit `a7108c9` y `claude/project-thread-q76m97`).

### Anexo F. Archivos fuente

| Sección del informe | Archivos del repositorio |
|---|---|
| 2, 3 | `README.md`, `CONTEXTO.md`, `roles/*.md`, `documento/organigrama.md` |
| 4, 5 | `red/guia-infraestructura.md`, `red/servidores.md`, `red/reglas-firewall.md`, `bitacora.md`, `red/diagrama-red.png` |
| 6 | `red/reglas-firewall.md`, `red/segmentacion.md`, `CONTEXTO.md` §6 |
| 7 | `documento/analisis-riesgos-inventario.xlsx` (versión de la rama) |
| 8 | `documento/controles.md`, `documento/soa.xlsx` (rama) |
| 9 | `incidentes/plan-respuesta.md` (rama) |
| 10 | `red/servidores.md`, `red/evidencias/*.jpg`, `bitacora.md` |
| 11, 12 | `red/retomar-desde-otro-equipo.md`, `red/checklist-demo.md`, `bitacora.md` |
