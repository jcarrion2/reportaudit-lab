# Laboratorio 1 — Bitácora de auditoría de la cadena de suministro

- **Autor/a:** Javier Carrión García
- **Repositorio:** https://github.com/jcarrion2/reportaudit-lab
- **Sistema operativo y versión de Python usados:** Ubuntu 24.04 (WSL2), Python 3.12.3.

> Completa cada sección en el momento en que la guía te lo pide, no al final.
> Una bitácora escrita "de memoria" al terminar no sirve como evidencia.

---

## Parte B — Auditoría manual (antes de usar ninguna herramienta)

| # | Función | Línea | Qué sospechas | Dato de entrada (*source*) | Destino peligroso (*sink*) |
|---|---|---|---|---|---|
| 1 | buscar_reportes_cliente | 41-42 | Inyección SQL | Parámetro cliente de la URL | cursor.execute(query) |
| 2 | convertir_a_pdf | 50-51 | Inyección de comandos | Parámetro archivo de la URL | os.system(comando) |
| 3 | cargar_configuracion | 33 | Deserialización YAML insegura | Contenido del archivo YAML | yaml.load con Loader |
| 4 | hash_password_legacy | 57 | Hash MD5 sin salt | Contraseña recibida | hashlib.md5 |
| 5 | Constantes de credenciales | 21-22 | Secretos escritos en el código | Credenciales incrustadas | Código e historial Git |

**Impacto en el negocio:** para cada sospecha, explica en una frase qué
consecuencia tendría para ReportAudit y sus clientes si fuera real (qué datos,
qué sistema o qué credencial quedarían expuestos).

- H1: Un usuario podría acceder a reportes confidenciales de otros clientes.
- H2: Se podrían ejecutar órdenes no autorizadas en el servidor.
- H3: Un archivo YAML manipulado podría provocar ejecución de código si alguien consigue modificarlo.
- H4: Las contraseñas podrían recuperarse mediante ataques de diccionario.
- H5/H6: Las credenciales expuestas podrían permitir el uso no autorizado de servicios externos.

**Prueba realizada el 29/11/2026:**

La consulta del cliente acme_corp devuelve correctamente dos reportes. Sin embargo, al consultar o'brien_ltd aparece un error HTTP 500 y SQLite muestra un error de sintaxis en la línea 42. Esto sucede porque el nombre se concatena directamente con la consulta SQL.


---

## Matriz de detección (se completa a lo largo del laboratorio)

Marca ✓ (lo detectó, anota la regla) o ✗ (no lo detectó) en cada columna cuando
llegues a la parte correspondiente.

| Hallazgo | Manual (B) | SonarQube for IDE sin conexión (D) | SonarQube for IDE en Connected Mode (E) | SonarQube Cloud (F) | CodeQL (F) | Semgrep (G) | Trivy (K) |
|---|---|---|---|---|---|---|---|
| H1 Inyección SQL en `buscar_reportes_cliente` | ✓ | ✗ | ✓ SQL Injection | ✓ SQL Injection | ✓ py/sql-injection | ✗ | n/a |
| H2 Inyección de comandos en `convertir_a_pdf` | ✓ | ✗ | ✓ Command Injection | ✓ Command Injection | ✓ py/command-line-injection | ✗ | n/a |
| H3 Deserialización YAML insegura en `cargar_configuracion` | ✓ | ✗ | ✗ | ✗ | ✗ | ✓ avoid-pyyaml-load | n/a |
| H4 Hash MD5 en `hash_password_legacy` | ✓ | ✓ S4790 | ✓ S4790 | ✓ S4790 | ✓ py/weak-sensitive-data-hashing | ✓ insecure-hash-algorithm-md5 / md5-used-as-password | n/a |
| H5 Clave de API escrita en el código | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| H6 Contraseña SMTP escrita en el código | ✓ | ✓ S2068 | ✓ S2068 | ✓ SMTP password / S2068 | ✗ | ✗ | ✗ |


**Configuración de SonarQube Cloud (Parte F):**

- Organization Key: `jcarrion2`.
- Project Key: `jcarrion2_reportaudit-lab`.
- Análisis automático desactivado.
- SONAR_TOKEN configurado en Actions y Dependabot.
- VS Code vinculado mediante Connected Mode.
- El análisis sin conexión detectó dos problemas.
- Connected Mode detectó cuatro, incorporando la inyección SQL y la inyección de comandos.

**Conclusión de la matriz** (Parte K): ¿alguna herramienta lo detectó todo? ¿Qué
te dice eso sobre depender de una sola herramienta?

Ninguna herramienta detectó todos los hallazgos. CodeQL y SonarQube
detectaron las inyecciones, mientras que Semgrep identificó la
deserialización YAML insegura y el uso de MD5. Gitleaks permitió
localizar las credenciales en el historial. Por ello, es necesario
combinar herramientas y realizar una revisión manual.

---

## Parte J — SBOM: el iceberg medido

| Dato | Valor |
|---|---|
| Dependencias directas (`requirements.in`) | 2: Flask y PyYAML |
| Componentes Python en el SBOM | 9: 2 directos y 7 transitivos |
| Otros componentes que aparezcan en el SBOM (si los hay) y de dónde salen | 4 acciones de GitHub y 2 entradas de archivos |
| Formato y versión de especificación del SBOM (`bomFormat`, `specVersion`) | CycloneDX 1.7 |

---

## Parte J — Triage de vulnerabilidades de dependencias (Grype)

| Paquete | Versión | ¿Directa o transitiva? (usa `# via`) | CVE / GHSA | Severidad | Corregida en | ¿Explotable en ReportAudit? ¿Por qué? | Decisión |
|---|---|---|---|---|---|---|---|
| werkzeug | 3.0.1 | Transitiva | CVE-2024-34069 | High | 3.0.3 | No en la ejecucion local: debug=False. | Actualizar |
| werkzeug | 3.0.1 | Transitiva | CVE-2024-49767 | Medium | 3.0.6 | No se observa procesamiento de formularios con archivos. | Actualizar |
| werkzeug | 3.0.1 | Transitiva | CVE-2024-49766 | Medium | 3.0.6 | Afecta a Windows; se ejecuta en Ubuntu WSL. | Actualizar |
| jinja2 | 3.1.2 | Transitiva | CVE-2024-22195 | Medium | 3.1.3 | No se utiliza el filtro xmlattr. | Actualizar |
| jinja2 | 3.1.2 | Transitiva | CVE-2024-34064 | Medium | 3.1.4 | No se renderizan plantillas con xmlattr. | Actualizar |
| werkzeug | 3.0.1 | Transitiva | CVE-2025-66221 | Medium | 3.1.4 | Afecta a nombres especiales de Windows. | Actualizar |
| werkzeug | 3.0.1 | Transitiva | CVE-2026-27199 | Medium | 3.1.6 | Afecta a nombres especiales de Windows. | Actualizar |
| jinja2 | 3.1.2 | Transitiva | CVE-2024-56326 | Medium | 3.1.5 | No se utiliza el sandbox de Jinja2. | Actualizar |
| werkzeug | 3.0.1 | Transitiva | CVE-2026-21860 | Medium | 3.1.5 | Afecta a nombres especiales de Windows. | Actualizar |
| jinja2 | 3.1.2 | Transitiva | CVE-2025-27516 | Medium | 3.1.6 | No se utiliza el sandbox ni el filtro attr. | Actualizar |
| werkzeug | 3.0.1 | Transitiva | CVE-2026-102598 | Medium | 3.1.9 | Afecta a nombres especiales de Windows. | Actualizar |
| jinja2 | 3.1.2 | Transitiva | CVE-2024-56201 | Medium | 3.1.5 | No se procesan plantillas en el sandbox. | Actualizar |
| flask | 3.0.0 | Directa | CVE-2026-27205 | Low | 3.1.3 | No se observa uso de sesiones Flask. | Actualizar |

**Comparación con Dependabot** (Parte H): ¿las alertas coinciden con Grype? Explica
cualquier diferencia.

Grype y Dependabot coincidieron en las 13 vulnerabilidades iniciales
de Flask, Werkzeug y Jinja2. Después de actualizar las dependencias
mediante el PR #21, ambos mostraron cero vulnerabilidades abiertas
o detectadas, respectivamente.

**Documento VEX:** copia `plantillas/reportaudit.openvex.json` a
`docs/evidencias/`, rellénalo, enlázalo aquí y resume en una frase la
justificación.

Documento VEX: [reportaudit.openvex.json](evidencias/reportaudit.openvex.json).

El CVE-2024-34069 de Werkzeug se considera no explotable en el
modo de ejecución local analizado porque el depurador está desactivado
mediante debug=False. A pesar de ello, se actualizó la dependencia.

---

## Parte L y M — Antes y después

| Medida | Antes | Después |
|---|---|---|
| Hallazgos de Semgrep en `app/` | 3 | 0 (Passed) |
| Alertas abiertas de CodeQL (Security → Code scanning) | 4 | 0 |
| Vulnerabilidades en SonarQube Cloud (rama main) | 6 | 0 abiertas; 1 riesgo CSRF aceptado |
| Security Hotspots por revisar en SonarQube Cloud | 0 | 0 |
| Vulnerabilidades de Grype sobre el SBOM | 13 | 0 |
| Alertas abiertas de Dependabot | 13 | 0 |

---

## Preguntas de comprobación (Sección 7 de la guía)

1. Windows aloja VS Code y el navegador. Ubuntu WSL2 aloja el repositorio, Python, Git y las herramientas locales. GitHub aloja el repositorio remoto, Issues, PR y pipeline. Ubuntu proporciona un entorno Linux similar al de CI.
2. Flask es una dependencia directa declarada en requirements.in. Werkzeug es transitiva porque Flask la necesita, como indica # via flask en requirements.txt. Ambas aparecen en el SBOM.
3. Un source es una entrada de datos potencialmente no fiable y un sink es una operacion sensible. request.args.get recibe el cliente en servicio.py y cursor.execute ejecuta la consulta en reporte_auditoria.py.
4. La comilla de O'Brien rompia la cadena SQL construida mediante concatenacion. Esto mostraba que la entrada podia alterar la sintaxis de la consulta. La parametrizacion separa instrucciones y datos.
5. Semgrep analiza el codigo antes del commit y permite evitar que lleguen ciertos fallos al repositorio. No basta porque un hook local puede omitirse y no detecta todos los problemas. El pipeline remoto complementa este control.
6. Cada herramienta utiliza reglas y tecnicas diferentes. CodeQL y SonarQube detectaron flujos de inyeccion; Semgrep detecto problemas como MD5; Grype y Trivy analizaron dependencias. Ninguna herramienta cubre por si sola toda la auditoria.
7. El PR 20 modifico el codigo y cerro las cuatro alertas de CodeQL. El PR 21 de Dependabot actualizo las dependencias y cerro sus trece alertas. Son categorias de problemas distintas.
8. Eliminar una credencial del codigo actual no la elimina del historial. Hay que revocarla, rotarla y almacenar la nueva fuera del repositorio. Las credenciales del laboratorio deben tratarse como comprometidas.
9. VEX documenta una decision de explotabilidad con evidencia. Nuestro VEX justifica que CVE-2024-34069 no es explotable en el modo local con debug=False. Aun asi se actualizo Werkzeug.
10. El instalador compara el SHA-256 calculado con el publicado y fija versiones. Esto verifica la integridad, pero no garantiza que el origen sea fiable: si una publicacion oficial esta comprometida, su checksum tambien puede corresponder a un binario malicioso.
11. El codigo actual usa variables de entorno, pero Git conserva las credenciales antiguas en el commit de importacion. La revocacion y rotacion son las medidas que eliminan el riesgo real. La baseline registra los hallazgos conocidos, pero no sustituye la rotacion.
12. No se exigio pip-audit inicialmente porque el proyecto heredado tenia dependencias vulnerables. Primero se identificaron y corrigieron los problemas y despues se activo el check obligatorio. El ratchet consiste en elevar progresivamente el nivel de seguridad e impedir volver a una situacion peor.

13. Dependabot detecta vulnerabilidades en las dependencias y propone actualizaciones. pip-audit comprueba las dependencias durante el pipeline y, al ser obligatorio, impide fusionar un PR que no supere la auditoria.

14. La atestacion verifica la integridad del artefacto y su procedencia, vinculandolo con el repositorio y el workflow de publicacion. No demuestra que el codigo carezca de vulnerabilidades. SHA256SUMS permite comprobar la integridad, pero por si solo no autentica el origen.

15. El canal privado permite comunicar una vulnerabilidad sin exponerla publicamente antes de corregirla. SECURITY.md establece el contacto, las versiones soportadas y los compromisos de respuesta y divulgacion coordinada.

16. Maintained obtiene un cero porque ReportAudit tiene menos de 90 dias. No demuestra por si solo que exista una vulnerabilidad. Las metricas deben interpretarse teniendo en cuenta el contexto y la antiguedad del proyecto.

17. El expediente convierte requisitos teoricos del CRA en evidencias verificables: SBOM, analisis SAST y SCA, PR revisados, politica de seguridad y release firmada. Todavia faltan la evaluacion de riesgos documentada, la documentacion tecnica completa, la declaracion UE de conformidad y el marcado CE.

## Backlog del laboratorio (Issues)

| Issue | Titulo | PR o evidencia de cierre |
|---|---|---|
| #1 | Adopt an international pull request template | PR #14 |
| #2 | Run SAST (SonarQube Cloud and CodeQL) on every pull request | PR #15 |
| #3 | Block insecure commits with a Semgrep pre-commit hook | PR #16 |
| #4 | Enable Dependabot alerts and security updates | PR #17 y primera alerta analizada |
| #5 | Remediate the findings of the security audit | PR #20 |
| #6 | Upgrade the vulnerable dependencies | PR #21 |
| #7 | Publish the audit log and the before/after evidence | PR #22 |
| #8 | Detect ReportAudit credentials in the whole Git history | PR #23 |
| #9 | Make SCA and secret scanning required checks on main | PR #24, PR #26 y prueba #25 |
| #10 | Publish a security policy and a private vulnerability reporting channel | PR #27 y simulacro privado |
| #11 | Release v1.0.0 with an SBOM and signed provenance | PR #29 y Release v1.0.0 verificada |
| #12 | Measure supply-chain maturity with OpenSSF Scorecard | PR #30 y Scorecard 7/10 |
| #13 | Build the CRA evidence index | PR final del expediente CRA |


## Parte G - Resultados iniciales del pipeline SAST

- PR #14 y PR #15 fusionados.
- Issues #1 y #2 cerrados.
- SonarQube Cloud y CodeQL configurados como checks obligatorios.
- Pipeline ejecutado correctamente sobre main.
- SonarQube Cloud: 6 alertas de seguridad, calificacion E.
- Fiabilidad y mantenibilidad: A.
- Quality Gate: Passed.
- Cobertura: 0%.
- Duplicacion: 0%.
- CodeQL: 4 alertas, una critica y tres altas.
- Hallazgo adicional de CodeQL: registro de informacion sensible en linea 62.
- Hallazgo adicional de SonarQube: proteccion CSRF desactivada en servicio.py, linea 25.
- SonarQube genera dos alertas sobre la misma credencial SMTP.
- Ninguna de las dos herramientas detecta todos los hallazgos manuales.
- Un pipeline en verde no significa que el codigo heredado este libre de vulnerabilidades.

## Parte H - Semgrep

- Analisis inicial: 188 reglas, 3 archivos y 3 hallazgos bloqueantes.
- Detecta deserializacion YAML insegura y dos reglas relacionadas con MD5.
- Commit de prueba bloqueado correctamente.
- Codigo original restaurado.
- Configuracion incorporada mediante PR #16.

## Resultados del analisis SCA inicial

- Grype: 13 vulnerabilidades, 1 alta, 11 medias y 1 baja.
- Werkzeug: 7 vulnerabilidades.
- Jinja2: 5 vulnerabilidades.
- Flask: 1 vulnerabilidad.
- Todas tienen una version corregida disponible.
- Werkzeug y Jinja2 son dependencias transitivas de Flask.
- El servicio devuelve JSON y no renderiza plantillas Jinja2.
- La evaluacion de explotabilidad se limita al codigo y entorno actuales.
- Se actualizaran todos los paquetes afectados igualmente.
- Dependabot: sin alertas abiertas en la consulta inicial.
- PR #18 y #19: actualizaciones de GitHub Actions.
- Pendiente de comprobar las alertas de seguridad de Python.

**Documento VEX:** [reportaudit.openvex.json](evidencias/reportaudit.openvex.json).
CVE-2024-34069: el depurador interactivo no esta activado
en el modo de ejecucion local del servicio.

## Balance final de la auditoria

- PR #14: plantilla internacional.
- PR #15: pipeline SAST.
- PR #16: guardian Semgrep.
- PR #17: configuracion de Dependabot.
- PR #20: correcciones de seguridad.
- PR #21: actualizacion de dependencias mediante Dependabot.
- CodeQL: cuatro alertas corregidas y ninguna abierta.
- SonarQube: Quality Gate superado.
- Cobertura global: del 0% al 60,7%.
- Duplicacion: 0%.
- Fiabilidad y mantenibilidad: A.
- S6350: falso positivo justificado mediante validacion
  estricta del nombre y ejecucion sin shell.
- CSRF: riesgo residual aceptado para el laboratorio local.
  No se considera corregido; requiere proteccion antes
  de un despliegue real.
- Grype: de 13 vulnerabilidades a 0.
- Trivy: 0 vulnerabilidades en el analisis final.
- Dependabot: de 13 alertas abiertas a 0.
- Semgrep: Passed.
- Siete pruebas automatizadas superadas.
- La conversion fisica a PDF no se ha verificado porque
  wkhtmltopdf no esta instalado.

### Primera alerta de Dependabot

- Paquete: Jinja2.
- Severidad: Medium.
- CVE: CVE-2024-22195.
- GHSA: GHSA-h5c8-rqwp-cp95.
- Versiones afectadas: anteriores a 3.1.3.
- Primera version corregida: 3.1.3.
- Manifiesto: requirements.txt.
- Estado: Fixed tras fusionar el PR #21.

Las preguntas 11 a 17 se completaran con los resultados
reales de las partes O a T.

### Comparacion final de SCA

- Grype, Trivy y Dependabot coincidieron en las
  13 vulnerabilidades iniciales.
- Flask era una dependencia directa.
- Werkzeug y Jinja2 eran dependencias transitivas.
- Los tres analisis finales presentan cero
  vulnerabilidades de dependencias abiertas.
- Trivy no detecto las dos credenciales originales.
  Esto no demuestra que no existieran.
- Ninguna herramienta detecto todos los hallazgos.
- Configuracion de Dependabot: PR #17.
- Actualizacion de seguridad: PR #21.

---

## Bloque final — Publicar y demostrar (Partes O–T)

### O. Secretos en el historial (Gitleaks)

| Escaneo | Comando | N.º de hallazgos | Commit(s) donde aparecen |
|---|---|---|---|
| Código actual, reglas por defecto | `gitleaks dir app` | 0 | Ninguno |
| Historial, reglas por defecto | `gitleaks git .` | 1 | f66f358 |
| Historial, con regla propia | `gitleaks git . -c .gitleaks.toml` | 2 | f66f358 |
| Historial, tras .gitleaksignore | `gitleaks git . -c .gitleaks.toml` | 0 | Ninguno |

### P. Puertas obligatorias en main

| Check | ¿Exigido en main? | Resultado en PR de prueba |
|---|---|---|
| SAST - SonarQube Cloud | Sí | Falló durante las pruebas con dependencias incompatibles |
| SAST - CodeQL | Sí | Superado |
| SCA - pip-audit | Sí | Falló en el PR de prueba #25 |
| Secretos - Gitleaks | Sí | Superado |

El PR #25 se cerró sin fusionar. El PR #26 corrigió la configuración de pip-audit. Werkzeug permanece en la versión 3.1.9. Los cuatro checks son obligatorios y se exige que las ramas estén actualizadas.

### Q. Divulgación coordinada (simulacro)

- Informe recibido de: javiercarrion-reviewer, cuenta secundaria del ejercicio individual.
- Identificador del borrador GHSA: GHSA-4rrv-35x8-jm3x.
- Severidad y vector CVSS: High, 7.5; CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N.
- CWE: CWE-89 (inyección SQL).
- Versiones afectadas / versión corregida: anteriores a 1.0.0 / 1.0.0, según el escenario académico.
- Estado: Draft privado, con comentario de respuesta.
- Política de seguridad: PR #27.
- Canal privado de vulnerabilidades activado.

La corrección del código se realizó en el PR #20. El aviso no se publicó ni se solicitó un CVE. La puntuación CVSS supone exposición por red sin autenticación.

### R. Versión 1.0.0 verificable

| Comprobación | Comando | Resultado |
|---|---|---|
| Huellas SHA-256 | sha256sum -c SHA256SUMS | OK en los dos archivos |
| Procedencia SLSA | gh attestation verify reportaudit-1.0.0.tar.gz --repo jcarrion2/reportaudit-lab | Verification succeeded |
| SBOM atestado | gh attestation verify reportaudit-1.0.0.tar.gz --repo jcarrion2/reportaudit-lab --predicate-type https://cyclonedx.org/bom | Verification succeeded |
| Archivo alterado | gh attestation verify alterado.tar.gz --repo jcarrion2/reportaudit-lab | Rechazado: HTTP 404, sin atestación para la huella modificada |

Release: https://github.com/jcarrion2/reportaudit-lab/releases/tag/v1.0.0

La huella permite comprobar la integridad. La procedencia vincula el archivo con el repositorio y workflow que lo construyeron. La atestación del SBOM vincula el inventario de componentes al artefacto. Ninguna de estas comprobaciones garantiza que el código original esté libre de vulnerabilidades.

### S. Madurez (OpenSSF Scorecard)

| Check | Puntuación (0–10) | Qué la explica |
|---|---|---|
| Puntuación global | 7.0 | Resultado del 30/11/2026 |
| Maintained | 0 | Proyecto creado hace menos de 90 días |
| Pinned-Dependencies | 0 | Dependencias del proceso de construcción no fijadas por hash |
| CII-Best-Practices | 0 | No dispone de insignia de buenas prácticas |
| License | 0 | No se detectó archivo de licencia |
| Fuzzing | 0 | No se realizan pruebas de fuzzing |
| Contributors | 0 | No hay contribuciones de distintas organizaciones |
| Signed-Releases | 8 | Scorecard reconoce la publicación de artefactos firmados |
| Code-Review | 9 | Detectados 12 de 13 conjuntos de cambios aprobados |
| SAST | 9 | Análisis estático detectado, aunque no en todos los commits |
| CI-Tests | 9 | 12 de 13 PR fusionados con comprobaciones CI |
| Dependency-Update-Tool | 10 | Dependabot configurado |
| Security-Policy | 10 | SECURITY.md detectado |
| Binary-Artifacts | 10 | No se detectan binarios en el repositorio |
| Token-Permissions | 10 | Permisos mínimos en los workflows |
| Dangerous-Workflow | 10 | No se detectan patrones peligrosos |
| Vulnerabilities | 10 | No se detectan vulnerabilidades conocidas |
| Branch-Protection | Sin datos | El token de Scorecard no puede consultar las reglas clásicas |
| Packaging | Sin datos | No se detecta workflow de empaquetado reconocido |

El control Vulnerabilities resulta especialmente útil al elegir dependencias, aunque no demuestra que sean completamente seguras. Maintained puede resultar engañoso si se interpreta sin tener en cuenta la antigüedad del proyecto.

Se documentan los seis controles empatados a cero. No se realiza el reto opcional S.3.

Informe: `docs/evidencias/scorecard.json`.

### T. Expediente de evidencias

Ver `docs/cra/expediente-evidencias.md`.
