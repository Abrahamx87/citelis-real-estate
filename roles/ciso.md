# Rol: CISO

**Responsable:** Vane
**Carpetas:** `documento/` e `incidentes/`

## Ruta de lectura (en este orden)
1. [CONTEXTO.md](../CONTEXTO.md): datos comunes y filtrado propuesto.
2. [laboratorio/redes-y-firewall.md](../laboratorio/redes-y-firewall.md): **las 10 reglas reales y la matriz de comunicación** (base para revisar controles).
3. [laboratorio/wazuh.md](../laboratorio/wazuh.md): qué detecta el SIEM, agentes e independencia.
4. [laboratorio/acceso-y-operacion.md](../laboratorio/acceso-y-operacion.md): controles de acceso (WireGuard, llaves, sin exposición pública, retirada del acceso temporal).
5. [laboratorio/problemas-conocidos.md](../laboratorio/problemas-conocidos.md) §5: riesgos aceptados y pendientes de endurecimiento (insumo directo para tu análisis de riesgos).
6. [laboratorio/pruebas-y-evidencias.md](../laboratorio/pruebas-y-evidencias.md): evidencia citable como «control verificado» y lo que **no** cubre.
7. [apps/servicios-y-puertos.md](../apps/servicios-y-puertos.md): servicios y puertos del servidor.

Ruta completa por rol: [INDICE.md](../INDICE.md).

**Estado (2-dic):** laboratorio desplegado con las 11 pruebas de filtrado aprobadas y el ERP instalado. Tus entregables ya están en `main`: activos y riesgos en `documento/analisis-riesgos-inventario.xlsx`, [controles.md](../documento/controles.md) (estados actualizados el 2-dic con la evidencia del laboratorio), `documento/soa.xlsx` e [incidentes/plan-respuesta.md](../incidentes/plan-respuesta.md). Si los riesgos exigen cambiar una regla, díselo a Infraestructura: **no se modifican las 10 reglas sin avisar**.

## Qué te toca
- [ ] Lista de activos de Citelis Real Estate (`documento/activos.md`): contratos de arrendamiento, datos de inquilinos y clientes, cobranza y facturación, portal web, servidor ERP, correos y documentos, equipos de usuarios
- [ ] Análisis de riesgos (`documento/riesgos.md`): para cada activo, amenaza, vulnerabilidad, probabilidad, impacto y nivel de riesgo
- [ ] Selección de controles (`documento/controles.md`): para cada riesgo, el control elegido, su tipo (preventivo, detectivo, correctivo) y dónde se implementa en el laboratorio
- [ ] Revisar la tabla de filtrado de `CONTEXTO.md` contra los riesgos y pedirle ajustes a Infraestructura
- [ ] Plan de respuesta a incidentes (`incidentes/plan-respuesta.md`), alineado a las etapas vistas en clase, con al menos 3 escenarios (por ejemplo ransomware, phishing a finanzas, ataque a la página web)
- [ ] Apoyar el ensayo de ataque y defensa

## Qué recibes de los demás
- Aplicaciones: servicios, puertos y datos que maneja el servidor y la página
- Infraestructura: cómo quedó la red y qué detecta Wazuh

## Prompt para tu IA
Dile esto a tu IA después de que lea `CONTEXTO.md` del repo (si no puede abrirlo, pégalo):

```
Soy el CISO del equipo del proyecto descrito en CONTEXTO.md (Citelis Real Estate, inmobiliaria). Quiero que me ayudes con:
1) Una lista de activos de la empresa, clasificados por importancia.
2) Un análisis de riesgos en tabla (activo, amenaza, vulnerabilidad, probabilidad, impacto, nivel).
3) La selección de controles para cada riesgo, usando el marco visto en clase (por ejemplo ISO/IEC 27001, Anexo A), indicando dónde se aplica en nuestra infraestructura (firewall, Wazuh, WAF, servidor, clientes).
4) Un plan de respuesta a incidentes con las etapas vistas en clase y 3 escenarios.

Reglas: usa solo los nombres, IPs y decisiones de CONTEXTO.md. Si te falta información, pregúntame en vez de inventarla. Explícame el porqué de cada riesgo y control en lenguaje sencillo, porque tengo que poder defenderlo. Entrega en Markdown con tablas. Empecemos por la lista de activos; hazme las preguntas que necesites.
```

## Al terminar cada avance
Sube tus archivos a tu carpeta y anota en `bitacora.md`.
