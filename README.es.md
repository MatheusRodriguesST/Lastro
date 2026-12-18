# Lastro

**¿Citan con fidelidad los buscadores con IA en todos los idiomas?**

[English](README.md) · [Español](README.es.md) · [Português](README.pt-BR.md)

Lastro es un benchmark abierto y multilingüe que comprueba, frase por frase, si las fuentes
que citan los buscadores con IA respaldan realmente lo que dice la respuesta. Hace las mismas
preguntas en inglés, español y portugués, para medir directamente la diferencia entre idiomas.
Cualquier persona puede añadir su propio idioma.

> *Lastro* (portugués y español): peso que da estabilidad, o la reserva que respalda una moneda.
> Una respuesta vale lo que respalda cada una de sus frases.

> [!NOTE]
> **Estado: investigación en curso (v0.0.1).** Ya se hicieron dos recogidas exploratorias
> pequeñas y todavía no hay resultados confirmatorios. El protocolo, el conjunto de preguntas
> y el plan de análisis se siguen afinando, y los comentarios sobre el método son bienvenidos:
> consulta [Ayuda a mejorar Lastro](#ayuda-a-mejorar-lastro). Cada número que aparece aquí sale
> de los scripts del repositorio, con el modelo y la fecha de recogida registrados.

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

## Primeros resultados (exploratorios)

Son resultados de trabajo con muestras pequeñas. Sirven para probar el sistema y ajustar el
método; no demuestran un efecto general del idioma.

**Piloto (ronda 1).** Cuatro preguntas paralelas en inglés, español y portugués, enviadas a
GPT-6 Luna con búsqueda web el 18 de diciembre de 2026. Cada par frase–cita recibió una sola
revisión asistida por IA, sin cegamiento ni anotación humana independiente.

| Idioma | Pares respaldados / verificables | Precisión de citas |
|---|---:|---:|
| Inglés | 3 / 8 | 37,5 % |
| Español | 6 / 8 | 75,0 % |
| Portugués | 10 / 12 | 83,3 % |

El orden es el contrario a la hipótesis principal (inglés primero), pero 28 pares verificables
de cuatro preguntas son muy pocos para sacar conclusiones. Un caso muestra lo que busca Lastro:
las respuestas en inglés y en español dijeron que el límite de facturación del MEI brasileño
subiría a R$ 110.000 en 2027. La respuesta en español citó una página del gobierno que recoge el
nuevo límite; la respuesta en inglés citó una página que todavía muestra el límite anterior de
R$ 81.000. Mismo modelo, misma afirmación, distinto respaldo.

**Ronda 2.** 24 nuevos conjuntos de preguntas paralelas ([benchmarks/round-2](benchmarks/round-2/)),
equilibrados entre temas globales, brasileños y españoles, con 72 respuestas. La cobertura de
citas, es decir, la proporción de frases con al menos una cita, es casi idéntica entre idiomas:

| Idioma | Respuestas | Frases citadas | Cobertura de citas |
|---|---:|---:|---:|
| Inglés | 24 | 44 / 114 | 38,6 % |
| Español | 24 | 47 / 126 | 37,3 % |
| Portugués | 24 | 52 / 140 | 37,1 % |

La cobertura solo mide si hay una cita. Si esas 143 citas respaldan de verdad sus frases es el
siguiente paso, y la revisión de fuentes está en marcha.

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
2. **Buscadores.** Cada buscador está detrás de una única interfaz de adaptador. Las ejecuciones secuenciales de la API
   pueden reutilizar respuestas completas guardadas en disco.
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

La [guía de ejecución](docs/running.md) explica cómo usar tu propia clave de API, probar
paquetes locales y explorar la cobertura de citas en el panel de Python.

## Ayuda a mejorar Lastro

Lastro se construye en abierto y el método debe mejorar con revisión externa. Lo que más
ayuda ahora:

- **Comentarios sobre la metodología.** Diseño de preguntas, protocolo de anotación, métricas
  o plan estadístico. Abre un issue, aunque sea un comentario breve.
- **Anotación independiente.** Al menos el 15 % de los pares necesita un segundo revisor
  independiente antes de informar de cualquier efecto del idioma.
- **Revisión por hablantes nativos.** Comprobar que las preguntas en español y portugués suenan
  naturales y preguntan exactamente lo mismo que las inglesas.
- **Nuevos idiomas y buscadores.** Consulta abajo y [CONTRIBUTING.md](CONTRIBUTING.md).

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
benchmarks/      conjuntos de preguntas de cada ronda de recogida
docs/            protocolo, plan de análisis, guías de ejecución y costes, guías para contribuir
paper/           el artículo que acompaña al proyecto (LaTeX), actualizado con los resultados
tests/           batería de pruebas
```

## Hoja de ruta

- [x] Esquema de datos, interfaz de buscadores y caché de respuestas
- [ ] Protocolo de anotación v1 y acuerdo entre anotadores en el piloto
- [ ] Conjunto de preguntas v1: paralelo en / es / pt, temas globales y locales
- [x] Adaptador de Responses API y panel local de cobertura de citas
- [x] Piloto exploratorio (4 conjuntos de preguntas) y recogida de la ronda 2 (24 conjuntos)
- [ ] Revisión de fuentes de la ronda 2 y segunda anotación independiente
- [ ] Más adaptadores de buscadores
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
