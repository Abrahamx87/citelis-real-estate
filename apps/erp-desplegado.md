# ERP y servicios de `srv-citelis`: estado desplegado

**Corte:** 2 de diciembre de 2026. Complementa a [servidor.md](servidor.md) (preparación local de Edgar), que sigue como referencia de cómo se diseñó. Este documento describe lo que **está instalado y probado** en el laboratorio del servidor dedicado (KVM).

## 1. Qué hay en `srv-citelis` (192.168.10.20)

| Componente | Versión / configuración | Estado |
|---|---|---|
| Sistema | Ubuntu Server 26.04.1 LTS | Activo |
| ERP | **Dolibarr 24.0.2**, tarball oficial de GitHub (83 798 213 bytes, igual al registrado en `servidor.md`; SHA-256 `e1082162…146cedc`) | Instalado; usuario `admin` creado |
| Base de datos | MariaDB 11.8, BD `dolibarr` (utf8mb4), usuario `dolibarr_user` solo con permisos sobre esa BD | Escucha solo en `127.0.0.1:3306` |
| Web | Apache + PHP 8.5; `https://192.168.10.20` sirve el ERP con certificado de laboratorio (TLS 1.2/1.3, HSTS, `nosniff`, `SAMEORIGIN`); el 80 redirige a 443 | Activo |
| Instalador | `/install` denegado por Apache (403) y `install.lock` en el directorio de documentos | Bloqueado |
| Archivos | Código en `/var/www/dolibarr` (propiedad de root); documentos fuera de la raíz web en `/var/lib/dolibarr/documents`; `conf.php` en modo `440 root:www-data` | — |
| SFTP | Grupo `sftp-citelis`, usuario `sftp-ventas`, `internal-sftp` enjaulado en `/srv/sftp/<usuario>` con carpeta `docs`; **solo llave** (llaves en `/etc/ssh/llaves-sftp/`), sin shell ni reenvío de puertos | Probado |
| SSH | `PasswordAuthentication no`, `PermitRootLogin no`, `MaxAuthTries 3`, `X11Forwarding no` | Activo |
| Fail2ban | Jaula `sshd` (3 intentos en 10 min, bloqueo 30 min) | Activo |
| `ufw` | Entrada denegada; solo 22 desde `pc-admin` (192.168.20.10) y 80/443 desde la LAN | Activo |
| Respaldos | `citelis-respaldo.timer` diario a las 02:30: `mariadb-dump` + documentos + `conf.php`, SHA-256 y 7 copias en `/var/backups/citelis` (permisos 600) | Activo |
| Wazuh | Agente 001 *Active*; además lee los logs del ERP (`citelis-erp-access.log`, `citelis-erp-error.log`) y vigila con FIM en tiempo real `htdocs/conf` y `/etc/ssh/sshd_config.d` | Activo |
| Datos | 2 terceros ficticios («Cliente de prueba 01», «Prospecto de prueba 02», correos `@ejemplo.invalid`) | Datos de prueba |

Las contraseñas (BD, `admin` del ERP) se generaron al azar y están **solo** en el servidor, en un archivo de root con permisos 600. No se imprimen ni se suben al repositorio; pídanselas a Infraestructura.

## 2. Pruebas (2-dic)

| Prueba | Desde | Resultado esperado | Resultado |
|---|---|---|---|
| ERP por HTTPS | `pc-ventas` | 200 y formulario de inicio de sesión | **OK** |
| Login correcto (`admin`) | `srv-citelis` | Sesión iniciada | **OK** |
| Login con contraseña incorrecta | `srv-citelis` | Rechazado | **OK** |
| `/install` | `pc-ventas` | 403 | **OK** |
| SSH a `srv-citelis` | `pc-ventas` | Bloqueado | **OK** |
| MariaDB 3306 | `pc-ventas` | Bloqueado (además solo escucha en 127.0.0.1) | **OK** |
| HTTP 80 | `pc-ventas` | Sin respuesta (el firewall solo permite 443 de la LAN a `srv-citelis`) | **OK** |
| SFTP con llave | `pc-admin` | Entra a `/docs`, sube un archivo, no ve `/etc` | **OK** |
| Shell con la cuenta SFTP | `pc-admin` | «This service allows sftp connections only.» | **OK** |
| Respaldo y restauración | `srv-citelis` | Restaurado en BD temporal; terceros, usuarios y tablas iguales (2 / 1 / 275) | **OK** |

Aviso del instalador: al crear el esquema, Dolibarr 24.0.2 registró 3 avisos de clave duplicada en datos de regiones (`uk_code_region`, `KS-7301`). No afectan el funcionamiento.

## 3. Uso en la demostración
1. Desde `pc-ventas` o `pc-admin`, abrir `https://192.168.10.20` (aceptar el certificado de laboratorio).
2. Iniciar sesión con `admin` (contraseña: la tiene Infraestructura).
3. Mostrar *Terceros* con los datos de prueba.
4. Mostrar desde `pc-ventas` que SSH y 3306 no responden, y en el dashboard de Wazuh (solo desde `pc-admin`) los eventos del agente de `srv-citelis`.

## 4. Pendiente
- Portal público con WAF de Cloudflare (requiere dominio; fuera de este servidor).
- Copia de los respaldos fuera del servidor.
- Certificado firmado por una CA interna (hoy es autofirmado de laboratorio).
