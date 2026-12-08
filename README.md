# DevSecOps Supply Chain Demo

Práctica de seguridad de la cadena de suministro del software aplicada a una aplicación ROS 2 Jazzy, realizada en el Máster en Investigación en Ciberseguridad de la Universidad de León.

## 1. Objetivo

Evaluar la seguridad del software mediante análisis de dependencias, detección de vulnerabilidades (SCA), generación de SBOM, firmas digitales, verificación de procedencia y automatización de controles CI/CD.

**Herramientas:** Docker, Trivy, Syft, Grype, Cosign, GitHub Actions, GitHub CLI y jq.

## 2. Estructura del proyecto

| Ruta | Contenido |
|---|---|
| `robot_node.py` | Aplicación mínima ROS 2. |
| `Dockerfile` | Construcción de la imagen. |
| `requirements.txt` | Dependencias Python. |
| `reports/` | Informes de vulnerabilidades. |
| `sbom/` | Inventarios y comparaciones. |
| `evidence/` | Evidencias de integridad, firma y procedencia. |
| `.github/workflows/` | Automatización CI/CD. |

## 3. Análisis de dependencias y vulnerabilidades

Se analizó la imagen `ros:jazzy-ros-base`, identificada mediante su digest SHA-256, el 2 de diciembre de 2026.

| Severidad | Trivy | Grype |
|---|---:|---:|
| Critical | 13 | 0 |
| High | 185 | 15 |
| Medium | 490 | 637 |
| Low | 294 | 48 |
| Negligible | 0 | 10 |
| **Total** | **982** | **710** |

Versiones utilizadas: Trivy 0.77.0 y Grype 0.122.1.

Las diferencias pueden deberse a las bases de datos, cobertura y criterios de identificación de cada herramienta.

Las 198 detecciones altas y críticas de Trivy corresponden a `linux-libc-dev` (6.8.0-151.151), sin versión correctora indicada en el informe. Su impacto debe evaluarse considerando el kernel del anfitrión, la exposición y la explotabilidad real.

Informes: [Trivy](reports/trivy-report.json) y [Grype](reports/grype-report.json).

## 4. SBOM y comparación de inventarios

Se generaron inventarios CycloneDX 1.7 mediante Syft 1.57.2.

| Inventario | Componentes de tipo library |
|---|---:|
| Código fuente | 1 |
| Imagen base | 759 |
| Imagen final | 765 |

Las dependencias directas de la aplicación son `humanize` y `rclpy`, siendo esta última proporcionada por ROS 2. La imagen incorpora además dependencias transitivas y paquetes del sistema operativo.

Se actualizó `humanize` de la versión 4.9.0 a la 4.10.0, verificando el cambio en los inventarios. Esta dependencia utiliza licencia MIT.

El análisis del código fuente no identifica todos los componentes instalados en la imagen. Asimismo, los SBOM pueden presentar información incompleta sobre licencias y relaciones entre dependencias.

Evidencias: [SBOM](sbom/), [comparación de inventarios](sbom/comparison.diff) y [actualización de dependencia](sbom/update-comparison.diff).

## 5. Integridad y firma digital

Se calculó el digest SHA-256 del SBOM final y se firmó mediante Cosign utilizando criptografía asimétrica. La clave privada se excluyó del repositorio mediante `.gitignore`.

| Prueba | Resultado |
|---|---|
| Verificación del SBOM original | Correcta |
| Verificación del SBOM modificado | Rechazada (exit code 1) |

La prueba demuestra que las modificaciones del contenido firmado pueden detectarse.

Evidencias: [firma](evidence/sbom.bundle.json), [verificación](evidence/signature-verification.txt) y [detección de modificaciones](evidence/tampering-verification.txt).

## 6. Build Provenance

El workflow `provenance.yml` empaqueta `robot_node.py` en `robot-demo.tar.gz`, genera una attestation de procedencia y publica el artefacto mediante GitHub Actions.

La procedencia se verificó mediante GitHub CLI.

| Prueba | Resultado |
|---|---|
| Generación de la attestation | Correcta |
| Verificación del artefacto original | Exit code 0 |
| Verificación del artefacto modificado | Exit code 1 |

La copia modificada presenta un digest diferente para el que no existe una attestation correspondiente.

Evidencias: [workflow ejecutado](https://github.com/jssortega/devsecops-supply-chain-demo/actions/runs/48119136238) y [verificaciones](evidence/).

## 7. CI/CD y Security Gates

El workflow `security.yml` automatiza el análisis del código fuente, la construcción de la imagen Docker, la generación del SBOM y el análisis de vulnerabilidades.

La política bloquea el pipeline ante vulnerabilidades HIGH o CRITICAL, conservando las evidencias incluso cuando falla.

**Resultados del 8 de diciembre de 2026:**

| Control | Resultado |
|---|---|
| Análisis de dependencias: HIGH/CRITICAL | 0 |
| Construcción de imagen | Correcta |
| Generación del SBOM | Correcta |
| Vulnerabilidades HIGH en la imagen | 469 |
| Vulnerabilidades CRITICAL en la imagen | 39 |
| Security Gate | Bloqueado |
| Publicación de evidencias | Correcta |

Evidencia: [ejecución del workflow de seguridad](https://github.com/jssortega/devsecops-supply-chain-demo/actions/runs/48123717167).

## 8. Plan de remediación

- Actualizar la imagen base y las dependencias con versiones corregidas.
- Revisar paquetes innecesarios, especialmente `linux-libc-dev`.
- Evaluar la exposición y explotabilidad de las vulnerabilidades.
- Revisar las actualizaciones de `setuptools` y `cryptography` identificadas por Grype.
- Documentar, aprobar y limitar temporalmente cualquier excepción.
- Reconstruir la imagen y repetir los controles de seguridad.

## 9. Decisión de despliegue

**Decisión: NO-GO (despliegue bloqueado).**

Aunque las verificaciones de integridad, firma y procedencia fueron satisfactorias, la imagen final incumple la política de seguridad al presentar 508 detecciones de gravedad alta o crítica.

Como riesgos restantes, los escáneres no garantizan la detección de vulnerabilidades desconocidas, los workflows son independientes, las acciones no están fijadas mediante SHA de commit y la attestation acredita el archivo comprimido, no la imagen Docker.

Antes de autorizar un despliegue deberán corregirse o justificarse los riesgos, verificarse el artefacto exacto que se pretende desplegar y realizarse las validaciones de seguridad correspondientes.

No se autoriza el despliegue en un robot físico.

## 10. Uso de inteligencia artificial

Durante la realización de esta práctica se ha utilizado ChatGPT (OpenAI) como herramienta de apoyo para:

- Comprender conceptos y herramientas de DevSecOps.
- Asistir en la configuración de herramientas y workflows.
- Identificar y resolver errores durante la ejecución.
- Interpretar los resultados de los análisis de seguridad.
- Estructurar y redactar la documentación del proyecto.

La IA se ha utilizado como recurso de asistencia y aprendizaje, sin sustituir la ejecución práctica ni la comprobación de los resultados por parte del autor.
