# Bitácora del proyecto

Anota aquí cada avance. Una fila por cosa hecha. Es parte de la documentación.

| Fecha | Quién (rol) | IA usada | Qué se hizo | Archivos o comandos | Pendiente |
|---|---|---|---|---|---|
| AAAA-MM-DD | [nombre] ([rol]) | [ej. Claude, ChatGPT] | Ejemplo: instalé Wazuh en srv-wazuh | `red/wazuh.md`, `curl -sO ...` | Instalar agentes en los clientes |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Liberé espacio en el disco C: (de 68 GB a 132 GB libres) y preparé la carpeta del laboratorio `C:\Lab-Citelis` con `ISOs\`, `Instaladores\`, `VMs\`, `Documentacion\` y `Evidencias\` | `C:\Lab-Citelis\` | Ninguno |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Descargué las ISOs (OPNsense 26.7, Ubuntu Server 24.04.5, Ubuntu Desktop 24.04.5.1) y descomprimí la de OPNsense (`.bz2` a `.iso`) | `C:\Lab-Citelis\ISOs\` | Verificar checksum de OPNsense (opcional) |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Instalé VirtualBox 7.2.22 y fijé `C:\Lab-Citelis\VMs` como carpeta de máquinas virtuales | `VirtualBox-7.2.22-175245-Win.exe` | Extension Pack no instalado (no es necesario) |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Creé la VM `fw-citelis` (FreeBSD 64-bit, 1 CPU, 2048 MB, 16 GB) con 3 adaptadores: NAT, `red-servidores` y `red-lan`; ISO de OPNsense montada | VirtualBox, Fase 2 de `red/guia-infraestructura.md` | Instalar OPNsense y asignar interfaces (WAN, SERVIDORES, LAN) |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Instalé OPNsense 26.7 en `fw-citelis` (UFS, disco de 16 GB), quité la ISO y reinicié desde disco. Asigné interfaces: WAN=`em0` (NAT, DHCP `10.0.2.15`), SERVIDORES=`em1` (`192.168.10.1/24`), LAN=`em2` (`192.168.20.1/24`), sin DHCP en las redes internas. La contraseña de root es temporal y no está en el repo | VirtualBox, consola de `fw-citelis`, Fase 2 de `red/guia-infraestructura.md` | Crear `pc-admin`, entrar a `https://192.168.20.1`, cambiar la contraseña de root, activar OPT1 como SERVIDORES, configurar reglas y DNS |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Aclaré en `CONTEXTO.md` que Citelis Real Estate es una empresa real asignada por el profesor y que el equipo simula ser su área de TI (la IA de otro integrante la había llamado "inventada"). Inicié la VM `pc-admin` (Ubuntu Desktop 24.04.5, instalación desatendida de VirtualBox) | `CONTEXTO.md`, VirtualBox | Terminar la instalación de `pc-admin` y pasarla a `red-lan` con IP `192.168.20.10` |
