# Portal web de demostración

Publicado el 2 de diciembre de 2026 en [citelis.cibersaludlab.site](https://citelis.cibersaludlab.site/).

El catálogo académico presenta fichas ficticias de comercio, oficinas e industria. La consulta de ejemplo se muestra en la propia página y no envía datos. El sitio indica su carácter independiente y enlaza a la página oficial para consultas reales.

La organización por categorías toma como referencia el [sitio oficial de Citelis](https://www.citelis.com.mx/) y su [catálogo de espacios comerciales](https://www.citelis.com.mx/unidad-de-negocio/life-centers/). La presentación visual, los textos y las fichas son propios.

Cloudflare Workers sirve el portal mediante Static Assets. El dominio personalizado pertenece al Worker `citelis-portal` y los registros públicos apuntan al proxy de Cloudflare. El sitio no se conecta al ERP ni al laboratorio. El código está en [portal/](portal/).

## Pruebas públicas del 2 de diciembre

| Prueba | Resultado |
|---|---|
| `http://citelis.cibersaludlab.site/` | `301` hacia la URL HTTPS |
| `https://citelis.cibersaludlab.site/` | `200`, certificado TLS aceptado por el cliente |
| `/portal.css` por HTTPS | `200`, tipo de contenido `text/css` |
| `/archivo-inexistente` por HTTPS | `404` |
| Registros DNS A y AAAA | Las respuestas de Google y Cloudflare pertenecen a rangos públicos del proxy de Cloudflare |
| Navegación | Abren la ficha de oficina y la consulta de ejemplo |
