# Índice y rutas de lectura por rol

> **Empieza aquí si no sabes qué leer.** Elige tu rol en la sección 2 y sigue la ruta en orden: cada una te lleva de lo esencial (15 minutos) a lo necesario para defender tu parte.
> Última revisión: 2026-12-01, noche. Evaluación: miércoles 2 de diciembre de 2026.

**Leyenda de estado** que verás en las tablas:

| Marca | Significa |
|---|---|
| ✅ **Vigente** | Describe el laboratorio actual en el servidor Scaleway (KVM/libvirt). Es lo que se evalúa. |
| 🕓 **Histórico** | Describe el primer montaje en la laptop de Abraham (VirtualBox, 30 nov–1 dic). Sirve para entender decisiones y pruebas anteriores, **no** para operar hoy. |
| ⏳ **Pendiente** | El archivo existe o está previsto, pero falta contenido o validación. |

---

## 1. El proyecto en una página

- **Qué es:** laboratorio de infraestructura híbrida de **Citelis Real Estate** para la Unidad 4 (Ingeniería en Ciberseguridad, ITM). Citelis es una empresa real asignada como caso de estudio; el equipo simula su área de TI en un laboratorio privado con datos de prueba (ver [CONTEXTO.md](CONTEXTO.md), sección 1).
- **Qué se construyó:** una red interna con **dos segmentos** (servidores y LAN) separados por un firewall OPNsense, un SIEM/XDR **Wazuh** con **3 agentes**, un servidor de aplicaciones (ERP Dolibarr, en preparación) y dos equipos cliente. La web pública va aparte, detrás de Cloudflare con WAF.
- **Dónde corre:** un servidor dedicado Scaleway Elastic Metal que aloja una VM de proyecto (`vm-citelis`) y, dentro de ella, las cinco máquinas del laboratorio con KVM/libvirt anidado. Detalle en [laboratorio/arquitectura.md](laboratorio/arquitectura.md).
- **Estado verificado el 1-dic-2026 (noche):** los cinco invitados corren; el firewall aplica las 10 reglas; Wazuh 4.14.11 tiene los 3 agentes *Active*; el acceso de aprovisionamiento se retiró y **las 11 pruebas de filtrado más V1/V4/V5/V6/V8 pasaron**. Resultados con evidencia: [laboratorio/pruebas-y-evidencias.md](laboratorio/pruebas-y-evidencias.md).
- **Qué falta:** ERP Dolibarr funcionando en `srv-citelis` (Aplicaciones), portal web con WAF en Cloudflare (Aplicaciones), documento de activos/riesgos/controles y plan de incidentes (CISO), integración y diagrama final (CEO), ensayo de ataque. Ver [la tabla de pendientes](laboratorio/README.md#pendientes-del-proyecto).

---

## 2. Rutas por rol

Cada ruta indica **qué leer, en qué orden y para qué**. El tiempo es de lectura, no de trabajo.

### 2.1 CEO (Moy): coordinar, integrar y entregar

| Orden | Lee | Para qué | Tiempo | Estado |
|---:|---|---|---|---|
| 1 | [CONTEXTO.md](CONTEXTO.md) | Datos comunes: nombres, IPs, decisiones | 10 min | ✅ |
| 2 | [laboratorio/README.md](laboratorio/README.md) | Cómo encaja todo y qué está listo | 5 min | ✅ |
| 3 | [laboratorio/arquitectura.md](laboratorio/arquitectura.md) | Capas, recursos y por qué se eligió esta arquitectura | 10 min | ✅ |
| 4 | [roles/ceo.md](roles/ceo.md) | Tus tareas y tu prompt | 5 min | ✅ |
| 5 | [documento/organigrama.md](documento/organigrama.md) y [red/diagrama-red.png](red/diagrama-red.png) | Lo que ya existe de tu parte | 5 min | ⏳ el diagrama aún usa `em0/em1/em2`; ver nota abajo |
| 6 | [laboratorio/redes-y-firewall.md](laboratorio/redes-y-firewall.md) (sección 1 y 2) | Datos para **actualizar el diagrama final** (nombres de redes, IPs, interfaz mgmt) | 10 min | ✅ |
| 7 | [laboratorio/pruebas-y-evidencias.md](laboratorio/pruebas-y-evidencias.md) | Qué se probó y con qué resultado, para la integración | 10 min | ✅ |
| 8 | [bitacora.md](bitacora.md) (últimas filas) | Qué hizo cada rol y qué sigue | 5 min | ✅ |

> **Para el diagrama final:** el `diagrama-red.drawio` actual conserva los nombres de interfaz del montaje en laptop (`em0/em1/em2`) y no muestra la red de gestión. En Scaleway la WAN es una red NAT de libvirt (`192.168.122.0/24`), las interfaces del firewall se llaman `vtnet0/1/2` y existe una red de gestión `mgmt-citelis` (`192.168.57.0/24`) solo para la segunda NIC de `pc-admin`. Las IPs de los dos segmentos **no cambiaron**.

### 2.2 CISO (Vane): activos, riesgos, controles e incidentes

| Orden | Lee | Para qué | Tiempo | Estado |
|---:|---|---|---|---|
| 1 | [CONTEXTO.md](CONTEXTO.md) | Datos comunes y filtrado propuesto | 10 min | ✅ |
| 2 | [roles/ciso.md](roles/ciso.md) | Tus tareas y tu prompt | 5 min | ✅ |
| 3 | [laboratorio/redes-y-firewall.md](laboratorio/redes-y-firewall.md) | **Matriz de comunicación real** y las 10 reglas: base para revisar controles | 15 min | ✅ |
| 4 | [laboratorio/wazuh.md](laboratorio/wazuh.md) | Qué detecta el SIEM, qué agentes, cómo se probó (evento de prueba) | 10 min | ✅ |
| 5 | [apps/servicios-y-puertos.md](apps/servicios-y-puertos.md) | Servicios y puertos del servidor de la empresa | 5 min | ⏳ |
| 6 | [laboratorio/acceso-y-operacion.md](laboratorio/acceso-y-operacion.md) | Controles de acceso: WireGuard, llaves, sin exposición pública, retirada del acceso temporal | 10 min | ✅ |
| 7 | [laboratorio/pruebas-y-evidencias.md](laboratorio/pruebas-y-evidencias.md) | Evidencia para citar como control verificado | 10 min | ✅ |
| 8 | [laboratorio/problemas-conocidos.md](laboratorio/problemas-conocidos.md) | Riesgos reales que ya ocurrieron (útiles para el análisis de riesgos) | 10 min | ✅ |
| 9 | [documento/README.md](documento/README.md) y [incidentes/README.md](incidentes/README.md) | Dónde subir tus entregables | 2 min | ⏳ |

### 2.3 Gerente de Infraestructura (Abraham): red, firewall, Wazuh y operación

| Orden | Lee | Para qué | Tiempo | Estado |
|---:|---|---|---|---|
| 1 | [CONTEXTO.md](CONTEXTO.md) | Datos comunes | 10 min | ✅ |
| 2 | [laboratorio/README.md](laboratorio/README.md) | Mapa de todo el laboratorio | 5 min | ✅ |
| 3 | [laboratorio/arquitectura.md](laboratorio/arquitectura.md) | L0/L1/L2, recursos, decisiones y su motivo | 15 min | ✅ |
| 4 | [laboratorio/redes-y-firewall.md](laboratorio/redes-y-firewall.md) | Redes libvirt, MACs, alias y las 10 reglas | 20 min | ✅ |
| 5 | [laboratorio/wazuh.md](laboratorio/wazuh.md) | Instalación, independencia entre proyectos y agentes | 15 min | ✅ |
| 6 | [laboratorio/acceso-y-operacion.md](laboratorio/acceso-y-operacion.md) | Cómo entrar, encender/apagar y qué NO tocar | 15 min | ✅ |
| 7 | [laboratorio/despliegue-paso-a-paso.md](laboratorio/despliegue-paso-a-paso.md) | Orden de ejecución de los scripts y criterio de salida de cada uno | 20 min | ✅ |
| 8 | [laboratorio/pruebas-y-evidencias.md](laboratorio/pruebas-y-evidencias.md) | Las pruebas y cómo repetirlas | 10 min | ✅ |
| 9 | [laboratorio/problemas-conocidos.md](laboratorio/problemas-conocidos.md) | Qué falló y cómo se resolvió | 15 min | ✅ |
| 10 | [laboratorio/recursos.md](laboratorio/recursos.md) | Versiones, imágenes con SHA-256, enlaces oficiales, glosario | 10 min | ✅ |
| 11 | [roles/infraestructura.md](roles/infraestructura.md) | Tus tareas, estado y prompt | 5 min | ✅ |
| 12 | [red/checklist-demo.md](red/checklist-demo.md), [red/guia-infraestructura.md](red/guia-infraestructura.md), [red/retomar-desde-otro-equipo.md](red/retomar-desde-otro-equipo.md) | Historial del montaje en laptop | 🕓 | referencia |

### 2.4 Gerente de Aplicaciones (Edgar): servidor de la empresa y portal con WAF

| Orden | Lee | Para qué | Tiempo | Estado |
|---:|---|---|---|---|
| 1 | [CONTEXTO.md](CONTEXTO.md) | Datos comunes | 10 min | ✅ |
| 2 | [roles/aplicaciones.md](roles/aplicaciones.md) | Tus tareas y tu prompt | 5 min | ✅ |
| 3 | [apps/servidor.md](apps/servidor.md), [apps/endurecimiento.md](apps/endurecimiento.md), [apps/servicios-y-puertos.md](apps/servicios-y-puertos.md) | Lo que ya documentaste (VM local) | 10 min | ⏳ |
| 4 | [laboratorio/redes-y-firewall.md](laboratorio/redes-y-firewall.md) (sección 4, matriz) | **Qué puertos puede alcanzar cada equipo hacia `srv-citelis`** | 10 min | ✅ |
| 5 | [laboratorio/despliegue-paso-a-paso.md](laboratorio/despliegue-paso-a-paso.md) (sección 5, «Qué hereda Aplicaciones») | Cómo está `srv-citelis` en Scaleway hoy (Apache 443 temporal, agente Wazuh) y qué falta | 10 min | ✅ |
| 6 | [laboratorio/wazuh.md](laboratorio/wazuh.md) (sección 5) | Cómo se monitorea tu servidor | 5 min | ✅ |
| 7 | [apps/waf-cloudflare.md](apps/waf-cloudflare.md), [apps/pagina-web.md](apps/pagina-web.md) | Estado del portal y del WAF | 5 min | ⏳ |

### 2.5 Profesor o evaluador

| Quiero ver… | Ve a… |
|---|---|
| Qué se construyó y si funciona | [laboratorio/README.md](laboratorio/README.md) y [laboratorio/pruebas-y-evidencias.md](laboratorio/pruebas-y-evidencias.md) |
| Los dos segmentos y el filtrado | [laboratorio/redes-y-firewall.md](laboratorio/redes-y-firewall.md) |
| El servidor XDR y las dos máquinas cliente con agente | [laboratorio/wazuh.md](laboratorio/wazuh.md) |
| Organigrama, activos, riesgos, controles | [documento/](documento/README.md) |
| Plan de respuesta a incidentes | [incidentes/](incidentes/README.md) |
| Quién hizo qué y cuándo | [bitacora.md](bitacora.md) |

### 2.6 Persona o IA nueva que retoma el proyecto

1. Lee [CONTEXTO.md](CONTEXTO.md) y las últimas 15 filas de [bitacora.md](bitacora.md).
2. Lee [laboratorio/README.md](laboratorio/README.md) (5 min) y [laboratorio/problemas-conocidos.md](laboratorio/problemas-conocidos.md): evita repetir errores ya pagados.
3. Si vas a **operar** el laboratorio: [laboratorio/acceso-y-operacion.md](laboratorio/acceso-y-operacion.md) y [laboratorio/despliegue-paso-a-paso.md](laboratorio/despliegue-paso-a-paso.md).
4. Usa solo nombres, IPs y decisiones de `CONTEXTO.md`. **No subas contraseñas, llaves ni tokens** (este repositorio es público).

---

## 3. «Busco… → Lee…»

| Busco | Lee |
|---|---|
| IPs y nombres de cada equipo | [CONTEXTO.md](CONTEXTO.md) §5 · [laboratorio/redes-y-firewall.md](laboratorio/redes-y-firewall.md) §1 |
| Las reglas del firewall, una por una | [laboratorio/redes-y-firewall.md](laboratorio/redes-y-firewall.md) §3 |
| Qué puede hablar con qué (matriz) | [laboratorio/redes-y-firewall.md](laboratorio/redes-y-firewall.md) §4 |
| Cómo se entra al laboratorio | [laboratorio/acceso-y-operacion.md](laboratorio/acceso-y-operacion.md) §1–2 |
| Cómo se enciende y apaga | [laboratorio/acceso-y-operacion.md](laboratorio/acceso-y-operacion.md) §4 |
| Por qué KVM y no VirtualBox | [laboratorio/arquitectura.md](laboratorio/arquitectura.md) §3 |
| Cómo se instaló Wazuh y cómo se sabe que es independiente | [laboratorio/wazuh.md](laboratorio/wazuh.md) |
| Cómo se verificó que el filtrado funciona | [laboratorio/pruebas-y-evidencias.md](laboratorio/pruebas-y-evidencias.md) |
| Qué script hace qué y en qué orden | [laboratorio/despliegue-paso-a-paso.md](laboratorio/despliegue-paso-a-paso.md) |
| Algo falló: síntoma → causa → solución | [laboratorio/problemas-conocidos.md](laboratorio/problemas-conocidos.md) |
| Versiones, imágenes, SHA-256, documentación oficial, glosario | [laboratorio/recursos.md](laboratorio/recursos.md) |
| Servicios y puertos del servidor de la empresa | [apps/servicios-y-puertos.md](apps/servicios-y-puertos.md) |
| Historial del montaje en laptop | [red/retomar-desde-otro-equipo.md](red/retomar-desde-otro-equipo.md), [red/servidores.md](red/servidores.md) |

---

## 4. Mapa del repositorio

```
├── README.md                  plan del proyecto y cronograma
├── INDICE.md                  ← este archivo: rutas por rol
├── CONTEXTO.md                datos comunes (fuente de verdad de nombres e IPs)
├── bitacora.md                registro de lo que hace cada quien
├── roles/                     tareas y prompt de cada rol (cada archivo abre con su «Ruta de lectura»)
├── laboratorio/        ✅     CÓMO FUNCIONA el laboratorio vigente en Scaleway (KVM/libvirt)
│   ├── README.md              resumen, estado y pendientes
│   ├── arquitectura.md        capas, recursos, decisiones
│   ├── redes-y-firewall.md    redes, MACs, alias, reglas, matriz
│   ├── wazuh.md               SIEM, agentes e independencia
│   ├── acceso-y-operacion.md  acceso, secretos, encendido y apagado
│   ├── despliegue-paso-a-paso.md  scripts, orden y criterios de salida
│   ├── pruebas-y-evidencias.md    pruebas P01–P11, V1–V9 y resultados
│   ├── problemas-conocidos.md     síntoma → causa → solución
│   └── recursos.md            versiones, SHA-256, enlaces oficiales, glosario
├── red/                       diagrama, firewall y guías (varias 🕓 históricas con aviso al inicio)
├── apps/                      servidor de la empresa y portal con WAF (Aplicaciones)
├── documento/                 organigrama, activos, riesgos, controles
└── incidentes/                plan de respuesta a incidentes
```

## 5. Reglas para mantener este índice

- Si agregas un archivo, **agrégalo aquí** (ruta de tu rol y tabla «Busco…»).
- Si un documento queda obsoleto, no lo borres: ponle al inicio un aviso 🕓 que apunte al vigente.
- Si cambia un dato común (IPs, nombres, decisiones), actualiza primero [CONTEXTO.md](CONTEXTO.md) y avisa al grupo.
- Nunca subas contraseñas, llaves, tokens, perfiles de VPN ni la IP pública del servidor.
