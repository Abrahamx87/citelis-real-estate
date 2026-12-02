# Laboratorio de Citelis Real Estate: cómo funciona

> ✅ **Vigente.** Describe el laboratorio que corre hoy en el servidor Scaleway (KVM/libvirt). El montaje anterior en la laptop (VirtualBox) quedó como 🕓 histórico en `red/`.
> Estado verificado el 2026-12-01, noche (hora de Morelia). Para elegir tu ruta de lectura por rol: [INDICE.md](../INDICE.md).

## 1. Qué hay, en una imagen

```
Internet
   │  (solo SSH por llave y WireGuard UDP/51820; nada más está expuesto)
┌──┴──────────────────────────────────────────────────────────────────────────┐
│ L0  Servidor físico Scaleway Elastic Metal (Ubuntu 24.04, KVM + nftables)    │
│     Lo opera solo el operador de infraestructura. Aplica el filtrado perimetral.     │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │ L1  vm-citelis  10.10.1.2/30 · 48 GiB · 10 vCPU · 300 GiB · KVM anidado │  │
│  │                                                                       │  │
│  │   NAT libvirt 192.168.122.0/24 ── WAN                                 │  │
│  │              │                                                        │  │
│  │        ┌─────┴─────┐  fw-citelis (OPNsense 26.7)                      │  │
│  │        │ vtnet0 WAN│                                                  │  │
│  │        ├───────────┤                                                  │  │
│  │        │ vtnet1 .1 ├── red-servidores 192.168.10.0/24                 │  │
│  │        │           │      ├─ srv-wazuh   192.168.10.10 (Wazuh 4.14.11)│  │
│  │        │           │      └─ srv-citelis 192.168.10.20 (ERP, SSH)     │  │
│  │        │ vtnet2 .1 ├── red-lan 192.168.20.0/24                        │  │
│  │        └───────────┘      ├─ pc-admin  192.168.20.10 ─┐               │  │
│  │                           └─ pc-ventas 192.168.20.11  │ NIC2          │  │
│  │   mgmt-citelis 192.168.57.0/24 (solo L1 y pc-admin) ──┘ 192.168.57.10 │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────┘
```

Los **dos segmentos** que pide el profesor son `red-servidores` y `red-lan`. Todo el tráfico entre ellos y hacia Internet pasa por `fw-citelis`, que bloquea por defecto. La red `mgmt-citelis` existe solo para administrar el laboratorio desde `vm-citelis` y toca únicamente la segunda tarjeta de `pc-admin`.

## 2. Estado de los componentes

| Componente | Estado (1-dic, noche) | Evidencia |
|---|---|---|
| Host físico y aislamiento de red | ✅ Operativo | [pruebas §4](pruebas-y-evidencias.md#4-verificaciones-de-aislamiento) |
| KVM/libvirt anidado en `vm-citelis` | ✅ Aprobado: Alpine arranca en 16.5 s (mediana), límite < 45 s | [arquitectura §3](arquitectura.md#3-por-qué-kvm-anidado-y-no-virtualbox) |
| `fw-citelis` (OPNsense 26.7) con las 10 reglas | ✅ Aplicadas, verificadas en vivo (25 comprobaciones) y confirmadas por las pruebas P01–P11 | [redes §3](redes-y-firewall.md#3-firewall-fw-citelis) |
| `srv-wazuh` (Wazuh 4.14.11 todo-en-uno) | ✅ Instalado e independiente | [wazuh](wazuh.md) |
| Agentes `srv-citelis`, `pc-ventas`, `pc-admin` | ✅ Los tres *Active* | [pruebas P11/V1](pruebas-y-evidencias.md) |
| Acceso de aprovisionamiento retirado | ✅ Verificado (NIC, red, semillas, IPs) | [acceso §2](acceso-y-operacion.md#2-fases-aprovisionamiento-y-operación) |
| 11 pruebas de filtrado + V1/V4/V5/V6/V8 | ✅ **Todas aprobadas** (2026-12-01 21:53 CST) | [pruebas §5](pruebas-y-evidencias.md#5-resultado-del-1-de-diciembre-de-2026) |
| ERP Dolibarr en `srv-citelis` | ✅ Dolibarr 24.0.2 por HTTPS, MariaDB local, SFTP, Fail2ban, `ufw` y respaldos (2-dic) | [apps/erp-desplegado.md](../apps/erp-desplegado.md) |
| `ufw` en los 4 equipos | ✅ Entrada denegada por defecto, solo los puertos del diagrama (2-dic); las 11 pruebas se repitieron después y pasaron | [pruebas-y-evidencias.md](pruebas-y-evidencias.md) §5.1 |
| Portal web con WAF (Cloudflare) | ⏳ Pendiente (fuera del servidor) | [apps/waf-cloudflare.md](../apps/waf-cloudflare.md) |

## 3. Orden de lectura sugerido

| # | Documento | Responde a… |
|---:|---|---|
| 1 | [arquitectura.md](arquitectura.md) | ¿Qué capas hay, cuántos recursos, y por qué se decidió así? |
| 2 | [redes-y-firewall.md](redes-y-firewall.md) | ¿Qué IPs, redes y reglas existen? ¿Qué puede hablar con qué? |
| 3 | [wazuh.md](wazuh.md) | ¿Cómo se monitorea? ¿Por qué el SIEM es independiente? |
| 4 | [acceso-y-operacion.md](acceso-y-operacion.md) | ¿Cómo se entra, se enciende y se apaga? ¿Dónde viven los secretos? |
| 5 | [despliegue-paso-a-paso.md](despliegue-paso-a-paso.md) | ¿Qué script se corre, en qué orden y cómo se sabe que salió bien? |
| 6 | [pruebas-y-evidencias.md](pruebas-y-evidencias.md) | ¿Qué se probó, con qué resultado y dónde está la evidencia? |
| 7 | [problemas-conocidos.md](problemas-conocidos.md) | Algo falla: ¿qué ya nos pasó y cómo se arregló? |
| 8 | [recursos.md](recursos.md) | Versiones, imágenes con SHA-256, enlaces oficiales y glosario |

## 4. Reglas que nunca se rompen

1. **Cero secretos en el repositorio** (es público): ni contraseñas, ni llaves, ni perfiles de VPN, ni la IP pública del servidor. Los secretos viven en archivos de permisos 600 dentro de `vm-citelis`.
2. **Ningún dashboard, base de datos ni consola se expone a Internet.** Se llega por WireGuard y túneles SSH.
3. **L0 (servidor físico) solo lo toca el operador de infraestructura.** Los demás roles trabajan en `vm-citelis` y sus invitados.
4. **Wazuh de Citelis** lista únicamente sus agentes autorizados ([wazuh.md §3](wazuh.md#3-identidad-y-aislamiento-de-wazuh)).
5. **Las 10 reglas del firewall no se modifican** sin actualizar [CONTEXTO.md](../CONTEXTO.md) y avisar al CISO.
6. El servidor factura por hora hasta que el operador lo elimina manualmente; apagarlo **no** detiene el cobro.

## Pendientes del proyecto

| Pendiente | Responsable | Dónde se documenta |
|---|---|---|
| Portal web y Cloudflare WAF (dominio, proxy, reglas, rate limiting) | Edgar (Aplicaciones) | [apps/waf-cloudflare.md](../apps/waf-cloudflare.md) |
| Revisión final del diagrama de red (ya corregido el 2-dic: interfaces `vtnet`, servicios reales de `srv-citelis`) | Moy (CEO) | `red/diagrama-red.drawio` y `.png` |
| Integración y entrega del documento final | Moy (CEO) | [roles/ceo.md](../roles/ceo.md) |
| Ensayo de ataque y defensa (equipo contrario) | Todos | [bitacora.md](../bitacora.md) |
| Pruebas V3, V7 y V9 (hechas el 2-dic; el operador solo debe conservar la evidencia) | Abraham (Infraestructura) | [pruebas §4](pruebas-y-evidencias.md#4-verificaciones-de-aislamiento) |
| Respaldo de la configuración del firewall y de las VMs fuera de la laptop | Abraham (Infraestructura) | [acceso §4](acceso-y-operacion.md#4-encendido-apagado-y-respaldos) |

## Desviaciones declaradas respecto del diseño original

Se listan para que nadie las descubra por sorpresa en la defensa:

- El CN de la autoridad certificadora de Wazuh **no** es «Citelis Lab CA»: el instalador crea la CA con su nombre por defecto. La independencia se demuestra por huellas distintas, no por el nombre ([wazuh.md §3](wazuh.md#3-identidad-y-aislamiento-de-wazuh)).
- Los escritorios de `pc-admin` y `pc-ventas` parten de la imagen cloud de Ubuntu 24.04 más `ubuntu-desktop-minimal`, no de la ISO de Ubuntu Desktop.
- `fw-citelis` usa la imagen *nano* de OPNsense 26.7 y se configura por consola serie (la imagen no trae SSH ni interfaces asignadas al arrancar).
