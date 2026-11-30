# Expediente de evidencias — ReportAudit 1.0.0

- Repositorio: https://github.com/jcarrion2/reportaudit-lab
- Versión: v1.0.0
- Fecha: 2026-11-30
- Responsable: Javier Carrión García

> Índice de evidencias frente a la Cyber Resilience Act (Reglamento (UE) 2024/2847).
> No constituye una declaración de conformidad: documenta las evidencias obtenidas y cómo comprobarlas.

| # | Requisito | Referencia | Evidencia en ReportAudit | Enlace | Cómo lo verifica un tercero |
|---|---|---|---|---|---|
| 1 | Sin vulnerabilidades explotables conocidas al publicar | Anexo I, Parte I, 2.a | Análisis SAST y SCA, Grype y Trivy sin vulnerabilidades detectadas en dependencias; documento VEX y riesgo CSRF aceptado | [Checks](https://github.com/jcarrion2/reportaudit-lab/pull/29/checks), [Grype](https://github.com/jcarrion2/reportaudit-lab/blob/main/docs/evidencias/grype-despues.txt), [Trivy](https://github.com/jcarrion2/reportaudit-lab/blob/main/docs/evidencias/trivy-despues.txt), [VEX](https://github.com/jcarrion2/reportaudit-lab/blob/main/docs/evidencias/reportaudit.openvex.json) | Revisar los informes posteriores y los checks. Los análisis no garantizan la ausencia absoluta de vulnerabilidades. |
| 2 | Configuración segura por defecto | Anexo I, Parte I, 2.b | Carga segura de YAML, retirada de secretos del código y revisión de riesgos | [PR 20](https://github.com/jcarrion2/reportaudit-lab/pull/20/files), [SonarQube](https://sonarcloud.io/summary/overall?id=jcarrion2_reportaudit-lab&branch=main) | Revisar los cambios de código y los resultados de SonarQube, incluido el riesgo CSRF aceptado. |
| 3 | Protección frente a accesos no autorizados | Anexo I, Parte I, 2.d | Credenciales mediante variables de entorno, Gitleaks y push protection | [PR 20](https://github.com/jcarrion2/reportaudit-lab/pull/20), [PR 23](https://github.com/jcarrion2/reportaudit-lab/pull/23), [PR 24](https://github.com/jcarrion2/reportaudit-lab/pull/24) | Revisar la eliminación de credenciales del código y la regla personalizada de Gitleaks. La configuración de push protection requiere acceso autorizado. |
| 4 | Identificar y documentar los componentes | Anexo I, Parte II, 1 | SBOM CycloneDX atestado | [Release v1.0.0](https://github.com/jcarrion2/reportaudit-lab/releases/tag/v1.0.0) | Descargar los archivos y ejecutar gh attestation verify reportaudit-1.0.0.tar.gz --repo jcarrion2/reportaudit-lab --predicate-type https://cyclonedx.org/bom |
| 5 | Corregir las vulnerabilidades sin demora | Anexo I, Parte II, 2 | Dependabot activo, actualización de tres dependencias y puerta SCA obligatoria | [PR 21](https://github.com/jcarrion2/reportaudit-lab/pull/21), [Issue 9](https://github.com/jcarrion2/reportaudit-lab/issues/9) | Revisar los cambios de requirements.txt y los checks del PR. |
| 6 | Pruebas y revisiones periódicas | Anexo I, Parte II, 3 | Pipeline en cada PR y Scorecard semanal | [Actions](https://github.com/jcarrion2/reportaudit-lab/actions), [Scorecard](https://github.com/jcarrion2/reportaudit-lab/blob/main/.github/workflows/scorecard.yml) | Revisar las ejecuciones y comprobar los eventos y la programación semanal del workflow. |
| 7 | Información sobre vulnerabilidades corregidas | Anexo I, Parte II, 4 | Simulacro de divulgación coordinada con aviso en estado Draft | [Aviso privado](https://github.com/jcarrion2/reportaudit-lab/security/advisories/GHSA-4rrv-35x8-jm3x) | Solo visible para mantenedores y colaboradores autorizados. En un caso real se publicaría el aviso siguiendo la política de divulgación. |
| 8 | Política de divulgación coordinada | Anexo I, Parte II, 5 | SECURITY.md y canal privado de vulnerabilidades | [Política](https://github.com/jcarrion2/reportaudit-lab/blob/main/SECURITY.md), [PR 27](https://github.com/jcarrion2/reportaudit-lab/pull/27) | Leer la política y comprobar la existencia del canal de comunicación privada. |
| 9 | Dirección de contacto para vulnerabilidades | Anexo I, Parte II, 6 | Canal Report a vulnerability | [Formulario privado](https://github.com/jcarrion2/reportaudit-lab/security/advisories/new) | Acceder al formulario con una cuenta de GitHub sin enviar un informe nuevo. |
| 10 | Distribución segura de las actualizaciones | Anexo I, Parte II, 7 | Release firmada, SHA256SUMS y procedencia Sigstore | [Release](https://github.com/jcarrion2/reportaudit-lab/releases/tag/v1.0.0), [Ejecución](https://github.com/jcarrion2/reportaudit-lab/actions/runs/46480828192) | Descargar los archivos, ejecutar sha256sum -c SHA256SUMS y gh attestation verify reportaudit-1.0.0.tar.gz --repo jcarrion2/reportaudit-lab |
| 11 | Período de soporte declarado | Art. 13.8 | Soporte de seguridad hasta el 31 de diciembre de 2031 | [SECURITY.md](https://github.com/jcarrion2/reportaudit-lab/blob/main/SECURITY.md) | Consultar la tabla Supported versions. |
| 12 | Trazabilidad de cambios mediante Issues y PR revisados | Buena práctica | Milestone del laboratorio, revisiones y protección de main | [Milestone](https://github.com/jcarrion2/reportaudit-lab/milestone/1), [Pull requests cerrados](https://github.com/jcarrion2/reportaudit-lab/pulls?q=is%3Apr+is%3Aclosed) | Revisar los Issues cerrados, las aprobaciones y los checks de los PR. La configuración completa de protección requiere acceso autorizado. |

## Resultado de madurez de la cadena de suministro

OpenSSF Scorecard: 7,0/10, obtenido el 30 de noviembre de 2026.

- Visor: https://scorecard.dev/viewer/?uri=github.com/jcarrion2/reportaudit-lab
- Informe JSON: [scorecard.json](../evidencias/scorecard.json)
- Ejecución: https://github.com/jcarrion2/reportaudit-lab/actions/runs/46483435612

## Lo que este expediente todavía no incluye

La evaluación de riesgos documentada, la documentación técnica completa del Anexo VII, la declaración UE de conformidad y el marcado CE.

Los resultados de las herramientas no constituyen una certificación ni garantizan la ausencia total de vulnerabilidades.

El laboratorio se ha realizado individualmente, utilizando una cuenta secundaria para representar el rol de revisión y divulgación coordinada. No equivale a una auditoría independiente.
