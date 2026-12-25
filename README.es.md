# Flujo guardado

**[Português](README.md) · [English](README.en.md) · [Español](README.es.md)**

[![Flujo guardado](guia/assets/banner-es.jpg)](https://inematds.github.io/fluxo-salvo/guia/es/)


## Qué es

Puedes reutilizar los pasos que ya funcionaron cuando le pides a la IA que repita una tarea. Flujo guardado es un kit para quienes usan agentes de programación y quieren convertir rutinas repetidas en instrucciones reutilizables. Lee los registros de tu equipo, encuentra secuencias que aparecieron en distintas sesiones y muestra cuáles podrían convertirse en una skill. Tú decides si quieres guardar la propuesta. Para usarlo, basta con tener Python 3.10 o una versión posterior y una carpeta de registros o los ejemplos del kit.

[Guía y hoja de ruta](https://inematds.github.io/fluxo-salvo/guia/es/) · [Construir desde cero (Playbook)](PLAYBOOK.es.md) · [Kit](fluxo_salvo.py)

🎬 Vídeo (45 s, en portugués): [Guarda la forma que funcionó](https://www.youtube.com/watch?v=TvIovyDFbcM)

Las tres perspectivas están disponibles. La guía incluye la hoja de ruta, el Playbook describe cómo construir el proyecto y el Kit incluye el lector y las pruebas.

> Ejecuta Flujo guardado con los ejemplos del proyecto y muestra la secuencia propuesta. Explica por qué se incluyó cada paso. Detente en la vista previa y espera a que yo decida antes de exportar.

## Cuánto cuesta

La guía y el kit son gratuitos, y el programa corre en tu computadora sin cobro por uso. Si pegas la instrucción en Claude Code o en Codex, la conversación gasta el límite del plan que ya tienes. Consulta el precio en el sitio oficial.

- **🧠 IA:** Abre el kit, corre los ejemplos y explica la secuencia cuando pegas la instrucción. Después, sigue la skill que guardaste. Esto gasta el límite de tu plan.
- **⚙️ Programa, sin IA:** Lee los registros, compara las sesiones, muestra la vista previa y guarda la skill aprobada. Corre con Python en tu computadora, sin llamar a la IA.

## Qué incluye el kit

Este kit te ayuda a aprovechar los pasos que tu IA ya ejecutó en sesiones anteriores. Puedes ver la secuencia, revisarla y decidir si la guardas como instrucciones reutilizables. Para eso, recibes lo siguiente:

**Qué hace el programa**

- **[Lector de registros](fluxo_salvo.py)**: lee los registros de las sesiones de Claude Code y Codex y vincula cada operación reconocida con su resultado registrado.
- **[Filtro de fallos y reversiones](fluxo_salvo.py)**: descarta las operaciones que fallaron y las ediciones de turnos anteriores a una reversión si esta aparece en los registros.
- **[Vista previa de los pasos que se repiten](fluxo_salvo.py)**: muestra secuencias de 2 a 6 pasos que aparecen en al menos dos sesiones e indica en cuántas aparece cada una.
- **[Resumen solo con números](fluxo_salvo.py)**: cuenta las sesiones, los pasos y las propuestas sin mostrar cuáles son los pasos ni el texto de tus conversaciones.
- **[Exportación con tu aprobación](fluxo_salvo.py)**: guarda la secuencia que aprobaste como una skill (instrucciones reutilizables para la IA) y conserva el archivo existente.

**Qué incluye el kit**

- **[Tres sesiones de ejemplo](exemplos/)**: incluyen registros ficticios de dos sesiones de Claude Code y una de Codex para que puedas probar el kit antes de usar tus propios registros.
- **[Playbook de implementación](PLAYBOOK.es.md)**: explica cómo crear el lector en cuatro etapas, con instrucciones listas para darle a la IA y una verificación en cada etapa.
- **[Siete pruebas automatizadas](testes/test_fluxo.py)**: verifican la lectura de los registros, el conteo de sesiones, las reversiones y el requisito de tu aprobación antes de guardar.

---

## Instalación técnica

Necesitas Python 3.10 o una versión posterior y Git para clonar el repositorio. El kit usa la biblioteca estándar y funciona de forma local. En la vista previa solo escribe en la terminal. Las carpetas de registros dependen de la configuración.

## El proceso de principio a fin

| Paso | Comando | Quién |
|---|---|---|
| 1. Descargar | `git clone https://github.com/inematds/fluxo-salvo && cd fluxo-salvo` | Tú |
| 2. Ejecutar las pruebas | `python3 -m unittest discover -s testes` | Script |
| 3. Ver la vista previa con datos sintéticos | `python3 fluxo_salvo.py exemplos` | Script |
| 4. Medir tus registros | `python3 fluxo_salvo.py ~/.claude/projects --limite-arquivos 40 --agregado` | Script |
| 5. Ver las propuestas locales | `python3 fluxo_salvo.py ~/.claude/projects --limite-arquivos 40` | Tú |
| 6. Aprobar la propuesta del ejemplo | `mkdir -p resultado && python3 fluxo_salvo.py exemplos --aprovar buscar,ler,diff --saida resultado/SKILL.md` | Tú |

Puedes indicar varias carpetas. Para incluir Codex, añade la carpeta de sesiones configurada en tu instalación, como `~/.codex/sessions`. La opción `--min-sessoes` aumenta el número mínimo de sesiones independientes.

### Qué aparece en la vista previa

La secuencia sintética `buscar,ler,diff` aparece en tres sesiones. Las descripciones indican qué hacer en cada operación. Para exportar, indica las etiquetas en el orden exacto. El resultado es una skill de invocación manual. Si el destino ya existe, el programa conserva el archivo anterior. Antes de instalar la skill, adapta el texto a tu rutina y comprueba los permisos de la tarea.

### Qué se midió

El 20/12/2026, siete pruebas pasaron en este equipo. En la muestra combinada, el programa leyó 40 archivos JSONL, identificó 35 sesiones distintas y devolvió una propuesta. La medición se realizó con `--agregado` y `--limite-arquivos 40`. Los datos sintéticos son independientes de esa muestra.

### Límites

- Detecta patrones de hasta seis operaciones de desarrollo reconocidas por turno. Las operaciones consecutivas de la misma categoría se agrupan en una sola. Dos rutinas distintas pueden tener la misma secuencia de categorías.
- Relaciona las llamadas con sus resultados mediante los identificadores. El resultado de una herramienta indica que la operación terminó. La validación humana sigue siendo necesaria.
- Ignora las llamadas fallidas. Los resultados inciertos y las operaciones sin categoría interrumpen la secuencia. Si detecta una reversión exitosa, descarta el turno en que ocurrió y los turnos de edición anteriores de la misma sesión. Las reversiones realizadas mediante texto libre o fuera de los registros requieren revisión manual.
- La vista previa y la skill usan descripciones fijas en portugués. Se excluyen los argumentos, las rutas, los comandos completos, los textos y las salidas del historial.

Gratis en [inema.club](https://inema.club), directamente en internet.