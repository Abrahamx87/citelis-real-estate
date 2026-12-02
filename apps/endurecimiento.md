# Endurecimiento de srv-citelis

Corte: 2026-12-01. Estado del entorno local de preparación, no del servidor integrado.

## SSH
Configuración observada:
```text
PermitRootLogin no
MaxAuthTries 3
PermitEmptyPasswords no
PubkeyAuthentication yes
```
Validación:
```bash
sudo sshd -t
sudo sshd -T
systemctl status ssh.socket --no-pager
```
Socket activo y habilitado, puerto 22. No se ha confirmado acceso mediante llaves ni desactivación de autenticación por contraseña. No afirmar que SSH es exclusivamente por llaves.

## Firewall local
UFW activo, política de entrada denegada y salida permitida. No se observaron reglas de entrada específicas.
```bash
sudo ufw status verbose
```
La accesibilidad desde otros equipos no está validada. Coordinar reglas mínimas con Infraestructura y CISO; no abrir MariaDB a la red.

## Actualizaciones
Paquete unattended-upgrades instalado. Configuración observada en `/etc/apt/apt.conf.d/20auto-upgrades`:
```text
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
```
En la captura posterior de inicio de sesión no había actualizaciones aplicables inmediatamente. No se verificó historial de ejecución automática.

## Base de datos
MariaDB restringida a localhost. Eliminación de cuentas anónimas y base de prueba; root remoto restringido. Cuenta de aplicación limitada a la base dolibarr. Se cambió la contraseña de aplicación y el responsable confirmó acceso. No publicar credenciales.

## Fail2ban
Instalación pendiente: error de descarga de dependencia python3-pyasyncore durante problemas de conectividad con repositorios. No se considera control operativo.

## Aplicación y pendientes
- Permisos de código y almacenamiento externo: propuestos, pendientes de confirmación.
- HTTPS, bloqueo del instalador, respaldo y restauración, revisión de servicios y acceso SSH por llaves: pendientes.
- Wazuh: Infraestructura documentó agente activo en su VM integrada; no se verificó en la VM local.
- No usar información real de clientes en el laboratorio.
