# Rol: CISO

**Responsable:** Vane
**Carpetas:** `documento/` e `incidentes/`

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
