# Lastro

**¿Citan con fidelidad los buscadores con IA en todos los idiomas?**

[English](README.md) · [Español](README.es.md)

Lastro es un benchmark abierto y multilingüe que comprueba, frase por frase, si las fuentes
que citan los buscadores con IA respaldan realmente lo que dice la respuesta. Hace las mismas
preguntas en inglés, español y portugués, para medir directamente la diferencia entre idiomas.
Cualquier persona puede añadir su propio idioma.

> *Lastro* (portugués y español): peso que da estabilidad, o la reserva que respalda una moneda.
> Una respuesta vale lo que respalda cada una de sus frases.

> [!NOTE]
> **Estado: inicial (v0.0.1).** El protocolo y el plan de análisis están en redacción y todavía
> no se han publicado resultados. Cada número que aparezca en este repositorio saldrá de un
> script del propio repositorio, con las versiones de los buscadores y las fechas registradas.

## Por qué

Los buscadores con IA muestran citas junto a sus respuestas, y los lectores las toman como
prueba. Las auditorías existentes muestran que esa confianza a menudo no está justificada: en
un estudio del Tow Center de 2025 sobre ocho herramientas de búsqueda con IA, más del 60% de las
respuestas a consultas de noticias eran incorrectas, y las citas erróneas o ausentes eran
frecuentes [[1]](#referencias). Trabajos anteriores encontraron que solo cerca de la mitad de las
frases generadas por buscadores generativos estaban totalmente respaldadas por sus citas
[[2]](#referencias).

Casi toda esta evidencia está en inglés. Los benchmarks multilingües de RAG cubren el español
pero no el portugués, y evalúan modelos, no los buscadores comerciales que la gente usa de
verdad [[3, 4]](#referencias). Lastro cubre ese hueco.

## Preguntas de investigación

| | Pregunta |
|---|---|
| **RQ1** | ¿Con qué frecuencia una fuente citada respalda la frase a la que acompaña, por buscador y por idioma? |
| **RQ2** | ¿Es menor la fidelidad en español y portugués que en inglés para la *misma* pregunta, y aumenta la diferencia en temas de relevancia local? |
| **RQ3** | ¿Prefieren los buscadores fuentes en inglés cuando responden en otros idiomas, y se relaciona esa preferencia con citas que no respaldan la frase? |
| **RQ4** | ¿Puede un verificador abierto y pequeño reproducir los juicios humanos de respaldo en distintos idiomas? |

Las hipótesis, las métricas y las pruebas estadísticas están fijadas de antemano en el
[plan de análisis](docs/analysis-plan.md) (en inglés).

## Cómo funciona

```
 preguntas paralelas       buscadores          pares (frase, cita)        jueces              métricas
 en / es / pt / ...   ─▶  comerciales + OSS ─▶  + fuente descargada   ─▶ humanos + verificador ─▶ por buscador
 globales vs locales      (llamadas en caché)                            (etiquetas del protocolo)  por idioma
```

1. **Preguntas paralelas.** Cada pregunta existe en cada idioma con un `parallel_id` común,
   dividida en temas *globales* (iguales en cualquier país) y *locales* (ligados a una comunidad
   lingüística, como una norma fiscal brasileña o una ley autonómica española).
2. **Buscadores.** Cada buscador está detrás de una única interfaz de adaptador. Cada llamada se
   guarda en caché según su entrada completa, así que nada se paga dos veces.
3. **Pares.** Las respuestas se dividen en frases, y cada frase se empareja con cada fuente que cita.
4. **Jueces.** Cada par recibe una etiqueta (`supported`, `partial`, `unsupported`,
   `unverifiable`) según el [protocolo de anotación](docs/protocol.md). Un subconjunto
   etiquetado por personas mide hasta qué punto se puede confiar en los verificadores automáticos.
5. **Métricas.** Precisión de citas, tasa de frases respaldadas, tasa de frases sin cita, tasa de
   abstención y proporción de fuentes por idioma, con intervalos de confianza por bootstrap.

## Inicio rápido

```bash
git clone https://github.com/MatheusRodriguesST/Lastro.git
cd Lastro
uv sync
uv run lastro langs                         # lista los paquetes de idioma disponibles
uv run lastro run --engine mock --lang es   # prueba sin conexión, sin coste
```

## Añade tu idioma

Un paquete de idioma es una carpeta con un archivo de preguntas traducidas y una nota breve
sobre las fuentes locales. No hace falta programar. Consulta
[docs/adding-a-language.md](docs/adding-a-language.md).

## Ejecutarlo con poco presupuesto

El benchmark está pensado para un presupuesto pequeño: caché de respuestas, desarrollo con
modelos locales, niveles gratuitos y APIs por lotes. Consulta [docs/cost.md](docs/cost.md).

## Estructura del repositorio

```
src/lastro/      paquete: esquema, adaptadores de buscadores, caché, CLI
langs/<code>/    paquetes de idioma (preguntas + notas)
docs/            protocolo, plan de análisis, guía de costes, guías para contribuir
paper/           el artículo que acompaña al proyecto (LaTeX), actualizado con los resultados
tests/           batería de pruebas
```

## Hoja de ruta

- [x] Esquema de datos, interfaz de buscadores y caché de respuestas
- [ ] Protocolo de anotación v1 y acuerdo entre anotadores en el piloto
- [ ] Conjunto de preguntas v1: paralelo en / es / pt, temas globales y locales
- [ ] Adaptadores de buscadores (APIs comerciales y buscadores de código abierto)
- [ ] Primera auditoría y tabla pública de resultados
- [ ] Comparación de verificadores con etiquetas humanas (RQ4)
- [ ] Preprint

## Cita

Si usas Lastro, cítalo con los metadatos de [CITATION.cff](CITATION.cff).

## Licencia

Código: [MIT](LICENSE). Datos del benchmark, cuando se publiquen: CC BY 4.0.

## Referencias

1. Jaźwińska, K. y Chandrasekar, A. (2025). *AI Search Has A Citation Problem.* Tow Center for Digital Journalism, Columbia Journalism Review.
2. Liu, N. F., Zhang, T. y Liang, P. (2023). *Evaluating Verifiability in Generative Search Engines.* Findings of EMNLP 2023.
3. *MEMERAG: A Multilingual End-to-End Meta-Evaluation Benchmark for Retrieval Augmented Generation* (2025). arXiv:2502.17163.
4. Thakur, N. et al. (2024). *MIRAGE-Bench: Automatic Multilingual Benchmark Arena for Retrieval-Augmented Generation Systems.* arXiv:2410.13716.
