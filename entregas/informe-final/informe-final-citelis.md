# Informe final de Citelis Real Estate

**Proyecto de la Unidad 4. Infraestructura híbrida con controles de seguridad**  
Instituto Tecnológico de Morelia  
Ingeniería en Ciberseguridad, grupo B  
Fecha de evaluación: 2 de diciembre de 2026

**Materia:** Fundamentos de Ciberseguridad  
**Docente:** Jose Guadalupe Roque Sanchez

| Rol | Integrante | Número de control |
| --- | --- | --- |
| Dirección General (CEO) | Moises Amador Cienfuegos Jasso | Reservado |
| Seguridad de la Información (CISO) | Vanessa González Paz | Reservado |
| Gerencia de Infraestructura | José Abraham Rodríguez Orozco | Reservado |
| Gerencia de Aplicaciones | Edgar Antonio Torres Patiño | Reservado |

**Índice**

- [1. Contexto de la empresa](#1-contexto-de-la-empresa)
- [2. Diagrama de red](#2-diagrama-de-red)
- [3. Organigrama](#3-organigrama)
- [4. Activos expuestos](#4-activos-expuestos)
- [5. Análisis de riesgos](#5-análisis-de-riesgos)
- [6. Riesgo residual](#6-riesgo-residual)
- [7. Selección de controles y SoA](#7-selección-de-controles-y-soa)
- [8. Respuesta a incidentes](#8-respuesta-a-incidentes)
- [9. Pruebas de penetración](#9-pruebas-de-penetración)
- [10. Problemas encontrados y soluciones](#10-problemas-encontrados-y-soluciones)
- [11. Conclusión](#11-conclusión)

## 1. Contexto de la empresa

Citelis Real Estate es una empresa inmobiliaria real asignada como caso de estudio. El proyecto representa a su área de TI en un laboratorio privado con datos de prueba. El alcance comprende la seguridad de los procesos de venta y arrendamiento de inmuebles, la información de clientes e inquilinos, los contratos, la facturación y la cobranza. El organigrama y el inventario son propuestas académicas porque las fuentes no aportan datos internos de la empresa.

El objetivo fue desplegar una red segmentada, limitar los accesos por función, supervisar los equipos con Wazuh y comprobar la operación del servidor empresarial. Los cuatro entregables se cubren mediante el diagrama y el inventario técnico, la documentación de organización y riesgos, el plan de respuesta a incidentes y el laboratorio probado. El componente público del diseño híbrido queda pendiente de publicación.

| Requisito | Resultado al 2 de diciembre |
| --- | --- |
| Diagrama de red | Dos segmentos internos, gestión separada y matriz de accesos en la sección 2. |
| Organigrama, activos, riesgos y controles | 15 activos, 13 riesgos y 26 controles seleccionados. La SoA documenta 93 controles del Anexo A. |
| Respuesta a incidentes | Plan con responsables, cuatro niveles de severidad y tres escenarios. |
| Laboratorio funcional | Cinco VM operativas en KVM, tres agentes Wazuh activos, ERP Dolibarr, SFTP y restauración de respaldo acreditados en el ZIP. El portal con WAF sigue pendiente. |

El estado técnico se tomó de los resultados finales del 2 de diciembre. La documentación de configuración se usa para explicar el diseño. La verificación de este informe se limita a las evidencias del ZIP.

## 2. Diagrama de red

El laboratorio final corre en un servidor dedicado con Ubuntu 24.04, CPU Intel Xeon E5-2620 v2 y discos en RAID-1. La VM `vm-citelis` tiene 10 vCPU, 48 GiB de RAM y 300 GiB de disco. Dentro de ella, KVM/libvirt aloja las cinco VM. Los perfiles WireGuard del equipo alcanzan únicamente `vm-citelis`, donde se autentican por SSH con llave. Las consolas y los servicios internos quedan en redes privadas.

![Topología de Citelis Real Estate](figuras/diagrama-red.png)

*Figura 1. Diagrama de red de Citelis Real Estate (estado al 2 de diciembre de 2026): dos segmentos unidos por fw-citelis (interfaces vtnet0, vtnet1 y vtnet2), servicios de srv-citelis, ufw por equipo y ubicación prevista del portal en la nube.*

| Red | Direccionamiento y uso |
| --- | --- |
| WAN de libvirt | 192.168.122.0/24, NAT y DHCP. `fw-citelis` usa `vtnet0`, Unbound reenvía al DNS 192.168.122.1. |
| SERVIDORES | 192.168.10.0/24. Puerta de enlace 192.168.10.1 en `vtnet1`. Alberga Wazuh y el ERP. |
| LAN de usuarios | 192.168.20.0/24. Puerta de enlace 192.168.20.1 en `vtnet2`. Alberga Administración y Ventas. |
| Gestión | 192.168.57.0/24. L1 en 192.168.57.1 y segunda NIC de `pc-admin` en 192.168.57.10, con reenvío IPv4 desactivado. Red aislada. |
| Aprovisionamiento | 192.168.58.0/24. Red temporal retirada, sin interfaces activas en los invitados al momento de la prueba. |

| VM | Dirección o interfaz | Función y software | vCPU / RAM / disco |
| --- | --- | --- | --- |
| `fw-citelis` | WAN DHCP, 192.168.10.1 y 192.168.20.1 | OPNsense 26.7, enrutamiento, filtrado, Unbound y NAT. | 1 / 2 GB / 16 GB |
| `srv-wazuh` | 192.168.10.10 | Ubuntu Server 26.04.1 y Wazuh 4.14.11 con manager, indexador y panel. | 4 / 8 GB / 60 GB |
| `srv-citelis` | 192.168.10.20 | Ubuntu Server 26.04.1, Dolibarr 24.0.2, Apache, PHP 8.5, MariaDB 11.8 y SFTP. | 2 / 4 GB / 40 GB |
| `pc-admin` | 192.168.20.10 y 192.168.57.10 | Administración y Finanzas, Ubuntu 24.04 con escritorio mínimo y agente Wazuh. | 1 / 3 GB / 25 GB |
| `pc-ventas` | 192.168.20.11 | Ventas y Arrendamientos, Ubuntu 24.04 con escritorio mínimo y agente Wazuh. | 2 / 3 GB / 25 GB |

El tráfico entre los dos segmentos atraviesa OPNsense. `vm-citelis` carece de IP en ambas redes internas y usa la NIC de gestión de `pc-admin` para administrar. El tráfico entre dos equipos del mismo segmento se controla en el equipo de destino.

| Regla | Origen y destino | Protocolo o acción |
| --- | --- | --- |
| LAN-1 | `pc-admin` → `srv-citelis` | Permite TCP 22, SSH y SFTP autorizado. |
| LAN-2 | `pc-admin` → `srv-wazuh` | Permite TCP 443, panel Wazuh. |
| LAN-3 | LAN → `srv-citelis` | Permite TCP 443, ERP. |
| LAN-4 | LAN → `srv-wazuh` | Permite TCP 1514 y 1515, agentes Wazuh. |
| LAN-5 | LAN → SERVIDORES | Bloquea el tráfico restante hacia ese segmento. |
| LAN-6 | LAN → firewall | Permite DNS TCP/UDP 53. |
| LAN-7 | LAN → destinos permitidos por el orden de reglas | Permite TCP 80 y 443 para navegación. |
| SRV-1 | SERVIDORES → LAN | Bloquea conexiones nuevas. |
| SRV-2 | SERVIDORES → firewall | Permite DNS TCP/UDP 53. |
| SRV-3 | SERVIDORES → exterior | Permite TCP 80 y 443 para actualizaciones. |

Se retiraron las reglas de fábrica «Default allow LAN». La comprobación activa de `pf` registró 25 de 25 verificaciones. La regla de protección contra bloqueo del administrador (*anti-lockout*) sigue permitiendo que `pc-ventas` alcance el panel de OPNsense por la LAN. El hallazgo se desarrolla en la sección 9.

| Equipo | Excepciones a la denegación de entrada de `ufw` |
| --- | --- |
| `srv-citelis` | 22 desde `pc-admin` y 80/443 desde la LAN a nivel de host. OPNsense permite el 443 y bloquea el 80 entre segmentos. MariaDB escucha solo en 127.0.0.1:3306. |
| `srv-wazuh` | 1514/1515 desde `srv-citelis` y la LAN, 443 desde `pc-admin` y 22 desde `srv-citelis` y `pc-admin` en la ruta de operación. |
| `pc-admin` | 22 únicamente por la interfaz de gestión. |
| `pc-ventas` | 22 únicamente desde `pc-admin`. |

Dolibarr usa HTTPS con un certificado de laboratorio. El instalador queda bloqueado. SFTP funciona con llave, directorio enjaulado y sin shell. El respaldo diario del ERP conserva siete copias locales y la prueba de restauración verificó los conteos en una base temporal.

El portal público se diseñó como servicio independiente, con dominio propio, proxy, WAF y limitación de tasa en Cloudflare. Su publicación está pendiente. La transferencia de archivos usa SFTP en TCP 22; no se usa FTP.

*Fuentes: Resultados finales, §§1–3, Redes, direccionamiento y firewall, §§1–4, Reglas y alias de fw-citelis, ERP desplegado, §1.*

## 3. Organigrama

La Dirección General coordina Ventas y Arrendamientos, Administración y Finanzas, Administración de Propiedades, Marketing y Atención al Cliente, y el área de TI. Ventas usa `pc-ventas` y Finanzas usa `pc-admin`. El portal aparece como responsabilidad de Marketing y Aplicaciones dentro del diseño.

![Organigrama del caso de estudio](figuras/organigrama.png)

*Figura 2. Organigrama propuesto para el caso de estudio. Las áreas y los responsables representan la organización académica del equipo. La figura conserva los nombres cortos del esquema original.*

| Rol | Responsable | Función en el proyecto |
| --- | --- | --- |
| Dirección General (CEO) | Moises Amador Cienfuegos Jasso | Coordina áreas, aprueba decisiones y dirige la comunicación ante incidentes. |
| Dirección de Seguridad (CISO) | Vanessa González Paz | Mantiene el inventario, la evaluación de riesgos, la selección de controles y el plan de incidentes. |
| Gerencia de Infraestructura | José Abraham Rodríguez Orozco | Opera la red virtual, OPNsense, la gestión del laboratorio y Wazuh. |
| Gerencia de Aplicaciones | Edgar Antonio Torres Patiño | Opera el servidor empresarial, el ERP, SFTP y el diseño del portal con WAF. |

*Fuente: Organigrama de Citelis Real Estate, apartados de estructura, áreas y roles.*

## 4. Activos expuestos

La plantilla valora cada activo en disponibilidad (D), integridad (I) y confidencialidad (C), con las escalas bajo, medio, medio-alto y alto. La clasificación global procede del inventario. La columna de exposición refleja el entorno final y distingue los servicios accesibles de las funciones previstas. Los datos empresariales de la tabla son categorías del caso de estudio. La base del ERP contiene registros de prueba.

| # | Activo | Responsable | Exposición al corte | Clase y D/I/C |
| --- | --- | --- | --- | --- |
| 1 | Datos personales de clientes e inquilinos | Ventas y Arrendamientos | Base local en srv-citelis. Acceso funcional por el ERP desde la LAN autorizada. | Alta / Medio-Alto / Alto / Alto |
| 2 | Contratos de arrendamiento y venta | Ventas y Arrendamientos | ERP y archivo físico según el inventario. Acceso interno previsto por rol. | Alta / Medio / Alto / Alto |
| 3 | Cobranza, pagos y facturación | Administración y Finanzas | ERP interno accesible por HTTPS desde la LAN autorizada. | Alta / Medio-Alto / Alto / Alto |
| 4 | ERP / sistema de ventas | Aplicaciones | Dolibarr en srv-citelis, HTTPS 443 desde la LAN autorizada. | Alta / Alto / Alto / Medio-Alto |
| 5 | srv-citelis | Aplicaciones / Infraestructura | SERVIDORES. ERP HTTPS desde LAN, SSH/SFTP desde pc-admin y BD en localhost. | Alta / Alto / Alto / Alto |
| 6 | srv-wazuh | Infraestructura | SERVIDORES. Panel solo desde pc-admin. Canales de agentes restringidos. | Alta / Medio-Alto / Alto / Medio-Alto |
| 7 | fw-citelis | Infraestructura | WAN NAT, SERVIDORES y LAN. Panel alcanzable desde toda la LAN al corte. | Alta / Alto / Alto / Medio-Alto |
| 8 | pc-admin | Administración y Finanzas | LAN y red de gestión. SSH de entrada por la segunda NIC de gestión. | Alta / Medio-Alto / Medio-Alto / Alto |
| 9 | pc-ventas | Ventas y Arrendamientos | LAN. Usa ERP y canal de agente. Entrada SSH solo desde pc-admin. | Media / Medio / Medio / Medio-Alto |
| 10 | Portal web (portal-citelis) | Marketing / Aplicaciones | Exposición prevista a Internet detrás de Cloudflare. Publicación pendiente. | Media / Alto / Alto / Bajo |
| 11 | Cuenta de Cloudflare y dominio | Aplicaciones | Infraestructura de gestión del borde público. Dominio y validación pendientes. | Alta / Medio-Alto / Alto / Alto |
| 12 | Credenciales administrativas | Infraestructura | Custodia de administradores y equipos autorizados. Acceso restringido. | Alta / Medio-Alto / Alto / Alto |
| 13 | Respaldos y discos de las VM | Infraestructura | Respaldo local del ERP en srv-citelis. Copia externa de respaldo y discos pendiente. | Alta / Medio-Alto / Alto / Medio-Alto |
| 14 | Servidor dedicado del laboratorio | Infraestructura | Servidor dedicado con RAID-1 y vm-citelis. Exposición del anfitrión limitada a SSH con llave y WireGuard. | Alta / Alto / Medio-Alto / Medio-Alto |
| 15 | Personal de Finanzas y Ventas | Dirección General | Canales humanos de Finanzas y Ventas. Exposición a correo engañoso y uso de datos. | Media / Medio / Medio / Medio |

*Fuentes: Análisis de riesgos e inventario, hoja Inventario de Activos, Resultados finales, §§1–3, ERP desplegado, §1.*

## 5. Análisis de riesgos

La plantilla cruza **probabilidad e impacto** para clasificar el riesgo inherente en cinco niveles, de muy bajo a muy alto. También usa una matriz de probabilidad y vulnerabilidad para determinar la exposición prevista. El cruce de exposición e impacto produce el residual objetivo en una escala de 1 a 8. En la escala de tratamiento, 1 a 3 se consideran riesgos menores, 4 es poco significativo, 5 significativo, 6 importante, 7 mayor y 8 catastrófico.

| ID | Amenaza | Probabilidad | Impacto | Nivel inherente |
| --- | --- | --- | --- | --- |
| R1 | Cifrado de la base de datos empresarial por ransomware. | Media | Alta | Alta |
| R2 | Filtración de datos de clientes e inquilinos. | Media | Media | Media |
| R3 | Fuerza bruta contra SSH de srv-citelis. | Alta | Media | Alta |
| R4 | Inyección SQL o XSS en el portal previsto. | Alta | Media | Alta |
| R5 | Denegación de servicio o bots en el portal previsto. | Media | Alta | Alta |
| R6 | Phishing dirigido a Finanzas y compromiso de pc-admin. | Alta | Alta | Muy Alta |
| R7 | Movimiento lateral desde pc-ventas. | Media | Media | Media |
| R8 | Acceso no autorizado al panel de OPNsense. | Media | Alta | Alta |
| R9 | Caída o compromiso de Wazuh. | Media | Media | Media |
| R10 | Vulnerabilidades en sistemas o aplicaciones sin parchear. | Media | Media | Media |
| R11 | Pérdida o falla del anfitrión del laboratorio. | Media | Alta | Alta |
| R12 | Secretos expuestos en el repositorio o en conversaciones. | Media | Media | Media |
| R13 | Secuestro de cuenta de Cloudflare o del dominio. | Baja | Alta | Media |

La prioridad inherente es R6, phishing a Finanzas, con probabilidad e impacto altos y clasificación muy alta. R1, R3, R4, R5, R8 y R11 tienen riesgo inherente alto. La evaluación guía la selección de controles. Sus niveles son estimaciones de la plantilla y no frecuencias medidas en el laboratorio.

*Fuente: Análisis de riesgos e inventario, hojas Criterios y Evaluación de Riesgos, filas 2 a 14.*

## 6. Riesgo residual

El residual objetivo estima el riesgo si se completan los controles propuestos. La columna «Residual actual» se reproduce para trazabilidad. Su fórmula usa la eficacia de los controles como argumento de impacto, por lo que un aumento de eficacia puede elevar el nivel calculado. Esa limitación impide interpretar la diferencia entre ambas columnas como reducción medida. La priorización se apoya en el riesgo inherente, el objetivo y la evidencia de cada control.

| ID | Actual | Exposición objetivo | Impacto objetivo | Objetivo | Justificación |
| --- | --- | --- | --- | --- | --- |
| R1 | 5 | Baja | Alto | 5 | FIM y restauración local verificados. Falta copia fuera del servidor. |
| R2 | 5 | Muy Baja | Alto | 4 | MariaDB local y privilegios acotados. Cifrado del respaldo y aviso de privacidad pendientes. |
| R3 | 5 | Muy Baja | Medio-Alto | 3 | SSH con llave y Fail2ban. Falta verificar la alerta específica en Wazuh. |
| R4 | 4 | Baja | Medio | 3 | El objetivo depende de publicar y verificar el WAF y los controles de la aplicación. |
| R5 | 4 | Baja | Medio | 3 | Depende de disponer de proxy y limitación de tasa operativos. |
| R6 | 5 | Media | Medio-Alto | 5 | Agentes activos. Persiste la exposición humana mientras falten capacitación y controles de identidad. |
| R7 | 5 | Muy Baja | Medio | 2 | Segmentación y ufw probados. Las reglas locales mitigan el tráfico lateral. |
| R8 | 4 | Muy Baja | Alto | 4 | La consola aún responde desde Ventas. El objetivo supone acceso solo desde Administración. |
| R9 | 5 | Muy Baja | Medio-Alto | 3 | Panel y API restringidos. Faltan registros de OPNsense en el SIEM. |
| R10 | 4 | Baja | Medio | 3 | Egreso para repositorios comprobado. Falta la evidencia integral del ciclo de parches y detección. |
| R11 | 4 | Baja | Alto | 5 | RAID-1 y scripts permiten reconstrucción. Falta recuperación externa probada. |
| R12 | 5 | Muy Baja | Medio-Alto | 3 | Regla de secretos vigente. Gestor común y revisión formal pendientes. |
| R13 | 3 | Muy Baja | Alto | 4 | El objetivo presupone MFA del proveedor y registrador cuando haya dominio. |

Los objetivos más altos son **R1, R6 y R11**, con nivel **5, significativo**. R1 y R11 conservan impacto alto mientras falten copias recuperables fuera del servidor. R6 depende de la exposición del personal, la capacitación y el tratamiento de credenciales. R8 conserva impacto alto en la matriz y prioridad operativa: el panel se alcanzó desde Ventas pese a que el objetivo presupone restringirlo. R4 y R5 representan riesgo de un portal futuro. Sus residuales dependen de habilitar y validar las mitigaciones del borde público.

*Fuentes: Análisis de riesgos e inventario, hoja Evaluación de Riesgos, Resultados finales, §§5 y 7, Borrador, §7.5.*

## 7. Selección de controles y SoA

Se seleccionaron 26 controles del Anexo A de ISO/IEC 27001:2022, clasificados como preventivos, detectivos o correctivos. La tabla aplica el corte operativo del 2 de diciembre. «Parcial» incluye medidas configuradas sin validación específica o con alguna parte pendiente.

| ID | Medida | Tipo | Anexo A | Estado al corte |
| --- | --- | --- | --- | --- |
| R1 | Segmentación: la LAN solo llega a `srv-citelis` por 443 (LAN-3) y se bloquea lo demás (LAN-5) | Preventivo | 8.22 | Implementado |
| R1 | Respaldo diario de la BD y prueba de restauración (fuera del servidor: pendiente) | Correctivo | 8.13 | Parcial: respaldo diario y restauración probada el 2-dic, falta la copia externa |
| R1 | Monitoreo de integridad de archivos (FIM) con el agente Wazuh | Detectivo | 8.16 | Implementado: FIM en tiempo real de `htdocs/conf` y `sshd_config.d` |
| R2 | BD escuchando solo en 127.0.0.1 | Preventivo | 8.3 | Implementado: 3306 no responde desde la LAN |
| R2 | Usuario de BD con mínimos privilegios y respaldos cifrados | Preventivo | 8.2, 8.24 | Parcial: usuario limitado a la BD `dolibarr`, respaldos sin cifrar (permisos 600) |
| R2 | Aviso de privacidad y tratamiento conforme a la LFPDPPP | Preventivo | 5.34 | Pendiente |
| R3 | SSH permitido solo desde `pc-admin` (LAN-1), pruebas P01 y P02 aprobadas | Preventivo | 8.20 | Implementado |
| R3 | SSH solo con llaves, sin acceso de root, `MaxAuthTries 3` y Fail2ban | Preventivo | 8.5 | Implementado |
| R3 | Alerta de Wazuh por intentos fallidos de SSH | Detectivo | 8.16 | Parcial (reglas por defecto activas, sin prueba dedicada) |
| R4 | Portal en la nube, sin conexión a la red interna | Preventivo | 8.22 | Implementado por diseño. Portal sin publicar |
| R4 | WAF de Cloudflare: ruleset administrado gratuito y reglas personalizadas | Preventivo | 8.26 | Pendiente |
| R5 | Proxy de Cloudflare y regla de rate limiting | Preventivo | 8.20 | Pendiente |
| R6 | Capacitación contra phishing al personal de Finanzas y Ventas | Preventivo | 6.3 | Pendiente |
| R6 | La LAN solo navega por 80/443 (LAN-7), listas de bloqueo en el DNS (opcional) | Preventivo | 8.23 | Implementado (navegación), DNS opcional |
| R6 | Agente Wazuh en los equipos de usuario | Detectivo | 8.7, 8.16 | Implementado: ambos *Active* (P11) |
| R7 | LAN bloqueada hacia SERVIDORES (LAN-5) y SERVIDORES hacia la LAN (SRV-1), pruebas P02, P04, P06 y P08 aprobadas | Preventivo | 8.22 | Implementado |
| R7 | Firewall `ufw` en cada equipo | Preventivo | 8.20 | Implementado: `pc-ventas` ya no llega a `pc-admin:22` |
| R8 | Reglas de fábrica "LAN a cualquiera" eliminadas, contraseña de root fuera del repositorio | Preventivo | 8.9, 5.17 | Implementado |
| R8 | Panel solo desde `pc-admin` (ajuste de 6.6) y sin reenvíos de puerto | Preventivo | 8.2 | Parcial: ya no hay reenvío 8443, pero `pc-ventas` todavía llega a `192.168.20.1:443` (comprobado el 2-dic) |
| R9 | Dashboard solo desde `pc-admin` (P03/P04) y API 55000 bloqueada (P06) | Preventivo | 8.20 | Implementado |
| R9 | Registros de `fw-citelis` hacia Wazuh y revisión diaria de alertas | Detectivo | 8.15, 8.16 | Pendiente |
| R10 | Actualizaciones (P09) y detección de vulnerabilidades de Wazuh | Preventivo | 8.8 | Parcial |
| R11 | Laboratorio en servidor dedicado con RAID-1 y reconstruible con scripts | Correctivo | 8.13 | Implementado |
| R11 | Copia de los discos de las VMs fuera del servidor | Correctivo | 8.13, 8.14 | Pendiente |
| R12 | Regla de no subir secretos, gestor de contraseñas y revisión antes de cada subida | Preventivo | 5.17 | Parcial (regla aplicada, gestor común pendiente) |
| R13 | MFA en Cloudflare y en el registrador del dominio | Preventivo | 5.17, 8.5 | Pendiente |

| Tipo | Implementados | Parciales | Pendientes | Total |
| --- | --- | --- | --- | --- |
| Preventivo | 10 | 4 | 5 | 19 |
| Detectivo | 2 | 1 | 1 | 4 |
| Correctivo | 1 | 1 | 1 | 3 |
| **Total del catálogo** | **13** | **6** | **7** | **26** |

El total del catálogo cuenta como implementado por diseño el aislamiento del futuro portal. Con el criterio de operación probada, ese control pasa a pendientes y el balance es **12 implementados, 6 parciales y 8 pendientes**. La publicación, WAF y limitación de tasa quedan pendientes con cualquiera de los dos criterios.

### Declaración de Aplicabilidad

La SoA registra la madurez de los 93 controles del Anexo A. «Gestionado» indica que el control comenzó a operar. «Definido», «Limitado» e «Inicial» representan grados de preparación. «Inexistente», «Desconocido» y «No aplica» registran ausencia, falta de información y exclusión declarada. El archivo no registra controles optimizados. La SoA es un insumo de gestión y su escala se mantiene separada del estado operativo de los 26 controles seleccionados.

| Madurez | A.5 Organización | A.6 Personas | A.7 Físicos | A.8 Tecnología | Total |
| --- | --- | --- | --- | --- | --- |
| Gestionado | 3 | 0 | 0 | 4 | 7 |
| Definido | 10 | 1 | 0 | 3 | 14 |
| Limitado | 6 | 0 | 0 | 15 | 21 |
| Inicial | 14 | 1 | 4 | 8 | 27 |
| Inexistente | 4 | 5 | 0 | 2 | 11 |
| Desconocido | 0 | 0 | 10 | 1 | 11 |
| No Aplica | 0 | 1 | 0 | 1 | 2 |
| Optimizado | 0 | 0 | 0 | 0 | 0 |
| Total | 37 | 8 | 14 | 34 | 93 |

Se registran como gestionados A.5.9, A.5.15, A.5.37, A.8.9, A.8.16, A.8.20 y A.8.22. Los controles físicos desconocidos reflejan falta de información sobre las oficinas. Corresponde revisar A.5.23 por el portal pendiente, la justificación de A.6.7 ante el uso de WireGuard y A.8.17 cuando Infraestructura confirme NTP.

*Fuentes: Selección de controles, Borrador, §8.2, Declaración de Aplicabilidad, hoja Controles del Anexo A.*

## 8. Respuesta a incidentes

El plan usa el ciclo de cuatro fases de NIST SP 800-61, revisión 2, documentado por el equipo. Comienza con preparación, pasa a detección y análisis, reúne contención, erradicación y recuperación en la tercera fase y termina con actividades posteriores. En la ejecución se asignan responsables y evidencias a cada paso. Se aplica a los componentes del laboratorio y prevé el escenario del portal cuando se publique.

| Rol | Tarea durante el incidente |
| --- | --- |
| Vanessa González Paz, CISO | Declara y clasifica el incidente, coordina la respuesta y custodia el registro. |
| José Abraham Rodríguez Orozco, Infraestructura | Revisa Wazuh y los registros de red, aísla equipos y ayuda a reconstruir. |
| Edgar Antonio Torres Patiño, Aplicaciones | Evalúa el ERP, la base de datos o el portal. Valida la restauración de aplicaciones. |
| Moises Amador Cienfuegos Jasso, CEO | Autoriza las decisiones de mayor impacto y coordina las comunicaciones. |

| Severidad | Criterio y aviso | Tiempo objetivo |
| --- | --- | --- |
| Crítica | Ransomware en el servidor o robo de datos. Aviso a todo el equipo y al CEO. | Inmediato |
| Alta | Equipo de usuario comprometido o acceso indebido al firewall. Aviso a CISO, Infraestructura y CEO. | Menos de una hora |
| Media | Phishing sin interacción o eventos web repetidos y bloqueados. Aviso a CISO y propietario del activo. | Mismo día |
| Baja | Sondeo bloqueado sin afectación observada. Registro y revisión por CISO. | Según revisión |

| Escenario | Señales y respuesta | Recuperación y seguimiento |
| --- | --- | --- |
| Ransomware en `pc-admin` | Correlacionar cambios masivos o procesos anómalos en Wazuh. Infraestructura aísla la interfaz virtual con `virsh domif-setlink` y revisa actividad en `srv-citelis`. | Reconstruir la estación, rotar las credenciales afectadas, restaurar el ERP si corresponde y vigilar 24 horas. |
| Phishing a Finanzas | Registrar el reporte y revisar inicios de sesión, procesos y descargas. Bloquear el origen según el plan y proteger las cuentas afectadas. | Verificar pagos y datos bancarios en el ERP. El CISO registra la lección y coordina la capacitación. |
| Ataque al portal | Cuando exista el portal, correlacionar alertas WAF y cambios de tráfico. Aplicaciones contiene el origen según el procedimiento de Cloudflare. | Corregir la causa, verificar disponibilidad y conservar el evento de borde. El escenario queda pendiente de ensayo. |

El expediente del incidente debe registrar fecha y hora de detección, persona y medio de detección, activo, severidad, acciones de contención, erradicación y recuperación, evidencia, causa raíz, lección y cambios. El equipo revisa las lecciones en menos de cinco días y ajusta el plan y los riesgos.

*Fuente: Plan de respuesta a incidentes, §§2–6.*

## 9. Pruebas de penetración

Las pruebas documentadas verifican si los controles aceptan los accesos de operación y bloquean los demás. La corrida automática se registró el **2 de diciembre, de 02:07 a 02:09 CST**, con código de salida 0. El manager registró 000 y los agentes 001 (srv-citelis), 002 (pc-ventas) y 003 (pc-admin) activos. La evidencia incluye 16 precondiciones y TOPO, que confirmaron el retiro del aprovisionamiento y que la gestión solo alcanzaba `pc-admin`. Las pruebas negativas distinguen el bloqueo de un error del transporte SSH.

### Verificación automática

| ID | Origen → destino y método | Esperado → observado | Control |
| --- | --- | --- | --- |
| P01 | `pc-admin` → `srv-citelis:22`, conexión TCP | Conecta → conectó | LAN-1 |
| P02 | `pc-ventas` → `srv-citelis:22`, conexión TCP | Bloqueo → bloqueado | LAN-5 y acceso SSH restringido |
| P03 | `pc-admin` → panel de `srv-wazuh:443`, HTTPS | Conecta → conectó | LAN-2 |
| P04 | `pc-ventas` → `srv-wazuh:443`, conexión TCP | Bloqueo → bloqueado | LAN-5 y panel restringido |
| P05 | `pc-ventas` → `srv-wazuh:1514`, conexión TCP | Conecta → conectó | LAN-4 |
| P06 | `pc-ventas` → API `srv-wazuh:55000`, conexión TCP | Bloqueo → bloqueado | LAN-5, API fuera de la LAN |
| P07 | `pc-ventas` → ERP `srv-citelis:443`, HTTPS | Conecta → conectó | LAN-3 |
| P08 | `srv-citelis` → `pc-admin`, ICMP | Bloqueo → sin respuesta | SRV-1 |
| P09 | `srv-citelis` → repositorios, actualización de índices APT | Funciona → correcto | SRV-2 y SRV-3 |
| P10 | `pc-ventas` → Internet, HTTPS | Funciona → correcto | LAN-6 y LAN-7 |
| P11/V1 | `srv-wazuh`, inventario de agentes | Manager y tres agentes activos → cuatro entradas correctas | Cobertura del SIEM |
| V4 | `srv-wazuh`, registro de huellas de `client.keys` y CA | Huellas disponibles → registradas | Trazabilidad de identidades |
| V5 | `pc-ventas` → `srv-wazuh`, evento benigno con marcador único | Alerta correlacionada → regla 100101 registrada | Ingesta y detección |
| V6 | `srv-wazuh`, consulta al indexador | Índice Citelis saludable → verde e inventario correcto | Identidad y estado del indexador |
| V8 | Cliente de prueba → `authd` en `srv-wazuh`, registro con credencial inválida | Rechazo → rechazado | Control de alta de agentes |

### Pruebas manuales del 2 de diciembre

| Origen → destino y método | Esperado | Observado | Control |
| --- | --- | --- | --- |
| `pc-ventas` → ERP, solicitud HTTPS | 200 y formulario | 200 y formulario | LAN-3, servicio ERP |
| `srv-citelis` → ERP local, autenticación | Admite credencial válida y rechaza inválida | Aceptada / rechazada | Autenticación del ERP |
| `pc-ventas` → instalador del ERP, solicitud HTTPS | 403 | 403 | Deshabilitación del instalador |
| `pc-ventas` → `srv-citelis`, pruebas TCP 22 y 3306 | Bloqueo | Bloqueados | SSH restringido, BD local |
| `pc-ventas` → `srv-citelis:80`, prueba HTTP | Sin respuesta | Sin respuesta | Filtrado entre segmentos |
| `pc-ventas` → `pc-admin:22`, prueba de alcance | Bloqueo local | Bloqueado por `ufw` | Contención en la LAN |
| `pc-ventas` → Internet, conexión TCP 8443 | Bloqueo | Bloqueado | Política de salida |
| `pc-ventas` → panel OPNsense 192.168.20.1:443 | Acceso administrativo restringido | El panel respondió | **Hallazgo abierto R8** |
| `pc-admin` → SFTP de `srv-citelis`, autenticación por llave | Acceso a `/docs`, sin acceso a `/etc` ni shell | Subió un archivo, `/etc` fuera del alcance y shell rechazada | SFTP enjaulado |
| `srv-citelis` → base temporal, restauración | Coincidencia de conteos | 2 terceros, 1 usuario y 275 tablas en ambas bases | Respaldo y recuperación |

**Hallazgo abierto R8.** El panel de OPNsense responde desde `pc-ventas`. La evidencia demuestra alcance al panel y no acredita un inicio de sesión. La corrección propuesta es permitir la administración únicamente desde `pc-admin`, preservar un acceso de recuperación, retirar el permiso general de *anti-lockout* y ajustar el orden de las reglas. Para cerrar R8 se requieren dos comprobaciones, una conexión permitida desde `pc-admin` y otra bloqueada desde `pc-ventas`.

**Ensayo de evaluación.** El profesor define el alcance y el equipo de TI registra la ventana del ejercicio. Infraestructura vigila el estado de los agentes, autenticaciones, cambios de integridad y eventos disponibles del ERP. Mientras no exista el envío de registros de OPNsense al SIEM, coteja sus bloqueos en el panel local. El CISO clasifica los eventos y coordina el aislamiento si se observa afectación. Aplicaciones verifica la continuidad del ERP y el equipo conserva horas, alertas, reglas y resultados. El ensayo sigue pendiente.

*Fuentes: Resultados finales, §§4–7, ERP desplegado, §2, Plan de respuesta a incidentes.*

## 10. Problemas encontrados y soluciones

El primer laboratorio se preparó con VirtualBox en una laptop. Esa etapa aportó pruebas parciales y terminó el 1 de diciembre sin conservar una copia recuperable. La reconstrucción en el servidor dedicado aportó la evidencia final de las secciones anteriores.

| Problema | Causa | Solución o resultado | Lección |
| --- | --- | --- | --- |
| Arranque anidado lento | Virtualización anidada sobre CPU Ivy Bridge sin VMCS shadowing. | KVM redujo la compuerta de 88.96 s a 16.5 s, frente al límite de 45 s. | Medir antes de desplegar. |
| Reglas de OPNsense no efectivas en el formato clásico | OPNsense 26.7 administra el filtrado mediante el modelo MVC. | Reglas en MVC y validación de 25 comprobaciones activas de `pf`. | Revisar la política cargada y probar el tráfico. |
| Clientes sin IPv4 después del escritorio | NetworkManager tomó el control de la red durante la instalación. | Reaplicación de Netplan y prueba después de reiniciar. | Verificar IP, rutas y acceso tras cambios de paquetes. |
| Falso fallo de TOPO | El sondeo interpretaba incorrectamente el listado de redes. | Se corrigió el criterio y se repitió la corrida. | Verificar asociaciones de NIC y red. |
| Configuración de Wazuh con dos bloques raíz | El archivo `ossec.conf` contiene dos bloques `ossec_config`. | Edición por patrones y validación de la configuración con Wazuh. | Probar contra el archivo de la versión instalada. |
| Instalador de Dolibarr sin permisos | El instalador requería escribir en `conf.php`. | Escritura temporal durante la instalación y bloqueo posterior del instalador. | Retirar permisos temporales tras usarlos. |
| Riesgo de perder SSH con `ufw` | Una regla nueva podía bloquear la sesión de administración. | Reversión programada a cinco minutos durante los cambios. | Confirmar una nueva sesión antes de cancelar la reversión. |
| Pérdida completa de la primera etapa | Eliminación del laboratorio y descarte de exportaciones sin copia externa. | Reconstrucción por scripts. Copia externa aún pendiente. | Exportar fuera del anfitrión y ensayar restauración antes de eliminar. |
| `pc-admin` se trababa o presentaba errores de temporizador | Combinación de varios vCPU, paravirtualización e I/O APIC en la etapa inicial. | Se estabilizó con un vCPU y ajustes del hipervisor. | Empezar con recursos mínimos y documentar la configuración estable. |
| Lentitud, batería y pantalla gris en la laptop | Motor de virtualización, carga simultánea y controlador gráfico. | Se ajustó el controlador gráfico y se escalonaron los arranques. El cambio a servidor dedicado resolvió la dependencia de la laptop. | Comprobar capacidad y arranque por etapas. |
| Acceso lento al panel desde la primera VM de administración | Lentitud del equipo de operación. | Redirección local temporal, retirada al terminar esa etapa. | Registrar y retirar todo acceso temporal. |
| Pérdida de credencial del firewall | La credencial temporal no estaba resguardada. | Restablecimiento durante la etapa inicial. | Registrar credenciales mediante el mecanismo autorizado desde el inicio. |
| DNS intermitente | Unbound recursivo tardaba demasiado bajo la carga del laboratorio. | Reenvío al DNS del hipervisor, con 192.168.122.1 en la plataforma final. | Probar resolución desde ambos segmentos. |
| Tráfico lateral dentro de un segmento | El tráfico de capa 2 no cruza OPNsense. | `ufw` en los cuatro invitados y prueba de `pc-ventas` hacia `pc-admin`. | Aplicar filtrado en cada host. |
| Diseño inicial con tres redes de negocio | Interpretación amplia del enunciado. | Dos segmentos de negocio y gestión fuera de banda. | Separar las redes de usuarios y servidores de las redes de operación. |

![Evidencia histórica de filtrado y del puerto de agentes Wazuh](figuras/pruebas-2-4-5-6-pc-ventas-nc.jpg)

*Figura 3. Captura de la primera etapa. Registra conectividad al puerto 1514 y falta de respuesta en los puertos de administración probados.*

![Evidencia histórica de navegación HTTPS](figuras/prueba-10-pc-ventas-internet.jpg)

*Figura 4. Captura de la primera etapa. El cliente de Ventas resolvió y recibió una respuesta HTTPS 200.*

*Fuentes: Resultados finales, §6, Borrador, §11, Problemas conocidos del laboratorio.*

## 11. Conclusión

El equipo dejó un laboratorio funcional en KVM con segmentación en dos redes, administración por WireGuard y SSH, filtrado de OPNsense y de los equipos, monitoreo Wazuh y un ERP protegido por HTTPS. Las pruebas del 2 de diciembre acreditan acceso al ERP desde la LAN autorizada, restricciones a SSH y MariaDB, recepción de eventos por Wazuh y restauración de un respaldo en una base temporal.

Para cerrar el proyecto queda restringir el panel de OPNsense a `pc-admin`, integrar los registros del firewall con Wazuh, guardar y probar copias fuera del servidor y desplegar el portal con WAF cuando se disponga del dominio. La atención a R8 y la copia externa son prioridades operativas por el acceso observado y por la pérdida de la primera etapa. El ensayo de evaluación permitirá comprobar la coordinación del plan de respuesta.

*Fuente: Resultados finales, §§4–7, Borrador, §§12–13.*

