# Rol: CEO

**Responsable:** Moy
**Carpetas:** `documento/` (organigrama) y `red/` (diagrama final)

## Ruta de lectura (en este orden)
1. [CONTEXTO.md](../CONTEXTO.md): datos comunes.
2. [laboratorio/README.md](../laboratorio/README.md): qué hay construido y qué falta (5 min).
3. [laboratorio/arquitectura.md](../laboratorio/arquitectura.md): capas y decisiones, para presentar el proyecto.
4. [laboratorio/redes-y-firewall.md](../laboratorio/redes-y-firewall.md) §1–2: nombres, redes e IPs para **actualizar el diagrama final** (el actual aún usa `em0/em1/em2` y no muestra la red de gestión).
5. [laboratorio/pruebas-y-evidencias.md](../laboratorio/pruebas-y-evidencias.md): resultados para integrar al documento.
6. [bitacora.md](../bitacora.md): últimas filas.

Ruta completa por rol y preguntas de defensa: [INDICE.md](../INDICE.md) y [laboratorio/recursos.md §6](../laboratorio/recursos.md#6-preguntas-probables-de-la-defensa-por-rol).

**Estado del laboratorio (1-dic, noche):** desplegado y probado. Tu pendiente principal es el **diagrama final** con los nombres de Scaleway y la **integración** del documento y del plan de incidentes.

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
