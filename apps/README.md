# apps/

Aquí van la configuración del servidor de la empresa (ERP/ventas, FTP, SSH, base de datos) y de la página con WAF en Cloudflare.

Responsable: Gerente de Aplicaciones (Edgar).

| Archivo | Contenido | Estado |
|---|---|---|
| [servidor.md](servidor.md) | Preparación de `srv-citelis` y avances de Dolibarr | Referencia: hecho en la VM local de Edgar |
| [erp-desplegado.md](erp-desplegado.md) | **Estado real en el laboratorio**: Dolibarr 24.0.2 por HTTPS, MariaDB local, SFTP enjaulado, Fail2ban, `ufw`, respaldos y pruebas | ✅ Desplegado y probado el 2-dic |
| [endurecimiento.md](endurecimiento.md) | SSH, firewall local, actualizaciones, base de datos | ⏳ Parcial |
| [servicios-y-puertos.md](servicios-y-puertos.md) | Servicios y puertos para el CISO | ⏳ Falta la matriz final de puertos |
| [pagina-web.md](pagina-web.md) | Portal de demostración | ✅ Publicado por HTTPS el 2-dic |
| [waf-cloudflare.md](waf-cloudflare.md) | Cloudflare WAF | ⏳ Pendiente |

**Antes de seguir, lee:** [../laboratorio/despliegue-paso-a-paso.md §5](../laboratorio/despliegue-paso-a-paso.md#5-qué-hereda-aplicaciones) (qué deja listo Infraestructura en `srv-citelis` y tu lista de pendientes con criterio de cierre) y [../laboratorio/redes-y-firewall.md §4](../laboratorio/redes-y-firewall.md#4-matriz-de-comunicación-qué-puede-hablar-con-qué) (qué puertos puede alcanzar cada equipo). Ruta completa: [../INDICE.md](../INDICE.md).
