# Sistema de IA del libro «Misiones CubeSat»

Todo funciona con cualquier asistente, comercial o local (por ejemplo, un modelo abierto en Ollama). Nada de esta carpeta llama a ninguna API: son textos y datos que el estudiante o el profesor pegan en su asistente o cargan en un cuaderno.

| Archivo | Qué es |
|---|---|
| `tutor_socratico.md` | Instrucciones de sistema del tutor: pistas en tres niveles, sin dar la solución antes de tres intentos. |
| `revisor.md` | Instrucciones del revisor de informes y de requisitos, con la rúbrica del capítulo. |
| `diagnostico/parte1.json` | Preguntas fijas, con clave, del diagnóstico inicial de la Parte I. `diagnostico.py` las corrige y propone itinerario. |
| `errores/capNN.json` | Catálogo de errores típicos del capítulo, escrito por los autores. El tutor los reconoce y los nombra; no los inventa. |
| `tarjetas/capNN.csv` | Tarjetas de repaso (anverso;reverso) para importar en Anki. |

**Reglas.** El número correcto lo da el código del repositorio (`calculos/`, `ejercicios/`), nunca el asistente. La IA da comentarios, no notas oficiales. Los datos personales de estudiantes solo se tratan en motores locales y según el RGPD.
