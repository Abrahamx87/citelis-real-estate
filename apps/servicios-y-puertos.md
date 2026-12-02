# Servicios, puertos y datos — información para CISO

Corte: 2026-12-01. Diferenciar servicio instalado de puerto permitido por firewall.

| Servicio | Puerto/protocolo | Estado local | Acceso previsto |
|---|---|---|---|
| OpenSSH | 22/TCP | Socket activo; acceso remoto no probado | Administración desde pc-admin |
| SFTP | 22/TCP | Pendiente de prueba/configuración | Usuarios autorizados según política |
| Apache HTTP | 80/TCP | Servicio activo; acceso remoto no probado | Instalación local temporal |
| ERP HTTPS | 443/TCP | Pendiente | LAN autorizada |
| MariaDB | 3306/TCP | Activo en 127.0.0.1 | Solo localhost |
| Wazuh agente | 1514 y 1515/TCP | No verificado en VM local | Salida al manager según Infraestructura |
| Portal público | 443/TCP | Pendiente | Nube, detrás de WAF |

UFW local activo con entrada denegada por defecto. Las reglas finales se coordinan con CISO e Infraestructura. No se propone FTP sin cifrado ni acceso externo a MariaDB.

## Datos previstos (no cargados todavía)
- Clientes y prospectos ficticios, contactos y oportunidades comerciales.
- Productos o servicios inmobiliarios de prueba, cotizaciones y facturas simuladas.
- Cuentas, roles, registros de actividad y documentos de prueba.
- Portal: información pública de demostración y contacto ficticio.

## Validaciones pendientes
Acceso autorizado al ERP desde LAN, bloqueo de accesos no autorizados, HTTPS, SFTP, respaldo/restauración y eventos de monitoreo. No se ha confirmado la matriz final de puertos abiertos.
