# vm-citelis con KVM/libvirt anidado — prueba de arranque de la ISO Alpine por CD

1-dic-2026, 19:48–19:55 CST. Autorizado por el operador (cambio de hipervisor en `vm-citelis` y prueba Alpine). **Veredicto con el criterio estricto (< 45 s): APROBADA.**

## Resultado

| Dato | Valor |
|---|---|
| ISO | `alpine-virt-3.24.4-x86_64.iso`, 70 254 592 bytes (Alpine Linux **3.24**, kernel invitado **6.18.60-0-virt**, OpenRC 0.63.2) |
| SHA-256 | `157d353f8e54252cad2d9812a0d56bb7fa2231fc154a110e1d180d7480ef8b4f` — coincide con (1) el calculado en `vm-citelis`, (2) el `.sha256` oficial de `dl-cdn.alpinelinux.org` y (3) el verificado en la Fase 2 |
| Cómo se arrancó | por **CD** (BIOS + ISOLINUX), 1 vCPU, 512 MB, sin red, sin disco; en el `boot:` se escribe `virt console=ttyS0,115200` (la ISO no trae consola serie por defecto) |
| Tiempo hasta `login:` (ejecución final, 3 corridas) | **16.549 s · 16.667 s · 15.762 s** → mediana **16.549 s**, máximo 16.667 s |
| Ejecución previa (mismas condiciones, antes de corregir una línea informativa del script) | 16.637 s · 16.389 s · 15.768 s |
| `uname -m` dentro del invitado | `x86_64` en las 6 corridas (tras `login: root`) |
| `/dev/kvm` en `vm-citelis` | `crw-rw---- 1 root kvm 10, 232`; módulos `kvm_intel` y `kvm` cargados; 20 líneas `vmx` en `/proc/cpuinfo` |
| Dominio | `<domain type='kvm'>` con `<cpu mode='host-passthrough'>` en las 6 corridas (`virsh dumpxml`); `virsh domcapabilities --virttype kvm` → `kvm` |
| Entorno de L1 | Ubuntu 24.04, kernel 6.8.0-147-generic, QEMU 8.2.2, libvirt 10.0.0, `systemd-detect-virt` = `kvm` |
| **Umbral estricto** | **< 45 s → cumple** (el peor caso, 16.667 s, usa el 37 % del límite) |

## Comparación con VirtualBox (misma `vm-citelis`, misma ISO, mismo procedimiento por CD)

| Hipervisor L1 | Arranque a `login:` |
|---|---|
| VirtualBox 7.2.22 | **88.960 s** (una corrida) → no cumple |
| KVM/libvirt 8.2.2 / 10.0.0 | **16.549 s** (mediana de 3) → cumple |

KVM es **5.4×** más rápido.
Salvedad honesta: la corrida de VirtualBox fue **una sola** y se hizo mientras el RAID terminaba de sincronizar (≈85 %); las de KVM se hicieron tras la sincronización (19:38 CST). Una diferencia de 5× es mucho mayor que el efecto esperado de la sincronización. VirtualBox ya está desinstalado y no se repitió.

## Qué se cambió en `vm-citelis`

- Purgado `virtualbox-7.2` (7.2.22) y eliminados su repositorio y llavero de Oracle; descargados los módulos `vbox*`.
- Eliminada la lista negra `/etc/modprobe.d/blacklist-kvm-for-vbox.conf`; `initramfs` regenerado; `kvm_intel` cargado y persistente (`/etc/modules-load.d/kvm-intel.conf`).
- Instalados `qemu-system-x86`, `qemu-utils`, `libvirt-daemon-system`, `libvirt-clients`, `virtinst`, `cloud-image-utils`, `python3-pexpect`, `libarchive-tools`; `labadmin` añadido a `libvirt` y `kvm`.
- **No se tocó:** L0, la red de `vm-citelis`, la red libvirt `default` (192.168.122.0/24, la crea libvirt), ni `~/VirtualBoxVMs`, `~/citelis`, `~/citelis-diag`, `~/isos-citelis`. No se ejecutó `apt autoremove` (quedan librerías sin uso de las dependencias de VirtualBox).

## Archivos de esta carpeta
`resultado.txt`, `corridas.jsonl`/`corridas.log`, `entorno.txt`, `estado-previo.txt`, `estado-posterior.txt`, `cambio-a-kvm.log`, `prueba.log` (contiene las dos ejecuciones), `serie-1..3.txt` (consola serie completa), `definicion-1..3.xml` y `dominio-1..3.xml`, `cronometro.py` y `SHA256SUMS` (verificado). Los scripts están en `../../l1-citelis/` (`05-cambiar-a-kvm.sh`, `60-prueba-alpine-cd-kvm.sh`).

## Observación para el diseño
Los dominios de esta prueba usan `migratable='on'` (valor por defecto de `virt-install`), suficiente aquí porque los invitados L2 no necesitan VMX. Si en algún momento un L2 debe exponer VMX (L3), habría que fijar `migratable='off'` como se hizo en las L1.
