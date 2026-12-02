# Recursos: versiones, imágenes, enlaces oficiales, glosario y preguntas de defensa

> ✅ **Vigente.** Todo lo que necesitas para **reproducir o consultar** el laboratorio: qué versión de qué, cómo comprobar que una descarga es auténtica, dónde está la documentación oficial y qué significan los términos.
> Volver al [resumen](README.md) · [Índice por rol](../INDICE.md)
> Si dudas de una versión o de un comando, **confírmalo en la documentación oficial** (sección 4) antes de ejecutarlo: las IAs pueden equivocarse.

## 1. Versiones usadas (verificadas el 1-dic-2026)

| Componente | Versión | Dónde |
|---|---|---|
| Servidor físico (L0) | Ubuntu 24.04.5 LTS, kernel 6.8.0 | Scaleway Elastic Metal EM-B112X-SSD |
| `vm-citelis` (L1) | Ubuntu 24.04.5 LTS, kernel 6.8.0 | L1 |
| QEMU / libvirt | 8.2.2 / 10.0.0 | L1 |
| Firewall | **OPNsense 26.7** (FreeBSD 15.1-RELEASE) | `fw-citelis` |
| Servidores | **Ubuntu Server 26.04** (imagen cloud) | `srv-wazuh`, `srv-citelis` |
| Clientes | **Ubuntu 24.04** + `ubuntu-desktop-minimal` | `pc-admin`, `pc-ventas` |
| SIEM/XDR | **Wazuh 4.14.11** (manager, indexer, dashboard y agentes) | `srv-wazuh` y agentes |
| VPN | WireGuard (cliente para Windows 1.1.1) | Laptop de cada integrante |
| ERP (desplegado el 2-dic) | Dolibarr 24.0.2 con MariaDB 11.8.6, Apache y PHP 8.5.4 | `srv-citelis` ([apps/erp-desplegado.md](../apps/erp-desplegado.md)) |
| Prueba de virtualización | Alpine Linux virt 3.24.4 x86_64 | Compuerta KVM |

## 2. Imágenes y verificación

**Nunca se usa una imagen sin comprobar su SHA-256** contra el valor publicado por el proveedor. Los scripts abortan si no coincide.

| Imagen | Tamaño | SHA-256 | Origen |
|---|---:|---|---|
| OPNsense 26.7 *nano* amd64 (`.img.bz2`) | 468 MB | `28d5e2f37e40d87468a924e3006ef10e2ddc6de485b85333d9e3958c84d0cb9d` | `pkg.opnsense.org/releases/26.7/` (suma del archivo de *checksums* oficial; sin firma GPG verificada) |
| Ubuntu 26.04 *resolute* cloud, compilación `20261108` | 821 MB | `7b90593f5532b49b7e3fe3d2743f0d1f0d822e5b07cebcd8e00c0df8069ecab9` | `cloud-images.ubuntu.com` (`SHA256SUMS` firmado por Canonical) |
| Ubuntu 24.04 *noble* cloud, compilación `20261017` | 621 MB | `04e8f2461a16a44e78a370284471f29616cdd9baf1893df25807b71f985b6c94` | `cloud-images.ubuntu.com` (verificada con firma GPG) |
| Alpine virt 3.24.4 x86_64 (ISO de la compuerta) | — | `157d353f8e54252cad2d9812a0d56bb7fa2231fc154a110e1d180d7480ef8b4f` | `alpinelinux.org` |

Cómo verificar a mano:

```bash
sha256sum archivo.img        # Linux
```
```powershell
Get-FileHash .\archivo.img -Algorithm SHA256   # Windows
```

Se fijan **compilaciones con fecha** (no «latest») para que el despliegue sea reproducible.

## 3. Hardware y presupuesto

| Dato | Valor |
|---|---|
| Procesadores | 2 × Intel Xeon E5-2620 **v2** (Ivy Bridge): 12 núcleos / 24 hilos, 2 nodos NUMA. Con VT-x, EPT, anidamiento activo, **sin VMCS shadowing** |
| Memoria | 188 GiB visibles (~96 GiB por nodo), sin swap |
| Disco | RAID-1 por software (`mdadm`): `/boot` 0.5 GB y `/` ~926 GB. **No existe un segundo SSD libre** |
| Reserva de L0 | 16 GiB RAM, 4 hilos, 40 GB de disco |
| Citelis (L1) | 48 GiB, 10 vCPU, 300 GiB |
| Entorno | Operativo y validado antes del miércoles 2-dic-2026, 08:00 CST |
| Presupuesto declarado | Entre 100 y 200 MXN en total; el servidor factura **por hora** hasta su eliminación manual |

## 4. Documentación oficial

| Tema | Enlace |
|---|---|
| Wazuh, manual y guía de instalación | https://documentation.wazuh.com/current/ |
| Wazuh, instalación de agentes | https://documentation.wazuh.com/current/installation-guide/wazuh-agent/index.html |
| OPNsense, documentación | https://docs.opnsense.org/ |
| OPNsense, descargas y sumas de verificación | https://opnsense.org/download/ |
| libvirt | https://libvirt.org/docs.html |
| KVM, virtualización anidada | https://www.linux-kvm.org/page/Nested_Guests |
| cloud-init, fuente de datos NoCloud | https://cloudinit.readthedocs.io/en/latest/reference/datasources/nocloud.html |
| netplan | https://netplan.readthedocs.io/ |
| Imágenes cloud de Ubuntu | https://cloud-images.ubuntu.com/ |
| WireGuard | https://www.wireguard.com/ |
| Scaleway Elastic Metal | https://www.scaleway.com/en/docs/elastic-metal/ |
| Dolibarr | https://www.dolibarr.org |
| Cloudflare WAF | https://developers.cloudflare.com/waf/ |

## 5. Glosario

| Término | Significado en este proyecto |
|---|---|
| **L0 / L1 / L2** | Servidor físico / `vm-citelis` / las cinco máquinas del laboratorio |
| **Virtualización anidada** | Una VM (L1) que a su vez ejecuta VMs (L2) con aceleración por hardware |
| **VMCS shadowing** | Función de algunos procesadores que abarata las salidas de una VM anidada. Estos procesadores **no** la tienen |
| **KVM / QEMU / libvirt** | Módulo del núcleo que acelera VMs / emulador de dispositivos / capa de administración (`virsh`) |
| **virtio** | Dispositivos virtuales pensados para VMs (disco y red rápidos) |
| **qcow2** | Formato de disco virtual con aprovisionamiento ligero |
| **NUMA** | Memoria dividida por procesador; vm-citelis tiene afinidad con un nodo |
| **cloud-init / semilla NoCloud** | Mecanismo que configura una imagen cloud en su primer arranque con una pequeña ISO («semilla») que trae usuario, llave y red |
| **netplan** | Configurador de red de Ubuntu (archivos YAML en `/etc/netplan`) |
| **OPNsense** | Firewall/router de código abierto basado en FreeBSD |
| **Alias** (OPNsense) | Nombre para una IP o un grupo de puertos, para que las reglas se lean fácil |
| **Regla *quick* / formato MVC** | Primera coincidencia gana / formato nuevo en que OPNsense 26.7 guarda reglas y alias |
| **Anti-lockout** | Regla automática que evita que el administrador se quede fuera del panel |
| **Segmento** | Red virtual aislada (aquí: servidores y LAN) |
| **Aprovisionamiento** | Fase temporal de instalación con red y accesos que se retiran antes de medir |
| **SIEM / XDR** | Sistema que reúne y correlaciona eventos de seguridad (Wazuh) |
| **Manager / indexer / dashboard / agente** | Cerebro de reglas / base de alertas / interfaz web / software en cada equipo |
| **`authd`** | Servicio del manager que da de alta agentes (con contraseña de registro) |
| **Salto SSH (`ProxyJump`)** | Entrar a una máquina pasando por otra |
| **WireGuard** | VPN ligera que da acceso privado a `vm-citelis` |
| **Idempotente** | Un script que se puede repetir sin romper nada |
| **SHA-256** | Huella de un archivo; si cambia un solo bit, cambia la huella |
| **ACPI** | Apagado ordenado de una VM (como pulsar el botón de apagar) |
| **RAID-1** | Dos discos en espejo |

## 6. Preguntas probables de la defensa, por rol

Cada respuesta está en el documento indicado; léelo y explícalo con tus palabras.

### CEO
- ¿Cómo está dividida la infraestructura y por qué? → [arquitectura §1 y §5](arquitectura.md)
- ¿Qué se entrega y qué falta? → [README del laboratorio](README.md#pendientes-del-proyecto)
- ¿Cómo sabes que funciona? → [pruebas §5](pruebas-y-evidencias.md#5-resultado-del-1-de-diciembre-de-2026)

### CISO
- ¿Qué controles técnicos hay y dónde se implementan? → [redes §3](redes-y-firewall.md#3-firewall-fw-citelis), [wazuh](wazuh.md), [acceso §2–3](acceso-y-operacion.md)
- ¿Qué riesgos quedaron aceptados? → [problemas §5](problemas-conocidos.md#5-pendientes-de-endurecimiento-riesgo-conocido)
- ¿Qué no cubren las pruebas? → [pruebas §7](pruebas-y-evidencias.md#7-qué-estas-pruebas-no-cubren)
- ¿Cómo se evita que una credencial acabe en el repositorio? → [acceso §3](acceso-y-operacion.md#3-secretos-qué-hay-y-dónde-viven)

### Infraestructura
- ¿Por qué KVM y no VirtualBox? → [arquitectura §3](arquitectura.md#3-por-qué-kvm-anidado-y-no-virtualbox)
- ¿Por qué solo dos segmentos y cómo se filtra entre ellos? → [redes §3–4](redes-y-firewall.md)
- ¿Cómo garantizas que el Wazuh de Citelis es independiente? → [wazuh §3 y §6](wazuh.md#3-identidad-y-aislamiento-de-wazuh)
- ¿Cómo sabes que el acceso de instalación ya no existe? → [acceso §2](acceso-y-operacion.md#2-fases-aprovisionamiento-y-operación)
- ¿Qué falló y cómo lo resolviste? → [problemas conocidos](problemas-conocidos.md)

### Aplicaciones
- ¿Qué puertos puede alcanzar cada equipo hacia tu servidor? → [redes §4](redes-y-firewall.md#4-matriz-de-comunicación-qué-puede-hablar-con-qué)
- ¿Qué te deja Infraestructura y qué falta? → [despliegue §5](despliegue-paso-a-paso.md#5-qué-hereda-aplicaciones)
- ¿Cómo se monitorea tu servidor? → [wazuh §5](wazuh.md#5-cómo-se-monitorea-srv-citelis-para-aplicaciones)
