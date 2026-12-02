# Problemas conocidos: síntoma → causa → solución

> ✅ **Vigente.** Todo lo que ya falló al construir el laboratorio, por qué, y cómo se arregló. Léelo **antes** de repetir un despliegue o de depurar algo: probablemente ya nos pasó.
> Volver al [resumen](README.md) · [Índice por rol](../INDICE.md)

## 1. Red y firewall

| Síntoma | Causa | Solución | Dónde importa |
|---|---|---|---|
| `pc-admin` y `pc-ventas` quedan **sin IPv4** (solo `fe80::`) después de que termina de instalarse el escritorio, aunque `netplan` es correcto y cloud-init dice `done` | Al instalar `ubuntu-desktop-minimal` entra NetworkManager y las interfaces quedan como `unmanaged`: la configuración generada al arrancar no se aplicó | `sudo netplan apply` (por la consola serie con `virsh console`, porque sin IP no hay SSH). **Persistencia comprobada** reiniciando `pc-ventas`: vuelve con sus dos direcciones | Fase D; incidente del 1-dic ~21:35 |
| Un script que «verifica» el firewall dice OK pero la LAN sigue abierta | En OPNsense 26.7 las reglas viven en el formato **MVC** (`OPNsense/Firewall/Filter/rules`); el bloque clásico `<filter>` está **vacío**, y de fábrica hay **dos reglas «Default allow LAN»** (IPv4 e IPv6) que permiten todo | Crear las reglas en MVC, **borrar** las dos por defecto y verificar en vivo con `pfctl -sr` (etiquetas UUID deterministas) | Fase C |
| OPNsense recién arrancado: no hay SSH ni interfaces asignadas | La imagen *nano* arranca con el asistente de asignación de interfaces en la consola | Automatizar la consola serie (`virsh console` con `pexpect`): importación en blanco, asignación `vtnet0/2/1/3`, login de fábrica, menú `8` (shell) | Fase C |
| Por SSH al firewall, `2>&1` o `for … do` dan «Ambiguous output redirect» | El shell de `root` es **csh**, no `sh` | Ejecutar los comandos con `ssh … sh -s` y el script por entrada estándar; en consola, `exec /bin/sh` | Fase C |
| Transferir `config.xml` por la consola se atasca o expira | Enviar el archivo línea a línea con eco satura la consola serie | Comprimir (`gzip`), codificar (base64), `stty -echo; cat > archivo`, enviar líneas ≤120 caracteres, línea vacía y `Ctrl-D`; luego decodificar y comparar SHA-256 | Fase C |
| Al salir del shell, la consola no vuelve al `login:` | Salir del shell devuelve al **menú** de OPNsense, no al login | La rutina de entrada tolera ambos estados | Fase C |
| Las pruebas de segmentación dan «bloqueado» sin haber probado nada | `ssh` devolvía 255 (fallo de transporte) y se contaba como «bloqueado» | Solo cuenta un código de comando; 255, 126 y 127 son **FAIL** ([pruebas §1](pruebas-y-evidencias.md#1-cómo-se-decide-que-una-prueba-pasa)) | Fase G |
| `TOPO` falla con «mgmt-citelis aparece 2 veces» y la topología es correcta | La prueba contaba el nombre en todo el archivo de evidencia, que incluye la fila de la red en `net-list` | Contar solo las filas de interfaz de máquina (corrección B6) | Fase G |
| Resolución de nombres muy lenta (~4 s) en el primer montaje | Unbound recursaba desde los servidores raíz y se saturaba | Reenviar al DNS de la red NAT (hoy `192.168.122.1`) | Fase C |

## 2. Scripts y automatización

| Síntoma | Causa | Solución |
|---|---|---|
| `cmd \| grep -q patrón` falla con código 141 aunque el patrón exista | Con `set -o pipefail`, `grep -q` cierra la tubería y el proceso anterior recibe SIGPIPE | Guardar la salida en una variable y usar `grep -q patrón <<<"$var"` |
| Un script leído por `bash -s` (heredoc) se corta o ejecuta cosas de menos | `ssh` (o `subprocess.run` sin `stdin=DEVNULL`) **consume** la entrada estándar del script | `ssh -n`, `</dev/null` o `stdin=subprocess.DEVNULL` |
| Elementos XML duplicados al editar `config.xml` | `raiz.find("x") or ET.SubElement(...)`: un elemento sin hijos es «falso» en Python | Comparar con `is None` |
| El editor XML del manager de Wazuh falla | El `ossec.conf` real trae **dos** bloques raíz `<ossec_config>` | Editar por texto con comprobaciones y validar cada bloque; probar con `wazuh-analysisd -t` antes de reiniciar |
| Con `ssh -J`, la identidad y `BatchMode` no se aplican a los saltos | Las opciones de línea de comandos no se propagan a los saltos intermedios | Usar un archivo `-F` con las opciones (lo genera `lib-acceso.sh`) |
| `apt` o `dpkg` fallan por bloqueo durante la instalación | cloud-init sigue instalando paquetes (los escritorios) y retiene el bloqueo | Esperar `cloud-init status --wait` (códigos 0 y 2 = terminó) antes de instalar nada |
| El comando de una consola serie se deforma (`syntax error near unexpected token`) | Comillas y paréntesis anidados atraviesan varias capas (shell local → ssh → consola → shell remoto) | Usar comandos simples en la consola; si no, enviar un archivo por entrada estándar |
| Una instalación larga se corta si cae SSH | La instalación corría atada a la sesión | Lanzarla en segundo plano **dentro de la máquina** y sondear el resultado |

## 3. Wazuh

| Síntoma | Causa | Solución |
|---|---|---|
| Riesgo de sobrescribir una instalación de Wazuh | `wazuh-install.sh -a -o` sobrescribe | Solo `-a`, y únicamente si no hay componentes instalados; si hay una instalación parcial, **abortar** |
| Contraseñas visibles en logs o en `ps` | El instalador imprime las credenciales; pasarlas por argumentos las expone | Guardar la salida en un archivo 600 dentro de `srv-wazuh`; usar `curl -K archivo` |
| Riesgo de dejar el indexer caído al cambiarle el `cluster.name` | Es un cambio de identidad que reinicia el servicio | El script comprueba que arranca con el nombre nuevo y **revierte** si no lo hace (no ocurrió en este despliegue) |
| El agente no se registra | Contraseña de registro incorrecta o IP no permitida (`allowed-ips`) | Mirar `ossec.log` en `srv-wazuh` (`Invalid password…` o rechazo por IP) |
| Un agente figura *Pending* o *Disconnected* | La máquina arrancó sin red o el servicio no está activo | `systemctl status wazuh-agent` y revisar IP/ruta antes de reinstalar |

## 4. Virtualización y servidor

| Síntoma | Causa | Solución |
|---|---|---|
| VirtualBox anidado tarda **88.96 s** en llegar a `login:` | Sin VMCS shadowing (CPU de generación Ivy Bridge) los hipervisores de escritorio pagan mucho por cada salida de L2; además se midió durante la resincronización del RAID | KVM/libvirt con `virtio`: 16.5 s ([arquitectura §3](arquitectura.md#3-por-qué-kvm-anidado-y-no-virtualbox)) |
| La consola serie de una ISO no muestra nada | El arranque no incluía `console=ttyS0` | Añadir la consola serie a los parámetros del núcleo |
| `virt-customize` (libguestfs) falla con las imágenes de Ubuntu 26.04 | No es compatible con su núcleo | Usar cloud-init (NoCloud) con una semilla |
| Con todas las máquinas arrancando a la vez los tiempos se disparan y aparecen `FAILED` | Saturación de CPU por anidamiento | Encendido **escalonado** ([acceso §4](acceso-y-operacion.md#4-encendido-apagado-y-respaldos)) |
| Tras un reinicio de `vm-citelis` no hay máquinas encendidas | Arranque automático deshabilitado a propósito | `30-redes-y-vms.sh --arrancar-escalonado` y verificar |
| El RAID del servidor tarda en terminar de resincronizar tras la entrega | Normal en un RAID-1 nuevo | Medir rendimiento de disco solo después de que termine |

## 5. Pendientes de endurecimiento (riesgo conocido)

| Tema | Detalle | Propuesta |
|---|---|---|
| SSH de `vm-citelis` escucha también en las redes internas | `ufw` inactivo en L1 | Restringirlo a la interfaz hacia L0 después de la evaluación |
| Panel de OPNsense visible desde toda la LAN | La regla *anti-lockout* lo permite | Riesgo aceptado: exige la contraseña de `root` (aleatoria). El CISO debe registrarlo |
| Tráfico `srv-citelis` ↔ `srv-wazuh` sin firewall de red | Mismo segmento | **Mitigado el 2-dic:** `ufw` activo en ambos servidores ([pruebas §5.1](pruebas-y-evidencias.md)) |
| Sin respaldo de los discos de las máquinas | Pendiente | Decidir con el operador dónde guardarlos (no en la misma laptop de trabajo) |
