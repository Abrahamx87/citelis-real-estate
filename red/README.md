# red/

Aquí van el diagrama de red, la configuración del firewall, el filtrado entre segmentos y las guías de Infraestructura.

Responsables: Infraestructura (configuración) y CEO (diagrama final).

> ✅ **La documentación vigente de cómo funciona el laboratorio está en [../laboratorio/](../laboratorio/README.md)** (arquitectura, redes y firewall, Wazuh, acceso y operación, despliegue, pruebas, problemas conocidos y recursos). Esta carpeta conserva el diagrama, las evidencias del primer montaje y las guías históricas.

## Qué archivo es vigente y cuál es histórico

| Archivo | Estado | Para qué sirve hoy |
|---|---|---|
| [host-final-scaleway.md](host-final-scaleway.md) | ✅ Vigente | Estado del servidor Scaleway, aprobación de KVM anidado y del acceso por WireGuard |
| [reglas-firewall.md](reglas-firewall.md) | ✅ Reglas vigentes · 🕓 nombres de dispositivo históricos | Las 10 reglas (los nombres `em0/em1/em2` son del montaje en laptop) |
| `diagrama-red.drawio` / `.png` | ⏳ Por actualizar (CEO) | Aún usa los nombres de interfaz de la laptop (`em0/em1/em2`) y no muestra `mgmt-citelis`; actualizar con [laboratorio/redes-y-firewall.md](../laboratorio/redes-y-firewall.md) §1–2 |
| [guia-infraestructura.md](guia-infraestructura.md) | 🕓 Histórico | Razonamiento y fases del primer montaje (VirtualBox) |
| [servidores.md](servidores.md) | 🕓 Histórico | Tamaños y pruebas del primer montaje |
| [retomar-desde-otro-equipo.md](retomar-desde-otro-equipo.md) | 🕓 Histórico | Cómo se retomaba el laboratorio de la laptop |
| [checklist-demo.md](checklist-demo.md) | 🕓 Histórico (estructura útil) | Ver [acceso y operación §4](../laboratorio/acceso-y-operacion.md#4-encendido-apagado-y-respaldos) para el vigente |
| [segmentacion.md](segmentacion.md) | 🕓 Obsoleto (proponía 3 segmentos) | Solo razonamiento |
| `evidencias/` | 🕓 Histórico | Capturas de pruebas del primer montaje |

Ruta de lectura por rol: [../INDICE.md](../INDICE.md).
