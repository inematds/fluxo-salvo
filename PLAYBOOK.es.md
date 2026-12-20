# Playbook de Fluxo salvo

Vas a construir un lector local que convierte las repeticiones que encuentra en los registros de agentes en propuestas de procedimiento. Al aprobar una propuesta, habilitas su exportación a un archivo de skill.

```text
Registros JSONL → llamada + resultado → secuencia por turno
                  → recuento por sesión → vista previa → aprobación → SKILL.md
```

## Antes de empezar

Usa Python 3.10+ y Git. El kit superó las pruebas en Linux el 20/12/2026. El código no requiere cuenta, clave, servicio de pago ni biblioteca de terceros.

## Árbol de archivos

```text
fluxo-salvo/
├── fluxo_salvo.py       # lectores, recuento, vista previa y exportación
├── exemplos/            # dos sesiones ficticias de Claude y una de Codex
├── testes/test_fluxo.py # pruebas de regresión de lectura, repetición y aprobación
├── README.md            # uso y límites
└── guia/                # hoja de ruta
```

## 1. Prepara la carpeta

**Tú.** Descarga el lector y el entorno de pruebas en una carpeta nueva.

```bash
git clone https://github.com/inematds/fluxo-salvo
cd fluxo-salvo
python3 -m py_compile fluxo_salvo.py
```

**Comprobación.** El comando termina con código de salida cero.

## 2. Construye los lectores

**Tú o tu agente.** En [fluxo_salvo.py](fluxo_salvo.py), adapta `eventos` a cada origen. Guarda la llamada usando la clave del registro y actualiza su estado cuando llegue el resultado. En `ler`, conserva los límites de los turnos.

> A partir de los ejemplos JSONL, convierte los registros en eventos de llamada, resultado e inicio de turno. Empareja las llamadas con sus resultados mediante el identificador. Trata el fallo y el resultado incompleto como estados distintos. Genera únicamente categorías de desarrollo predefinidas. Incluye una prueba sintética para cada formato nuevo.

**Comprobación.** `python3 -m unittest discover -s testes` supera las pruebas y el ejemplo incompleto sigue marcado como incierto.

## 3. Cuenta las sesiones y prepara la vista previa

**Tú o tu agente.** En `descobrir`, forma secuencias dentro de cada turno, descarta las reversiones identificadas y reúne un conjunto de sesiones por secuencia. Usa un solo identificador por sesión aunque se copie el archivo.

> A partir de los eventos emparejados, identifica secuencias de entre dos y seis pasos cuyo resultado se haya observado en al menos dos sesiones. Divide la secuencia si algún paso carece de evidencia suficiente. Cubre el caso de una sesión copiada. Muestra los pasos antes de guardar.

**Comprobación.** `python3 fluxo_salvo.py exemplos` muestra `buscar,ler,diff (3 sessões)`.

## 4. Exporta con aprobación

**Tú.** Revisa la descripción y autoriza la secuencia exacta que se muestra.

```bash
mkdir -p resultado
python3 fluxo_salvo.py exemplos --aprovar buscar,ler,diff --saida resultado/SKILL.md
```

**Comprobación.** Aparece `SKILL.md criada`. El segundo intento en el mismo destino falla y conserva el archivo existente.

## Uso y ajustes

El proceso es manual. Para obtener un informe sin pasos, usa `python3 fluxo_salvo.py exemplos --agregado`. El comando imprime los recuentos y puedes programar su ejecución. El kit no inicia servicios.

Si la vista previa está vacía, comprueba que la carpeta contenga archivos JSONL y haz una prueba con `exemplos`. Si hay un formato nuevo que el lector no reconoce, añade primero una muestra ficticia y una prueba. Para reconocer otra operación, ajusta el catálogo en una copia local y sigue revisando los parámetros antes de instalar la skill.