# Citelis Real Estate — Pendientes y contradicciones

**Corte documental: 2 de diciembre de 2026.** El estado operativo se concilió con `01-resultados-finales-citelis.md` y con el registro de Dolibarr incluido en el ZIP. Esta lista acompaña al informe y se entrega por separado.

## Pendientes

| Prioridad | Pendiente | Evidencia necesaria |
| --- | --- | --- |
| Alta | R8. Restringir el panel de OPNsense a `pc-admin`. | Prueba positiva desde Administración y negativa desde Ventas, con regla efectiva y registro del bloqueo. |
| Alta | R1 y R11. Copiar los respaldos del ERP y los discos de las VM fuera del servidor. Cifrar los respaldos que contengan información protegida. | Copia externa y restauración verificada. La restauración de la base temporal registrada en el ZIP corresponde al respaldo local. |
| Alta | R9. Enviar registros de `fw-citelis` a Wazuh. | Evento de firewall trazable hasta el SIEM y correlación horaria. |
| Alta | R4, R5 y R13. Definir dominio y publicar el portal independiente, con WAF, limitación de tasa y MFA. | Evidencia de publicación, verificación del borde y acceso administrativo protegido. |
| Evaluación | Realizar el ensayo del equipo contrario dentro del alcance acordado con el profesor. | Registro de la ventana, eventos observados, decisiones y lecciones. |
| Política | Revisar aviso de privacidad, capacitación contra phishing y gestor común de credenciales. | Documentación aprobada y evidencia aplicable del equipo. |
| Técnica | Confirmar NTP en OPNsense y servidores, y revisar las pruebas dedicadas de alertas SSH y de vulnerabilidades. | Evidencia de sincronización y pruebas específicas de los controles parciales. |
| Técnica | Valorar un certificado de CA interna para el ERP. | Certificado confiable para los clientes del laboratorio. |
| Académica | [PENDIENTE: confirmar la fórmula del residual actual y las etapas requeridas en clase]. | Validación del profesor. Completar las hojas Plan de Seguridad e Indicadores si se solicitan. |
| Documental | Verificar la rama de los entregables del CISO y sincronizar las descripciones de arquitectura, servicios, cronograma y controles. | Una referencia editorial vigente. El ZIP no permite comprobar el estado de ramas o commits. |

## Contradicciones entre las fuentes

| ID | Diferencia | Criterio aplicado en el informe |
| --- | --- | --- |
| C01 | La Figura 1 del ZIP era una copia anterior del diagrama (`em0/em1/em2`, FTP). | **Resuelto el 2-dic:** se sustituyó por el diagrama actualizado (`vtnet0/vtnet1/vtnet2`, SFTP, `ufw` por equipo) en el `.docx`, el `.pdf`, el `.tex` y el `.md`. |
| C02 | El inventario y secciones del borrador sitúan el laboratorio y las copias en la laptop, o presentan la reconstrucción como pendiente. | El servidor dedicado y KVM son el entorno final. Se acredita respaldo local del ERP y se mantiene la copia externa como pendiente. |
| C03 | El borrador documenta una variante previa de tres segmentos de negocio y reglas distintas en materiales anteriores. | Se usan los dos segmentos de negocio y las diez reglas del corte final. La red de gestión tiene un propósito separado. |
| C04 | El inventario y el documento de puertos del 1 de diciembre dejan el ERP o SFTP por definir, y el borrador llega a indicar que la BD aún no existe. | Los resultados del 2 de diciembre y el registro de Dolibarr acreditan ERP, MariaDB, SFTP, autenticación y restauración. |
| C05 | Apache y `ufw` permiten HTTP 80 en el host, mientras la prueba desde Ventas obtiene timeout. | Son capas distintas. Apache redirige localmente y OPNsense solo permite 443 de la LAN hacia el ERP. |
| C06 | Algunas notas presentan la administración del panel como restringida a `pc-admin`. La prueba manual de `pc-ventas` obtuvo respuesta. | R8 permanece abierto. Se diferencia el alcance del panel de un inicio de sesión. |
| C07 | La numeración P01–P11 se presenta como «11 pruebas de filtrado». El detalle de P11 verifica el inventario de Wazuh y equivale a V1. | Se conserva el ID P11/V1 y se distingue de P01–P10. El resumen incluye las verificaciones SIEM documentadas. |
| C08 | El catálogo indica «implementado» para la separación del portal, y SoA A.5.23 habla de publicación. Los resultados finales registran falta de dominio y portal. | Se reporta el conteo nominal 13/6/7 con su salvedad y el conteo estricto 12/6/8. El portal, WAF y limitación de tasa quedan pendientes. |
| C09 | A.6.7 en la SoA se justifica con «no hay VPN». El entorno final usa WireGuard para administrar la VM. | Se conserva la categoría registrada en el conteo y se pide revisar la justificación por alcance. |
| C10 | El borrador ubica los entregables del CISO tanto en `main` como en una rama pendiente de fusionar. | Se usan los archivos disponibles en el ZIP y el estado de la rama queda por confirmar. |
| C11 | En `controles.md`, R12 figura como implementado por la regla de manejo de secretos. El borrador lo clasifica como parcial porque falta el gestor común. | Se usa la clasificación parcial al 2 de diciembre. |
| C12 | La fórmula de residual actual usa la eficacia como impacto. En R11 y R13 el residual objetivo supera al actual. | Se reproducen los valores del Excel y se evita tratarlos como cambios medidos. Se prioriza con riesgo inherente, residual objetivo y evidencia. |
| C13 | Los borradores citan 24.04 para los servidores y 4 GB para Wazuh en referencias previas. | El inventario final usa Ubuntu Server 26.04.1 y 8 GB para `srv-wazuh`. |
| C14 | R7 todavía describe `ufw` como una medida por aplicar en pasajes anteriores. | La verificación del 2 de diciembre registra `ufw` activo en los cuatro equipos y bloqueo lateral desde Ventas. |

