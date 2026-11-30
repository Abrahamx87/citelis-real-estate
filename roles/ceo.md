# Rol: CEO

**Responsable:** Moy
**Carpetas:** `documento/` (organigrama) y `red/` (diagrama final)

## Qué te toca
- [ ] Reunión de arranque: llenar nombres, dominio y fecha de evaluación en `CONTEXTO.md`
- [ ] Definir quién es la computadora anfitriona del laboratorio
- [ ] Organigrama de Citelis Real Estate (`documento/organigrama.md` y una imagen)
- [ ] Revisar semanalmente que todos usen los datos de `CONTEXTO.md`
- [ ] Recibir el borrador de red de Infraestructura y hacer el diagrama final en [diagrams.net](https://app.diagrams.net) (`red/diagrama-red.drawio` y `.png`)
- [ ] Integrar el documento final (organigrama + activos + riesgos + controles) y el plan de incidentes
- [ ] Organizar el ensayo de ataque antes de la evaluación
- [ ] Entregar

## Qué recibes de los demás
- Infraestructura: borrador del diagrama y lista de equipos
- CISO: activos, riesgos, controles y plan de incidentes
- Aplicaciones: servicios que corren en el servidor y datos de la página

## Prompt para tu IA
Dile esto a tu IA después de que lea `CONTEXTO.md` del repo (si no puede abrirlo, pégalo):

```
Soy el CEO del equipo del proyecto descrito en CONTEXTO.md (Citelis Real Estate). Quiero que me ayudes con:
1) Un organigrama realista para una empresa inmobiliaria de ese tamaño (direcciones de arrendamientos, administración de propiedades, finanzas, ventas, TI, etc.), en una tabla y en una lista jerárquica que pueda pasar a diagrams.net.
2) Un plan de coordinación semanal del equipo y una lista para revisar que las entregas estén completas.
3) Ayudarme a unir el diagrama de red final con lo que me manden mis compañeros.

Reglas: usa solo los nombres, IPs y decisiones de CONTEXTO.md. Si te falta información, pregúntame en vez de inventarla. Explícame lo que hagas en lenguaje sencillo, porque tengo que poder defenderlo. Entrega todo en Markdown. Empecemos por el organigrama.
```

## Al terminar cada avance
Sube tus archivos a tu carpeta y anota en `bitacora.md`.
