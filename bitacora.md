# Bitácora del proyecto

Anota aquí cada avance. Una fila por cosa hecha. Es parte de la documentación.

| Fecha | Quién (rol) | IA usada | Qué se hizo | Archivos o comandos | Pendiente |
|---|---|---|---|---|---|
| AAAA-MM-DD | [nombre] ([rol]) | [ej. Claude, ChatGPT] | Ejemplo: instalé Wazuh en srv-wazuh | `red/wazuh.md`, `curl -sO ...` | Instalar agentes en los clientes |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Liberé espacio en el disco C: (de 68 GB a 132 GB libres) y preparé la carpeta del laboratorio `C:\Lab-Citelis` con `ISOs\`, `Instaladores\`, `VMs\`, `Documentacion\` y `Evidencias\` | `C:\Lab-Citelis\` | Ninguno |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Descargué las ISOs (OPNsense 26.7, Ubuntu Server 24.04.5, Ubuntu Desktop 24.04.5.1) y descomprimí la de OPNsense (`.bz2` a `.iso`) | `C:\Lab-Citelis\ISOs\` | Verificar checksum de OPNsense (opcional) |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Instalé VirtualBox 7.2.22 y fijé `C:\Lab-Citelis\VMs` como carpeta de máquinas virtuales | `VirtualBox-7.2.22-175245-Win.exe` | Extension Pack no instalado (no es necesario) |
| 2026-11-30 | Abraham (Infraestructura) | Claude | Creé la VM `fw-citelis` (FreeBSD 64-bit, 1 CPU, 2048 MB, 16 GB) con 3 adaptadores: NAT, `red-servidores` y `red-lan`; ISO de OPNsense montada | VirtualBox, Fase 2 de `red/guia-infraestructura.md` | Instalar OPNsense y asignar interfaces (WAN, SERVIDORES, LAN) |
