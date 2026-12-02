# Servidor de aplicaciones — Citelis Real Estate

**Responsable:** Edgar, Gerente de Aplicaciones  
**Corte:** 1 de diciembre de 2026

## 1. Alcance y entorno
Laboratorio académico privado. Se prepara una VM local para posteriormente replicar la configuración en el anfitrión del equipo. No se interviene infraestructura real de Citelis.

| Elemento | Preparación local | Integración prevista |
|---|---|---|
| Nombre | srv-citelis | srv-citelis |
| Sistema observado | Ubuntu Server 26.04.1 LTS | Ubuntu Server 26.04.1 según bitácora de Infraestructura |
| Red | NAT, 10.0.2.15 | red-servidores, 192.168.10.20/24 |
| Gateway/DNS | DHCP de NAT | 192.168.10.1 |
| CPU | 1 vCPU tras diagnóstico | Coordinar con Infraestructura |
| ERP | Dolibarr 24.0.2 | Pendiente de replicación |

## 2. Preparación y estabilidad
Se instaló Ubuntu Server en VirtualBox, se actualizaron paquetes y se comprobó el estado del sistema. Se observaron bloqueos de CPU (soft lockup) con dos vCPU; se redujo a una vCPU y se reinició. Durante una observación posterior de aproximadamente 43 minutos no se detectaron nuevos eventos; esto no garantiza que el problema esté resuelto definitivamente.

Comandos de verificación:
```bash
nproc
systemctl --failed
journalctl -k -b -g 'soft lockup'
ip a
```
Se conservaron instantáneas de VirtualBox para recuperación. Los nombres exactos de todas las instantáneas no se verificaron.

## 3. MariaDB
Se instaló MariaDB 11.8.6 y se verificó el servicio activo y habilitado.
```bash
sudo apt install mariadb-server -y
sudo systemctl status mariadb --no-pager
sudo mariadb-secure-installation
```
Se eliminaron usuarios anónimos y la base de prueba, se restringió root remoto y se recargaron privilegios. El servicio escucha localmente en 127.0.0.1:3306.

Preparación de la base de datos (ejemplo reproducible; sustituir el marcador por una contraseña única, nunca publicarla):
```sql
CREATE DATABASE dolibarr CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'dolibarr_user'@'localhost' IDENTIFIED BY 'CONTRASENA_PRIVADA';
GRANT ALL PRIVILEGES ON dolibarr.* TO 'dolibarr_user'@'localhost';
SHOW GRANTS FOR 'dolibarr_user'@'localhost';
```
Se corrigieron errores de sintaxis al cambiar la contraseña y el responsable confirmó que el acceso quedó funcionando. Verificación:
```bash
mariadb -u dolibarr_user -p dolibarr
```
No se publican contraseñas ni hashes.

## 4. Apache
```bash
sudo apt install apache2 -y
sudo systemctl status apache2 --no-pager
```
Resultado observado: active (running), enabled. Advertencia AH00558 sobre nombre del servidor, no fatal.

## 5. PHP
```bash
sudo apt install php libapache2-mod-php php-mysql php-curl php-gd php-intl php-mbstring php-xml php-zip php-soap php-bcmath -y
php -v
sudo systemctl restart apache2
```
Resultado observado: PHP 8.5.4, módulo Apache habilitado, reinicio sin errores visibles. La compatibilidad funcional con el ERP aún debe comprobarse durante la instalación.

## 6. Descarga y preparación de Dolibarr
```bash
cd /tmp
wget https://github.com/dolibarr/dolibarr/archive/refs/tags/24.0.2.tar.gz
tar -xzf 24.0.2.tar.gz
ls -ld dolibarr-24.0.2/htdocs
sudo mv dolibarr-24.0.2 /var/www/dolibarr
ls /var/www/dolibarr/htdocs
```
La primera URL omitía un segmento del repositorio y devolvió 404. Se corrigió y se descargaron 83,798,213 bytes. También se corrigió el nombre del directorio (puntos en la versión) y un error al escribir `ls`. Se verificó la presencia de `htdocs`, `install`, `conf` y otros componentes. No se verificó checksum del archivo descargado.

## 7. Próximo paso (propuesto, no ejecutado ni validado)
Preparar permisos, almacenamiento fuera de la raíz web y VirtualHost. Antes de aplicar, verificar que las rutas correspondan al laboratorio.
```bash
sudo chown -R root:root /var/www/dolibarr
sudo mkdir -p /var/lib/dolibarr/documents
sudo chown -R www-data:www-data /var/lib/dolibarr
sudo chown www-data:www-data /var/www/dolibarr/htdocs/conf
sudo nano /etc/apache2/sites-available/dolibarr.conf
```
Contenido propuesto:
```apache
<VirtualHost *:80>
    ServerName srv-citelis
    DocumentRoot /var/www/dolibarr/htdocs
    <Directory /var/www/dolibarr/htdocs>
        Options -Indexes
        AllowOverride None
        Require all granted
    </Directory>
</VirtualHost>
```
```bash
sudo a2ensite dolibarr.conf
sudo a2dissite 000-default.conf
sudo apache2ctl configtest
sudo systemctl reload apache2
```
Recargar solo si la sintaxis es correcta. Mantener el instalador restringido al laboratorio; no publicarlo en Internet. Configurar el ERP con la base existente y directorio de documentos externo. Al finalizar, restringir escritura de la configuración, bloquear el instalador según documentación de la versión y validar HTTPS antes de usar datos o credenciales reales.

## 8. Pendientes
- Completar instalación gráfica y pruebas funcionales del ERP con datos de prueba.
- Configurar SFTP y verificar autenticación SSH con llaves.
- Resolver instalación de Fail2ban.
- Configurar HTTPS, respaldos y prueba de restauración.
- Replicar configuración en el anfitrión de Infraestructura y validar agente Wazuh, filtrado y acceso desde LAN.
- Portal público de demostración y WAF, coordinados con el equipo.
