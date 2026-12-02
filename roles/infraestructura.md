# Rol: Gerente de Infraestructura

**Responsable:** Abraham
**Carpetas:** `laboratorio/` (documentación vigente) y `red/` (diagrama, reglas e historial)

## Ruta de lectura (en este orden)
1. [CONTEXTO.md](../CONTEXTO.md): datos comunes.
2. [laboratorio/README.md](../laboratorio/README.md) y [arquitectura.md](../laboratorio/arquitectura.md): capas L0/L1/L2, recursos y decisiones.
3. [laboratorio/redes-y-firewall.md](../laboratorio/redes-y-firewall.md): redes, MACs, alias, las 10 reglas y la matriz.
4. [laboratorio/wazuh.md](../laboratorio/wazuh.md): instalación, independencia y agentes.
5. [laboratorio/acceso-y-operacion.md](../laboratorio/acceso-y-operacion.md): acceso, secretos, encendido escalonado y qué no tocar.
6. [laboratorio/despliegue-paso-a-paso.md](../laboratorio/despliegue-paso-a-paso.md): scripts, orden y criterios de salida.
7. [laboratorio/pruebas-y-evidencias.md](../laboratorio/pruebas-y-evidencias.md) y [problemas-conocidos.md](../laboratorio/problemas-conocidos.md).
8. [laboratorio/recursos.md](../laboratorio/recursos.md): versiones, SHA-256, enlaces oficiales y preguntas de defensa.

Ruta completa por rol: [INDICE.md](../INDICE.md).

## Estado actual (1-dic, noche)
La infraestructura **está desplegada y probada** en Scaleway: cinco invitados con KVM/libvirt, `fw-citelis` con las 10 reglas, Wazuh 4.14.11 con 3 agentes *Active*, acceso de instalación retirado, y las 11 pruebas de filtrado más V1/V4/V5/V6/V8 en `OK`. **Pendiente tuyo:** V2/V3/V4 (comparación)/V7/V9 con el operador, decidir el respaldo de los discos, definir `ufw` de los servidores con Aplicaciones y el CISO, y preparar el ensayo de ataque. Los pasos de abajo describen el **primer montaje en laptop con VirtualBox** y se conservan como historial.

## Guía del primer montaje (histórica, VirtualBox en laptop)
Todo el detalle del primer montaje está en [red/guia-infraestructura.md](../red/guia-infraestructura.md). Esta lista es solo el resumen. Para el laboratorio vigente usa la carpeta [laboratorio/](../laboratorio/README.md).

## Qué te toca
- [ ] Preparar la computadora anfitriona con [VirtualBox](https://www.virtualbox.org) (con el CEO)
- [ ] Crear las dos redes internas (`red-servidores` y `red-lan`) y la salida NAT
- [ ] Instalar y configurar `fw-citelis` con [OPNsense](https://opnsense.org): tres interfaces (WAN, servidores, LAN) con las IPs de `CONTEXTO.md`
- [ ] Reglas de filtrado entre segmentos según la tabla de `CONTEXTO.md` (`red/filtrado.md`)
- [ ] Instalar Wazuh en `srv-wazuh` con el asistente de instalación (guía oficial: [documentation.wazuh.com](https://documentation.wazuh.com))
- [ ] Instalar el agente Wazuh en `pc-admin` y `pc-ventas` (y apoyar a Aplicaciones con `srv-citelis`)
- [ ] Mandarle al CEO el borrador del diagrama de red y la lista de equipos
- [ ] Documentar los pasos y comandos en `red/` y en `bitacora.md`

## Qué recibes de los demás
- CISO: riesgos y controles que obligan a cambiar el filtrado
- Aplicaciones: puertos que necesita el servidor de la empresa

## Notas
- El laboratorio completo corre en una sola computadora anfitriona (ver `CONTEXTO.md`).
- Wazuh en una instalación pequeña pide unos 4 vCPU, 8 GB de RAM y 50 GB de disco. Revisa los requisitos actuales en su documentación antes de crear la máquina.

## Prompt para tu IA
Dile esto a tu IA después de que lea `CONTEXTO.md` del repo (si no puede abrirlo, pégalo):

```
Soy el Gerente de Infraestructura del equipo del proyecto descrito en CONTEXTO.md (Citelis Real Estate). Quiero que me guíes paso a paso, con calma, para:
1) Crear en VirtualBox las redes internas red-servidores y red-lan, más una salida NAT.
2) Instalar y configurar fw-citelis con OPNsense, con las IPs y las reglas de la tabla de filtrado de CONTEXTO.md.
3) Instalar Wazuh (all-in-one con el asistente de instalación) en srv-wazuh y conectar agentes desde pc-admin, pc-ventas y srv-citelis.
4) Probar que el filtrado funciona (qué debe pasar y qué debe bloquearse) con comandos de prueba.
5) Preparar un borrador de diagrama de red que pueda pasar a diagrams.net.

Reglas: usa solo los nombres, IPs y decisiones de CONTEXTO.md. No inventes versiones ni comandos: si no estás seguro, dímelo y dime dónde confirmarlo en la documentación oficial. Dame un paso a la vez y espera a que te confirme antes del siguiente. Explícame cada paso en lenguaje sencillo, porque tengo que poder defenderlo. Empecemos por las redes en VirtualBox.
```

## Al terminar cada avance
Sube tus archivos a `red/` y anota en `bitacora.md`.
