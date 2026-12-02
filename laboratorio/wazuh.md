# Wazuh (SIEM/XDR): instalación, agentes e independencia

> ✅ **Vigente.** Cómo está montado el servidor XDR, cómo se conectan los tres agentes y por qué el Wazuh de Citelis **no ve ni es visto** por el de ningún otro proyecto.
> Volver al [resumen](README.md) · [Índice por rol](../INDICE.md)

## 1. Qué es y qué componentes hay

**Wazuh** recolecta eventos de seguridad (inicio de sesión, cambios en archivos, procesos, vulnerabilidades, configuración insegura) desde un **agente** instalado en cada equipo, los analiza con reglas en el **manager** y los guarda en el **indexer** para verlos en el **dashboard**.

| Componente | Función | Dónde | Puerto |
|---|---|---|---|
| Manager | Recibe agentes, analiza eventos con reglas, genera alertas | `srv-wazuh` | `1514/tcp` (eventos), `1515/tcp` (alta de agentes), `55000/tcp` (API) |
| Indexer | Almacena y busca alertas (basado en OpenSearch) | `srv-wazuh` | `9200/tcp` (interno; no se expone a la LAN) |
| Dashboard | Interfaz web | `srv-wazuh` | `443/tcp` |
| Agente | Reporta al manager | `srv-citelis`, `pc-admin`, `pc-ventas` | saliente a `192.168.10.10:1514` y `:1515` |

Versión de **todo**: **4.14.11** (agentes iguales al manager; Wazuh no admite agentes más nuevos que el manager). Instalación **todo-en-uno** en `srv-wazuh` (`192.168.10.10`, 8 GiB, 4 vCPU, 90 GiB, Ubuntu Server 26.04).

## 2. Cómo se instaló

| Paso | Qué se hizo | Por qué así |
|---|---|---|
| 1 | Se comprobó que `srv-wazuh` no tuviera **ningún** componente de Wazuh (si había una instalación parcial, el script **aborta**) | Evita sobrescribir una instalación existente |
| 2 | `bash ./wazuh-install.sh -a` **dentro de `srv-wazuh`**, en segundo plano, y el script de despliegue **sondea** hasta que termina | Un corte de SSH ya no interrumpe la instalación. Bajo anidamiento tardó **22 minutos** |
| 3 | La salida del instalador (que imprime contraseñas) se guarda en un archivo 600 **dentro de `srv-wazuh`**; solo se muestra una cola filtrada si falla | Las contraseñas no viajan a L1, a logs ni a chats |
| 4 | Se aplica la **identidad de Citelis** (sección 3) y se prueba la configuración (`wazuh-analysisd -t`) **antes** de reiniciar el manager | Evita dejar el manager caído por un error de edición |
| 5 | Se instala una página HTTPS temporal en `srv-citelis:443` | Es el destino de la prueba LAN-3; el ERP la reemplazará (Apache y 443 son los mismos) |
| 6 | Se instalan los agentes y se espera a que los tres figuren *Active* | Criterio de salida del paso |

**Nunca** se usa la opción `-o` del instalador ni se vuelve a instalar sobre una instalación existente. El instalador oficial acepta `-a` (todo-en-uno); mezclarlo con `-o` (sobrescribir) se descartó por riesgo.

**Contraseña del dashboard:** la genera el instalador y queda en el archivo `wazuh-install-files.tar` **dentro de `srv-wazuh`**. No está en el repositorio ni en ningún chat. Quien la necesite (Abraham) la lee ahí; los scripts la leen dentro de la propia VM y la pasan a `curl` con `-K archivo` (**nunca** como argumento de la línea de comandos, donde cualquiera con `ps` la vería).

## 3. Independencia entre proyectos

**Requisito:** cada proyecto del servidor tiene su **propio** Wazuh. Un agente de un proyecto no puede ser visto, registrado ni listado por el manager del otro. Se logra con identidades distintas en cada capa:

| Elemento | Valor en Citelis | Qué impide |
|---|---|---|
| Nombre del clúster del manager (clúster deshabilitado) | `wazuh-citelis` | Mezclar nodos por nombre |
| `node_name` del manager | `srv-wazuh` | — |
| Nombre del clúster del indexer | `wazuh-citelis-idx` | Que otro indexer se una a este |
| Autoridad certificadora y certificados | Generados **en esta instalación** por `wazuh-certs-tool` | Que dos proyectos confíen en la misma CA. **Prohibido copiar `wazuh-install-files.tar` o certificados entre proyectos** |
| Contraseñas (admin del indexer, API, registro) | Generadas por separado; distintas entre proyectos | Que una credencial de un proyecto abra el otro |
| Registro de agentes (`authd`) | `use_password = yes` con contraseña **propia** de Citelis | Alta de agentes no autorizados |
| Direcciones permitidas (`<allowed-ips>`) | Solo `192.168.10.0/24` y `192.168.20.0/24` | Que un agente de otra red se conecte |
| Cómo apuntan los agentes al manager | Por **IP** (`192.168.10.10`), nunca por un nombre compartido como `wazuh` | Que un nombre DNS los lleve al manager equivocado |
| Grupo de agentes | `citelis` | Ver de dónde viene cada agente |
| Etiqueta en el agente | `<label key="proyecto">citelis</label>` | Identificar origen en cada alerta |
| Regla local de prueba | id **100101**, coincide con `INDEPENDENCIA-CIT` | Probar el flujo completo con un evento benigno |

**Nota técnica:** el `ossec.conf` real del manager trae **dos bloques raíz** `<ossec_config>`. Un editor que lea el archivo como un único XML falla (o duplica elementos). El script edita por texto con comprobaciones y valida cada bloque por separado.

**Desviación declarada:** el CN de la CA **no** es «Citelis Lab CA»; el instalador usa su nombre por defecto (`OU=Wazuh, O=Wazuh, L=California`). La independencia se demuestra por **huellas distintas** de CA y de `client.keys`, no por el nombre.

## 4. Agentes

| Agente | ID | Equipo | Estado (1-dic, 21:53) |
|---|---:|---|---|
| `srv-wazuh` (manager, local) | 000 | `192.168.10.10` | Active/Local |
| `srv-citelis` | 001 | `192.168.10.20` | **Active** |
| `pc-ventas` | 002 | `192.168.20.11` | **Active** |
| `pc-admin` | 003 | `192.168.20.10` | **Active** |

Instalación de cada agente: paquete `wazuh-agent_4.14.11-1_amd64.deb` con `WAZUH_MANAGER=192.168.10.10`, nombre y grupo definidos al instalar. La contraseña de registro llega por entrada estándar a un archivo en memoria (`/run`, tmpfs) y se borra al terminar; el agente **no** conserva copia. Después se ajusta `ossec.conf` (dirección del manager y etiqueta del proyecto) y se reinicia el servicio.

**Ruta de red de cada agente:** `pc-ventas` y `pc-admin` llegan al manager atravesando el firewall por **LAN-4** (`1514`/`1515`); `srv-citelis` está en el mismo segmento que el manager y llega directo, sin pasar por el firewall.

## 5. Cómo se monitorea `srv-citelis` (para Aplicaciones)

- `srv-citelis` ya tiene el agente *Active*. Mientras Dolibarr se instala, Wazuh registra de forma predeterminada: integridad de archivos (`syscheck`), análisis de registros del sistema, detección de *rootkits* y evaluación de configuración (SCA). Detalle en la [documentación oficial](https://documentation.wazuh.com/current/user-manual/index.html).
- Si reinstalas el agente, **apunta a la IP** `192.168.10.10`, usa el nombre `srv-citelis` y el grupo `citelis`. Pide la contraseña de registro al operador; **no la escribas en el repositorio**.
- No abras puertos hacia Wazuh desde el servidor de la empresa: el tráfico del agente es **saliente**.
- Los eventos de tu servidor aparecen en el dashboard filtrando `agent.name: srv-citelis`.

## 6. Verificaciones de independencia: qué se ejecutó y qué falta

La prueba central de V5 usa un **evento benigno identificable**: `logger -t independencia INDEPENDENCIA-CIT-<uuid>` en un agente, que debe producir una alerta de la regla **100101** en el manager propio.

| ID | Qué comprueba | Quién la ejecuta | Estado (1-dic) |
|---|---|---|---|
| **V1** | El manager lista solo `000` + los 3 agentes de Citelis (4 entradas, ninguno de otro proyecto) | `60-pruebas-citelis.sh` (P11/V1) | ✅ |
| V2 | El manager del otro proyecto lista solo los suyos | El otro proyecto | ⏳ no aplica a Citelis |
| V3 | Desde cada manager, los puertos del manager ajeno (`1514`, `1515`, `55000`, `9200`, `443`) fallan | Operador, con ambos proyectos arriba | ⏳ |
| **V4** | Huellas de `client.keys` y de la CA, para compararlas con las del otro proyecto | `60` registra las de Citelis; la comparación la hace el operador | ✅ huellas registradas · ⏳ comparación |
| **V5** | La alerta del evento benigno aparece en el manager propio y en ningún otro | `60` | ✅ propio: regla 100101 desde `pc-ventas` con etiqueta `proyecto=citelis` · ⏳ ausencia en el ajeno |
| **V6** | El indexer tiene `cluster_name = wazuh-citelis-idx` y solo agentes de Citelis | `60` | ✅ clúster *green*, un nodo |
| V7 | En el servidor físico solo escuchan `22/tcp` y `51820/udp` | Operador | ⏳ |
| **V8** | Un agente con contraseña de registro incorrecta es rechazado (`Invalid password`) | `60` | ✅ rechazado desde `192.168.20.11` |
| V9 | En el servidor físico, el reenvío entre los dos proyectos está en `DROP` | Operador | ⏳ (el aislamiento ya se probó en ambos sentidos, ver [arquitectura §4](arquitectura.md#4-aislamiento-entre-proyectos)) |

Dónde está la evidencia de cada una: [pruebas-y-evidencias.md](pruebas-y-evidencias.md).
