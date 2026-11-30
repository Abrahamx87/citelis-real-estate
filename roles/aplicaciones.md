# Rol: Gerente de Aplicaciones

**Responsable:** Edgar
**Carpeta:** `apps/`

## Qué te toca
- [ ] Decidir con el equipo el ERP/ventas (por ejemplo [Odoo Community](https://www.odoo.com) o [Dolibarr](https://www.dolibarr.org)) y anotarlo en `CONTEXTO.md`
- [ ] Preparar `srv-citelis` (192.168.10.20) con: ERP/ventas, base de datos, FTP (de preferencia SFTP o FTPS) y SSH
- [ ] Endurecer el servidor: usuarios sin privilegios, SSH con llaves y sin acceso root, servicios innecesarios apagados, actualizaciones, base de datos accesible solo desde el propio servidor
- [ ] Instalar el agente Wazuh en `srv-citelis` (con Infraestructura)
- [ ] Página web de Citelis Real Estate (portal con espacios disponibles y contacto), publicada con tu hosting elegido
- [ ] Poner la página detrás de [Cloudflare](https://www.cloudflare.com) con WAF: dominio propio, DNS con proxy activado, ruleset administrado gratuito, reglas personalizadas y la regla de rate limiting
- [ ] Mandarle al CISO la lista de servicios, puertos y datos que maneja el servidor y la página
- [ ] Documentar todo en `apps/` y en `bitacora.md`

## Qué recibes de los demás
- Infraestructura: la máquina `srv-citelis` creada en la red de servidores
- CISO: controles que debes implementar en el servidor y la página

## Prompt para tu IA
Dile esto a tu IA después de que lea `CONTEXTO.md` del repo (si no puede abrirlo, pégalo):

```
Soy el Gerente de Aplicaciones del equipo del proyecto descrito en CONTEXTO.md (Citelis Real Estate, inmobiliaria). Quiero que me guíes paso a paso, con calma, para:
1) Preparar srv-citelis (Linux) con un ERP/ventas de código abierto sencillo de instalar, una base de datos, FTP seguro y SSH.
2) Endurecer ese servidor (usuarios, SSH con llaves, servicios apagados, actualizaciones, base de datos no expuesta a la red).
3) Crear una página web sencilla de Citelis Real Estate y ponerla detrás de Cloudflare con WAF (plan gratuito): dominio, DNS con proxy, ruleset administrado gratuito, reglas personalizadas y rate limiting.
4) Probar que el WAF bloquea ataques web básicos en MI propio laboratorio (por ejemplo un intento simple de SQL injection contra mi página de prueba) y mostrar el evento en Cloudflare.
5) Darme una lista de los servicios y puertos que quedan abiertos, para pasársela al CISO.

Reglas: usa solo los nombres, IPs y decisiones de CONTEXTO.md. No inventes versiones ni comandos: si no estás seguro, dímelo y dime dónde confirmarlo en la documentación oficial. Dame un paso a la vez y espera a que te confirme antes del siguiente. Explícame cada paso en lenguaje sencillo, porque tengo que poder defenderlo. Empecemos por elegir el ERP; compárame 2 o 3 opciones.
```

## Al terminar cada avance
Sube tus archivos a `apps/` y anota en `bitacora.md`.
