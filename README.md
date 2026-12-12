# Intérprete JSON → HTML · TPI Sintaxis y Semántica de los Lenguajes 2025

[![tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PLY](https://img.shields.io/badge/PLY-lex%20%2F%20yacc-informational)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-blueviolet)
![UTN FRRe](https://img.shields.io/badge/UTN-FRRe-0a3d62)

Analizador **léxico, sintáctico y semántico** para el formato JSON de equipos que pidió la cátedra
de *Sintaxis y Semántica de los Lenguajes* (UTN FRRe, 2025). Valida el archivo contra una gramática
libre de contexto escrita a mano y lo **traduce a HTML** mientras lo va parseando.

> Trabajo práctico integrador hecho en equipo (Grupo 7, *The Parsing Dead*, 4 integrantes).
> El repositorio original del grupo es [wolkowyski/TPI-SSL-2025](https://github.com/wolkowyski/TPI-SSL-2025);
> este es mi copia de la versión final (recuperatorio, julio 2025) con mejoras posteriores.

## Qué hace

| Etapa | Detalle |
|---|---|
| **Léxico** (`src/lexer.py`) | Tokens con `ply.lex`: palabras reservadas del esquema, `STRING`, `INTEGER`, `FLOAT`, `BOOL`, `NULL`, `DATE` (AAAA-MM-DD, 1900–2099), `URL`, `EMAIL`, y los valores enumerados de cargos y estados. Informa línea y columna de cada error. |
| **Sintáctico** (`src/parser.py`) | Gramática LALR con `ply.yacc` que fija la estructura: `equipos → equipo → dirección / integrantes / proyectos → tareas`, más `version` y `firma_digital`. |
| **Semántico** | Campos obligatorios, edades enteras, emails y URLs bien formados, fechas válidas, cargos y estados dentro de la lista permitida (con sugerencia *“¿quisiste decir…?”*). |
| **Traducción** | Cada regla devuelve `(dict, html)`, así el HTML se arma de forma progresiva y se puede recuperar parcialmente aunque haya errores. |
| **Interfaz** | App Tkinter con resaltado de sintaxis, tema claro/oscuro, árbol sintáctico, tabla de tokens, vista previa en el navegador y exportación a HTML, CSV y TXT. |

## Cómo correrlo

```bash
pip install -r requirements.txt

# Interfaz gráfica
cd src
python parser.py

# Línea de comandos (sin interfaz): genera el HTML y lista los errores
python parser.py --cli ../ejemplos/catedra_ejemplo_valido.json -o salida.html
python parser.py --cli ../ejemplos/catedra_ejemplo_7_errores.json
```

El modo `--cli` devuelve código de salida `1` si encontró errores, así que sirve para scripts.

### Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Estructura

```
src/        lexer.py · parser.py (gramática, validación semántica, GUI y CLI)
ejemplos/   JSON de prueba: el ejemplo de la cátedra (válido y con 7 errores) y los del equipo
tests/      pruebas de regresión con pytest (corren sin interfaz)
docs/       consigna, gramática completa y limitaciones conocidas (PDF)
assets/     íconos de la aplicación
```

## Mejoras sobre la entrega original

- La lógica del análisis quedó separada de la interfaz en `analizar_texto()`: la usan la GUI, la CLI y los tests.
- Nuevo modo `--cli` para analizar archivos sin abrir ventanas.
- Corregido: el HTML parcial de un análisis anterior se arrastraba al siguiente.
- Una palabra sin comillas (por ejemplo `string`) ahora genera **un** error léxico en vez de uno por letra.
- Suite de tests y CI con GitHub Actions.
- Los JSON de ejemplo tienen **datos ficticios**: se quitaron nombres, emails y fotos reales.

## Limitaciones conocidas

- El parser se detiene en el primer error sintáctico relevante (está documentado en
  [`docs/limitaciones-y-consideraciones.pdf`](docs/limitaciones-y-consideraciones.pdf)).
- Por consigna, el reconocimiento se hace con la gramática propia: no se usa el módulo `json` de Python.

---

*Universidad Tecnológica Nacional · Facultad Regional Resistencia · Ingeniería en Sistemas de Información · 2.º año*
