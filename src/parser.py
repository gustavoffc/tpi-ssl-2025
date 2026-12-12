# -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# ║            TRABAJO PRÁCTICO INTEGRADOR             ║
# ║        SINTAXIS Y SEMANTICA DE LOS LENGUAJES       ║

# ║  Analizador Léxico & Sintáctico - The Parsing Dead ║
# ║          Universidad Tecnológica Nacional          ║
# ║           Facultad Regional Resistencia            ║

# Parser desarrollado en Python con PLY (lex/yacc) y Tkinter.

#                    Hecho por: Grupo 7 (4 integrantes)

#                 Características:
# - Gramática mejorada y explícita (no automatizada)
# - Validaciones estrictas de estructura, tipos y contenido
# - Generación de HTML progresiva a medida del parseo
# - Cada regla devuelve (dict, html) con HTML acumulativo
# - Manejo de errores léxicos y sintácticos personalizados
# - Interfaz moderna y capacidad de exportaciones (HTML, CSV, TXT)

# Este proyecto cumple con los requisitos de no utilizar librerías automáticas como `json`, `re` y en caso de haberlas
# Solo son utilizadas para el resaltado decorativo del editor, como por ejemplo `import HTMLParser`


# =========================
# IMPORTS Y CONFIGURACIÓN
# =========================

# Importa la herramienta yacc de PLY para el análisis sintáctico (parser).
import ply.yacc as yacc


# Importa el lexer definido en un archivo externo, donde están los tokens y reglas léxicas.
import lexer
tokens = lexer.tokens


# Módulos de Tkinter para la interfaz gráfica.
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox


# Módulos auxiliares: exportación, manejo de archivos temporales y rutas.
import csv                          # Para exportar tokens a CSV
import webbrowser                   # Para abrir preview HTML
import tempfile                     # Para archivos HTML temporales
import os                           # Manejo de rutas
import re                           # Necesaria para el resaltado estetico de la sintaxis en vista previa

lexer.html_parcial = ""

# ----------------------------
# Valores permitidos para validaciones
# ----------------------------
CARGOS_VALIDOS = {
    "Product Analyst",
    "Project Manager",
    "UX designer",
    "Marketing",
    "Developer",
    "Devops",
    "DB admin",
}


ESTADOS_VALIDOS = {
    "To do",
    "In progress",
    "Canceled",
    "Done",
    "On hold",
}

# Campos obligatorios del objeto "equipo"
CAMPOS_OBLIGATORIOS_EQUIPO = {
    "nombre_equipo",
    "identidad_equipo",
    "link",
    "asignatura",
    "carrera",
    "universidad_regional",
    "direccion",
}
# Subcampos obligatorios del campo "direccion"
CAMPOS_OBLIGATORIOS_DIRECCION = {"calle", "ciudad", "pais"}

# Lista de campos obligatorios a nivel raíz (json)
CAMPOS_OBLIGATORIOS_JSON = {"version", "firma_digital"}

# ----------------------------
# Patrones para validaciones
# ----------------------------

CARGOS_LOWER = {c.lower() for c in CARGOS_VALIDOS}
ESTADOS_LOWER = {e.lower() for e in ESTADOS_VALIDOS}


# Lista global para errores
errores_sintacticos = []


# Verifica que un string tenga el formato correcto de email (básico).
def es_email_valido(texto: str) -> bool:
    if not isinstance(texto, str) or '@' not in texto:
        return False
    usuario, _, dominio = texto.partition('@')
    return usuario and '.' in dominio and dominio.rsplit('.', 1)[-1].isalpha()


# Verifica si una cadena es una URL válida con esquema http(s).
def es_url_valida(texto: str) -> bool:
    return isinstance(texto, str) and texto.startswith(('http://', 'https://')) and '.' in texto.split('//',1)[-1]


# Verifica si una cadena tiene el formato 'YYYY-MM-DD' con valores numéricos válidos.
def es_fecha_valida(texto: str) -> bool:
    if not isinstance(texto, str) or len(texto) != 10 or texto[4] != '-' or texto[7] != '-':
        return False
    a, m, d = texto.split('-')
    return (a.isdigit() and m.isdigit() and d.isdigit() and
            1900 <= int(a) <= 2099 and
            1 <= int(m) <= 12 and
            1 <= int(d) <= 31)
    
# =================================================================================================================================================================================================
# GRAMÁTICA Y FUNCIONES DEL PARSER (PLY)
# =================================================================================================================================================================================================

# Regla inicial del parser. Se encarga de encapsular todo el JSON.
# Genera el HTML final, añade advertencias si hay errores.
def p_expresion_SIGMA(p):
    'expresion_SIGMA : LBRACE json_atributos_nt RBRACE'
    ast, html = p[2]
    lexer.html_parcial = html  # Almacena HTML parcial

    # No se pone advertencia acá
    html_final = f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Equipos</title>
  <style>
    .equipo {{ border: 1px solid gray; padding: 20px; margin-bottom: 30px; }}
    .integrante, .proyecto {{ margin-left: 20px; }}
    table {{ border-collapse: collapse; margin: 10px 0; }}
    table, th, td {{ border: 1px solid #aaa; padding: 4px; }}
  </style>
</head>
<body>
{html}
</body>
</html>'''

    p[0] = (ast, html_final)


# Define la combinación posible de atributos de nivel raíz (equipos, versión, firma).
def p_json_atributos_nt(p):
    '''json_atributos_nt : equipos_nt COMMA version_nt COMMA firma_digital_nt
                         | equipos_nt COMMA firma_digital_nt COMMA version_nt
                         | version_nt COMMA equipos_nt COMMA firma_digital_nt
                         | version_nt COMMA firma_digital_nt COMMA equipos_nt
                         | firma_digital_nt COMMA equipos_nt COMMA version_nt
                         | firma_digital_nt COMMA version_nt COMMA equipos_nt
                         | equipos_nt COMMA version_nt
                         | equipos_nt COMMA firma_digital_nt
                         | version_nt COMMA equipos_nt
                         | firma_digital_nt COMMA equipos_nt
                         | equipos_nt'''
    ast = {}
    html = ""
    for item in p[1:]:
        if isinstance(item, tuple) and len(item) == 2:
            ast.update(item[0])
            html += item[1]
    p[0] = (ast, html)


# Valida y genera la entrada 'version'.
def p_version_nt(p):
    '''version_nt : VERSION COLON STRING
                  | VERSION COLON NULL'''
    p[0] = ({"version": p[3]}, f"<p><b>Versión:</b> {p[3]}</p>")


# Valida y genera la entrada 'firma_digital'.
def p_firma_digital_nt(p):
    '''firma_digital_nt : FIRMA_DIGITAL COLON STRING
                        | FIRMA_DIGITAL COLON NULL'''
    p[0] = ({"firma_digital": p[3]}, f"<p><b>Firma digital:</b> {p[3]}</p>")


# Lista de equipos: puede haber uno o varios.
def p_equipos_nt(p):
    'equipos_nt : EQUIPOS COLON LBRACKET equipo_lista_nt RBRACKET'
    lista_ast, lista_html = p[4]
    p[0] = ({"equipos": lista_ast}, "".join(lista_html))


# Lista de objetos equipo (manejo recursivo).
def p_equipo_lista_nt(p):
    '''equipo_lista_nt : equipo_nt
                       | equipo_nt COMMA equipo_lista_nt'''
    if len(p) == 2:
        p[0] = ([p[1][0]], [p[1][1]])
    else:
        asts, htmls = p[3]
        p[0] = ([p[1][0]] + asts, [p[1][1]] + htmls)


# Define un objeto "equipo", que se compone de sus atributos entre llaves.
def p_equipo_nt(p):
    'equipo_nt : LBRACE equipo_atributos_nt RBRACE'
    atributos, html = p[2]
    p[0] = (atributos, html)


# Objeto equipo con todos sus atributos posibles.
# Se permite omitir 'link' o 'direccion' según combinaciones válidas.
def p_equipo_atributos_nt(p):
    '''
    equipo_atributos_nt : nombre_equipo_nt COMMA identidad_equipo_nt COMMA direccion_nt COMMA link_nt COMMA carrera_nt COMMA asignatura_nt COMMA universidad_nt COMMA alianza_equipo_nt COMMA integrantes_nt COMMA proyectos_nt
                       | nombre_equipo_nt COMMA identidad_equipo_nt COMMA direccion_nt COMMA carrera_nt COMMA asignatura_nt COMMA universidad_nt COMMA alianza_equipo_nt COMMA integrantes_nt COMMA proyectos_nt
                       | nombre_equipo_nt COMMA identidad_equipo_nt COMMA link_nt COMMA carrera_nt COMMA asignatura_nt COMMA universidad_nt COMMA alianza_equipo_nt COMMA integrantes_nt COMMA proyectos_nt
                       | nombre_equipo_nt COMMA identidad_equipo_nt COMMA carrera_nt COMMA asignatura_nt COMMA universidad_nt COMMA alianza_equipo_nt COMMA integrantes_nt COMMA proyectos_nt
    '''
    atributos = {}
    html = '<div class="equipo">'
    for item in p[1:]:
        if isinstance(item, tuple) and len(item) == 2:
            atributos.update(item[0])
            html += item[1]
    html += '</div>'
    p[0] = (atributos, html)


# Campo obligatorio "nombre_equipo"
def p_nombre_equipo_nt(p):
    'nombre_equipo_nt : NOMBRE_EQUIPO COLON STRING'
    valor = p[3]
    verificar_valor_obligatorio("nombre_equipo", valor, "equipo")
    p[0] = ({"nombre_equipo": valor}, f"<h2>{valor}</h2>")


# Campo obligatorio "nombre_equipo"
def p_alianza_equipo_nt(p):
    'alianza_equipo_nt : ALIANZA_EQUIPO COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'alianza_equipo' no puede estar vacío.")
    p[0] = ({"alianza_equipo": p[3]}, f"<p><b>Alianza:</b> {p[3]}</p>")


# Campo opcional "identidad_equipo" como URL de imagen
def p_identidad_equipo_nt(p):
    '''identidad_equipo_nt : IDENTIDAD_EQUIPO COLON URL
                           | IDENTIDAD_EQUIPO COLON STRING'''
    if not p[3] or str(p[3]).strip() == "":
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'identidad_equipo' no puede estar vacío.")
    p[0] = ({"identidad_equipo": p[3]}, f"<p><b>Identidad:</b> <img src='{p[3]}' width='100'></p>")



# Dirección completa con los 3 campos obligatorios en cualquier orden.
def p_direccion_nt_completa(p):
    '''
    direccion_nt : DIRECCION COLON LBRACE calle_nt COMMA ciudad_nt COMMA pais_nt RBRACE
                 | DIRECCION COLON LBRACE calle_nt COMMA pais_nt COMMA ciudad_nt RBRACE
                 | DIRECCION COLON LBRACE ciudad_nt COMMA calle_nt COMMA pais_nt RBRACE
                 | DIRECCION COLON LBRACE ciudad_nt COMMA pais_nt COMMA calle_nt RBRACE
                 | DIRECCION COLON LBRACE pais_nt COMMA calle_nt COMMA ciudad_nt RBRACE
                 | DIRECCION COLON LBRACE pais_nt COMMA ciudad_nt COMMA calle_nt RBRACE
    '''
    dir_dict = {**p[4][0], **p[6][0], **p[8][0]}
    for campo, valor in dir_dict.items():
        if valor is None or valor.strip() == "":
            raise SyntaxError(f"[ERROR SINTÁCTICO] Campo '{campo}' no puede estar vacío ni ser null en la dirección.")
    direccion_str = f"{dir_dict['calle']}, {dir_dict['ciudad']}, {dir_dict['pais']}"
    p[0] = ({"direccion": dir_dict}, f"<p><b>Dirección:</b> {direccion_str}</p>")



# Dirección vacía o nula (aceptada como válida).
def p_direccion_nt_valida_vacia(p):
    '''
    direccion_nt : DIRECCION COLON NULL
                 | DIRECCION COLON STRING
    '''
    valor = p[3]
    # STRING solo es válido si está vacío
    if isinstance(valor, str) and valor.strip() != "":
        errores_sintacticos.append(f"[ERROR SINTÁCTICO] La clave 'direccion' contiene un valor de tipo cadena no vacío. Solo se acepta \"\".")
    texto = "sin especificar" if valor in (None, "", {}) else valor
    p[0] = ({"direccion": valor}, f"<p><b>Dirección:</b> {texto}</p>")



# Dirección incompleta (falta alguno de los 3 subcampos).
def p_direccion_nt_incompleta(p):
    '''
    direccion_nt : DIRECCION COLON LBRACE direccion_con_campos RBRACE
    '''
    campos = p[4][0]
    html = p[4][1]
    if len(campos) < 3:
        faltantes = [c for c in ["calle", "ciudad", "pais"] if c not in campos]
        errores_sintacticos.append(
            f"[ERROR SINTÁCTICO] La clave 'direccion' está incompleta. Faltan: {', '.join(faltantes)}"
        )
    p[0] = ({"direccion": campos}, html)


# Conjunto parcial de campos de dirección (mínimo 1, máximo 2)
# Solo se aceptan combinaciones válidas (e.g., calle + ciudad, etc.)
def p_direccion_con_campos(p):
    '''
    direccion_con_campos : calle_nt
                         | ciudad_nt
                         | pais_nt
                         | calle_nt COMMA ciudad_nt
                         | calle_nt COMMA pais_nt
                         | ciudad_nt COMMA pais_nt
    '''
    campos = {}
    html = ""
    for i in range(1, len(p), 2):  # saltar las comas
        if isinstance(p[i], tuple):
            campos.update(p[i][0])
            html += p[i][1]
    p[0] = (campos, html)



# Variante de objeto 'direccion' con error de estructura.
def p_direccion_nt_error(p):
    '''direccion_nt : DIRECCION COLON LBRACE error RBRACE'''
    errores_sintacticos.append(
        "[ERROR SINTÁCTICO] La clave 'direccion' está presente pero su estructura es incorrecta. Debe incluir 'calle', 'ciudad' y 'pais' (sin valores vacíos ni null) en cualquier orden."
    )
    p[0] = ({}, "")


# Dirección vacía explícita: se acepta como válida pero sin información
def p_direccion_nt_objeto_vacio(p):
    '''direccion_nt : DIRECCION COLON LBRACE RBRACE'''
    p[0] = ({"direccion": {}}, "<p><b>Dirección:</b> sin especificar</p>")


# Campo obligatorio "calle" con validación de valor no vacío
def p_calle_nt(p):
    'calle_nt : CALLE COLON STRING'
    if p[3].strip() == "":
        raise SyntaxError("[ERROR SINTÁCTICO] El campo 'calle' no puede estar vacío.")
    p[0] = ({"calle": p[3]}, "")


# Campo obligatorio "ciudad" con validación de valor no vacío
def p_ciudad_nt(p):
    'ciudad_nt : CIUDAD COLON STRING'
    if p[3].strip() == "":
        raise SyntaxError("[ERROR SINTÁCTICO] El campo 'ciudad' no puede estar vacío.")
    p[0] = ({"ciudad": p[3]}, "")


# Campo obligatorio "pais" con validación de valor no vacío
def p_pais_nt(p):
    'pais_nt : PAIS COLON STRING'
    if p[3].strip() == "":
        raise SyntaxError("[ERROR SINTÁCTICO] El campo 'pais' no puede estar vacío.")
    p[0] = ({"pais": p[3]}, "")


# Campo opcional "link": puede venir como URL, null o vacío
def p_link_nt(p):
    '''link_nt : LINK COLON URL
               | LINK COLON NULL
               | LINK COLON STRING'''
    p[0] = ({"link": p[3]}, f"<p><b>Link:</b> <a href='{p[3]}'>{p[3]}</a></p>")


# Campo obligatorio "carrera" (nombre libre)
def p_carrera_nt(p):
    'carrera_nt : CARRERA COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'carrera' no puede estar vacío.")
    p[0] = ({"carrera": p[3]}, f"<p><b>Carrera:</b> {p[3]}</p>")


# Campo obligatorio "asignatura"
def p_asignatura_nt(p):
    'asignatura_nt : ASIGNATURA COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'asignatura' no puede estar vacío.")
    p[0] = ({"asignatura": p[3]}, f"<p><b>Asignatura:</b> {p[3]}</p>")


# Campo obligatorio "universidad_regional"
def p_universidad_nt(p):
    'universidad_nt : UNIVERSIDAD_REGIONAL COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'universidad_regional' no puede estar vacío.")
    p[0] = ({"universidad_regional": p[3]}, f"<p><b>Universidad:</b> {p[3]}</p>")


# =================================================================================================================================================================================================
# INTEGRANTES
# =================================================================================================================================================================================================

# Lista de integrantes y HTML en <ul>
def p_integrantes_nt(p):
    'integrantes_nt : INTEGRANTES COLON LBRACKET integrante_lista_nt RBRACKET'
    lista_ast, lista_html = p[4]
    html = "<h3>Integrantes</h3><ul>" + ''.join(lista_html) + "</ul>"
    lexer.html_parcial += html  # ← esto lo acumula progresivamente
    p[0] = ({'integrantes': lista_ast}, html)


# Lista recursiva de objetos integrante.
def p_integrante_lista_nt(p):
    '''integrante_lista_nt : integrante_nt
                           | integrante_nt COMMA integrante_lista_nt'''
    if len(p) == 2:
        p[0] = ([p[1][0]], [p[1][1]])
    else:
        ast_list, html_list = p[3]
        p[0] = ([p[1][0]] + ast_list, [p[1][1]] + html_list)


# Atributos permitidos del integrante (edad es opcional).
def p_integrante_nt(p):
    'integrante_nt : LBRACE integrante_atributos_nt RBRACE'
    p[0] = p[2]


# Conjunto de claves permitidas dentro de cada integrante
# La edad es opcional. Se generan los atributos y su HTML.
def p_integrante_atributos_nt(p):
    '''
    integrante_atributos_nt : nombre_integrante_nt COMMA edad_nt COMMA cargo_nt COMMA foto_nt COMMA email_nt COMMA habilidades_nt COMMA salario_nt COMMA activo_nt
                            | nombre_integrante_nt COMMA cargo_nt COMMA foto_nt COMMA email_nt COMMA habilidades_nt COMMA salario_nt COMMA activo_nt
    '''
    integrante = {}
    html = '<li class="integrante">'
    # Va de a 2 porque alternan tokens y comas
    for i in range(1, len(p), 2):
        item = p[i]
        if isinstance(item, tuple) and len(item) == 2:
            integrante.update(item[0])
            html += item[1]
        else:
            print(f"[DEBUG] Item inválido en p[{i}] (integrante_atributos_nt):", item)
    html += "</li>"
    p[0] = (integrante, html)


# Campo obligatorio "nombre"
def p_nombre_integrante_nt(p):
    'nombre_integrante_nt : NOMBRE COLON STRING'
    p[0] = ({"nombre": p[3]}, f"<b>Nombre:</b> {p[3]}<br>")


# Campo opcional "edad" (puede venir como entero, null o vacío)
def p_edad_nt(p):
    '''edad_nt : EDAD COLON INTEGER
               | EDAD COLON NULL
               | EDAD COLON STRING'''

    # Caso correcto
    p[0] = ({"edad": p[3]}, f"<b>Edad:</b> {p[3]}<br>")


# Manejo de error si la edad se ingresa como decimal
def p_edad_err_decimal(p):
    'edad_nt : EDAD COLON FLOAT'
    errores_sintacticos.append(
        f"[ERROR SINTÁCTICO] Edad inválida '{p[3]}': debe ser un número entero sin decimales."
    )
    # Devolvemos algo neutro para AST
    p[0] = ({"edad": None}, "<b>Edad:</b> None<br>")
    

# Campo "cargo": restringido a valores predefinidos mediante tokens
def p_cargo_nt(p):
    '''cargo_nt : CARGO COLON PRODUCT_ANALYST
                | CARGO COLON PROJECT_MANAGER
                | CARGO COLON UX_DESIGNER
                | CARGO COLON MARKETING
                | CARGO COLON DEVELOPER
                | CARGO COLON DEVOPS
                | CARGO COLON DB_ADMIN'''
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'cargo' en integrante no puede estar vacío.")
    p[0] = ({"cargo": p[3]}, f"<b>Cargo:</b> {p[3]}<br>")


# Campo obligatorio "foto": debe ser una URL válida
def p_foto_nt(p):
    'foto_nt : FOTO COLON URL'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'foto' en integrante no puede estar vacío.")
    p[0] = ({"foto": p[3]}, f"<b>Foto:</b> <img src='{p[3]}' width='80'><br>")
    

# Email sin comillas (token tipo EMAIL)
def p_email_nt_unquoted(p):
    'email_nt : EMAIL_KEY COLON EMAIL'
    raw = p[3]
    msg = validar_email(raw)
    if msg:
        errores_sintacticos.append(f"[ERROR SINTÁCTICO] Email inválido '{raw}': {msg}.")
        ast_email = None
    else:
        ast_email = raw
    p[0] = ({"email": ast_email}, f"<b>Email:</b> {raw}<br>")


# Email entre comillas (token STRING)
def p_email_nt_quoted(p):
    'email_nt : EMAIL_KEY COLON STRING'
    raw = p[3]
    msg = validar_email(raw)
    if msg:
        errores_sintacticos.append(f"[ERROR SINTÁCTICO] Email inválido '{raw}': {msg}.")
        ast_email = None
    else:
        ast_email = raw
    p[0] = ({"email": ast_email}, f"<b>Email:</b> {raw}<br>")


# Campo "habilidades": actualmente se maneja como un string plano (lista con un solo ítem)
def p_habilidades_nt(p):
    'habilidades_nt : HABILIDADES COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'habilidades' en integrante no puede estar vacío.")
    p[0] = ({"habilidades": [p[3]]}, f"<b>Habilidades:</b> {p[3]}<br>")


# Campo obligatorio "salario": puede ser float o int
def p_salario_nt(p):
    '''salario_nt : SALARIO COLON FLOAT
                  | SALARIO COLON INTEGER'''
    if p[3] is None:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'salario' en integrante no puede ser null.")
    p[0] = ({"salario": p[3]}, f"<b>Salario:</b> {p[3]}<br>")


# Campo obligatorio "activo": valor booleano
def p_activo_nt(p):
    'activo_nt : ACTIVO COLON BOOL'
    if p[3] is None:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'activo' en integrante no puede ser null.")
    estado = "Sí" if p[3] else "No"
    p[0] = ({"activo": p[3]}, f"<b>Activo:</b> {p[3]}<br>")


# =================================================================================================================================================================================================
# PROYECTOS Y TAREAS
# =================================================================================================================================================================================================


# Lista de proyectos obligatorio.
def p_proyectos_nt(p):
    'proyectos_nt : PROYECTOS COLON LBRACKET proyecto_lista_nt RBRACKET'
    if isinstance(p[4], tuple) and len(p[4]) == 2:
        lista_ast, lista_html = p[4]
    else:
        lista_ast = p[4]
        lista_html = ["<li>Error generando proyecto</li>"]

    html = "<h3>Proyectos</h3><ul>" + ''.join(lista_html) + "</ul>"
    p[0] = ({"proyectos": lista_ast}, html)


# Atributos obligatorios y validaciones de proyecto.
def p_proyecto_lista_nt(p):
    '''proyecto_lista_nt : proyecto_nt
                         | proyecto_nt COMMA proyecto_lista_nt'''
    if len(p) == 2:
        p[0] = ([p[1][0]], [p[1][1]])  # ✅ p[1] debe ser (dict, html)
    else:
        asts, htmls = p[3]
        p[0] = ([p[1][0]] + asts, [p[1][1]] + htmls)


# Define un objeto "proyecto" como estructura con llaves
def p_proyecto_nt(p):
    'proyecto_nt : LBRACE proyecto_atributos_nt RBRACE'
    p[0] = p[2]  # proyecto_atributos_nt devuelve (dict, html)


# Atributos del proyecto, se validan fechas obligatorias y se genera HTML
def p_proyecto_atributos_nt(p):
    '''proyecto_atributos_nt : nombre_proyecto_nt COMMA estado_kv COMMA resumen_nt COMMA tareas_nt COMMA fecha_inicio_nt COMMA fecha_fin_nt COMMA video_nt COMMA conclusion_nt'''
    proyecto = {}
    html = '<li class="proyecto">'
    
    for i in range(1, len(p), 2):  # solo los índices impares, ignora las comas
        item = p[i]
        if isinstance(item, tuple) and len(item) == 2:
            proyecto.update(item[0])
            html += item[1]
        else:
            print(f"[DEBUG] Item inválido en p[{i}] (proyecto_atributos_nt):", item)

    # Validación de fechas obligatorias del PROYECTO
    campos_obligatorios = ["fecha_inicio", "fecha_fin"]
    faltantes = []

    for campo in campos_obligatorios:
        if campo not in proyecto or proyecto[campo] in ("", None, "null", "Null", "NULL", "Sin fecha"):
            faltantes.append(campo)

    if faltantes:
        errores_sintacticos.append(f"[ERROR SINTÁCTICO] En el proyecto faltan los campos obligatorios: {', '.join(faltantes)}")
    
    html += "</li>"
    p[0] = (proyecto, html)


# Campo obligatorio "nombre"
def p_nombre_proyecto_nt(p):
    'nombre_proyecto_nt : NOMBRE COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'nombre' en proyecto no puede estar vacío.")
    p[0] = ({"nombre": p[3]}, f"<b>Nombre:</b> {p[3]}<br>")


# Campo obligatorio "estado", con valor restringido
def p_estado_kv(p):
    'estado_kv : ESTADOO COLON estado_val'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'estado' en proyecto no puede estar vacío.")
    p[0] = ({"estado": p[3]}, f"<b>Estado:</b> {p[3]}<br>")


# Valores válidos para "estado"
def p_estado_val(p):
    '''estado_val : TO_DO
                  | IN_PROGRESS
                  | CANCELED
                  | DONE
                  | ON_HOLD'''
    p[0] = p[1]


# Campo obligaotorio "resumen"
def p_resumen_nt(p):
    'resumen_nt : RESUMEN COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'resumen' en proyecto no puede estar vacío.")
    p[0] = ({"resumen": p[3]}, f"<b>Resumen:</b> {p[3]}<br>")


# Campo obligatorio "fecha_inicio" / se añade la posibilidad de null y vacio para las tareas (no proyectos)
def p_fecha_inicio_nt(p):
    '''fecha_inicio_nt : FECHA_INICIO COLON DATE
                       | FECHA_INICIO COLON NULL
                       | FECHA_INICIO COLON STRING'''
    valor = p[3] if p[3] is not None else 'Sin fecha'
    p[0] = ({"fecha_inicio": p[3]}, f"<b>Fecha inicio:</b> {valor}<br>")


# Campo obligatorio "fecha_fin" / se añade la posibilidad de null y vacio para las tareas (no proyectos)
def p_fecha_fin_nt(p):
    '''fecha_fin_nt : FECHA_FIN COLON DATE
                    | FECHA_FIN COLON NULL
                    | FECHA_FIN COLON STRING'''
                    
    valor = p[3] if p[3] is not None else 'Sin fecha'
    p[0] = ({"fecha_fin": p[3]}, f"<b>Fecha fin:</b> {valor}<br>")


# Campo obligatorio "video"
def p_video_nt(p):
    'video_nt : VIDEO COLON URL'
    valor = p[3]
    if valor == 'null':
        html = "Sin video"
    else:
        html = f'<a href="{valor}" target="_blank">{valor}</a>'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'video' en proyecto no puede estar vacío.")
    p[0] = ({"video": valor}, f"<b>Video:</b> {html}<br>")


# Campo obligatorio "conclusion"
def p_conclusion_nt(p):
    'conclusion_nt : CONCLUSION COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'conclusion' en proyecto no puede estar vacío.")
    p[0] = ({"conclusion": p[3]}, f"<b>Conclusión:</b> {p[3]}<br>")


# =================================================================================================================================================================================================
# TAREAS
# =================================================================================================================================================================================================

# Lista de tareas con generación de tabla HTML.
def p_tareas_nt(p):
    'tareas_nt : TAREAS COLON LBRACKET tarea_lista_nt RBRACKET'
    filas = []
    for item in p[4]:
        # item == ((dict, html), "")
        tupla_tarea, _ = item
        tarea_dict, _ = tupla_tarea
        filas.append(
          f"<tr>"
          f"<td>{tarea_dict['nombre']}</td>"
          f"<td>{tarea_dict['estado']}</td>"
          f"<td>{tarea_dict['resumen']}</td>"
          f"<td>{tarea_dict.get('fecha_inicio','')}</td>"
          f"<td>{tarea_dict.get('fecha_fin','')}</td>"
          f"</tr>"
        )
    tabla = (
      "<h4>Tareas</h4>"
      "<table>"
      "<thead><tr>"
        "<th>Nombre</th><th>Estado</th><th>Resumen</th><th>Fecha inicio</th><th>Fecha fin</th>"
      "</tr></thead>"
      "<tbody>"
      + "".join(filas) +
      "</tbody>"
      "</table>"
    )
    # extraigo también bien el AST
    ast_list = [item[0][0] for item in p[4]]
    p[0] = ({"tareas": ast_list}, tabla)


# Lista de tareas (1 o más)
def p_tarea_lista_nt(p):
    '''tarea_lista_nt : tarea_nt
                      | tarea_nt COMMA tarea_lista_nt'''
    if len(p) == 2:
        p[0] = [p[1]]  # ya es (dict, html)
    else:
        p[0] = [p[1]] + p[3]
        

# Objeto "tarea"
def p_tarea_nt(p):
    'tarea_nt : LBRACE tarea_atributos_nt RBRACE'
    p[0] = (p[2], "")
    
    
# Tarea con combinaciones válidas para nombre, resumen y estado en distintos órdenes.
def p_tarea_atributos_nt(p):
    '''
    tarea_atributos_nt : tarea_nombre_nt COMMA estado_kv COMMA tarea_resumen_nt
                      | tarea_nombre_nt COMMA tarea_resumen_nt COMMA estado_kv
                      | estado_kv COMMA tarea_nombre_nt COMMA tarea_resumen_nt
                      | estado_kv COMMA tarea_resumen_nt COMMA tarea_nombre_nt
                      | tarea_resumen_nt COMMA tarea_nombre_nt COMMA estado_kv
                      | tarea_resumen_nt COMMA estado_kv COMMA tarea_nombre_nt

                      | tarea_nombre_nt COMMA estado_kv COMMA tarea_resumen_nt COMMA fecha_inicio_nt
                      | tarea_nombre_nt COMMA tarea_resumen_nt COMMA estado_kv COMMA fecha_inicio_nt
                      | estado_kv COMMA tarea_nombre_nt COMMA tarea_resumen_nt COMMA fecha_inicio_nt
                      | estado_kv COMMA tarea_resumen_nt COMMA tarea_nombre_nt COMMA fecha_inicio_nt
                      | tarea_resumen_nt COMMA tarea_nombre_nt COMMA estado_kv COMMA fecha_inicio_nt
                      | tarea_resumen_nt COMMA estado_kv COMMA tarea_nombre_nt COMMA fecha_inicio_nt

                      | tarea_nombre_nt COMMA estado_kv COMMA tarea_resumen_nt COMMA fecha_inicio_nt COMMA fecha_fin_nt
                      | tarea_nombre_nt COMMA tarea_resumen_nt COMMA estado_kv COMMA fecha_inicio_nt COMMA fecha_fin_nt
                      | estado_kv COMMA tarea_nombre_nt COMMA tarea_resumen_nt COMMA fecha_inicio_nt COMMA fecha_fin_nt
                      | estado_kv COMMA tarea_resumen_nt COMMA tarea_nombre_nt COMMA fecha_inicio_nt COMMA fecha_fin_nt
                      | tarea_resumen_nt COMMA tarea_nombre_nt COMMA estado_kv COMMA fecha_inicio_nt COMMA fecha_fin_nt
                      | tarea_resumen_nt COMMA estado_kv COMMA tarea_nombre_nt COMMA fecha_inicio_nt COMMA fecha_fin_nt

                      | tarea_nombre_nt COMMA estado_kv COMMA tarea_resumen_nt COMMA fecha_fin_nt
                      | tarea_nombre_nt COMMA tarea_resumen_nt COMMA estado_kv COMMA fecha_fin_nt
                      | estado_kv COMMA tarea_nombre_nt COMMA tarea_resumen_nt COMMA fecha_fin_nt
                      | estado_kv COMMA tarea_resumen_nt COMMA tarea_nombre_nt COMMA fecha_fin_nt
                      | tarea_resumen_nt COMMA tarea_nombre_nt COMMA estado_kv COMMA fecha_fin_nt
                      | tarea_resumen_nt COMMA estado_kv COMMA tarea_nombre_nt COMMA fecha_fin_nt
    '''
    tarea = {}
    html = "<div class='tarea'>"
    for item in p[1:]:
        if isinstance(item, dict):
            tarea.update(item)
        elif isinstance(item, tuple) and len(item) == 2:
            tarea.update(item[0])
            html += item[1]
    html += "</div>"
    p[0] = (tarea, html)


# Subcampo "nombre" de una tarea
def p_tarea_nombre_nt(p):
    'tarea_nombre_nt : NOMBRE COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'nombre' en integrante no puede estar vacío.")
    p[0] = {"nombre": p[3]}


# Subcampo "resumen" de una tarea
def p_tarea_resumen_nt(p):
    'tarea_resumen_nt : RESUMEN COLON STRING'
    if not p[3]:
        errores_sintacticos.append("[ERROR SINTÁCTICO] El campo 'resumen' en tarea no puede estar vacío.")
    p[0] = {"resumen": p[3]}


# Calcula la columna de un token dado el texto original, usado para el manejo de errores btw
def calcular_columna(input_text, token):
    ultima = input_text.rfind('\n', 0, token.lexpos)
    return token.lexpos - (ultima + 1)


# --------------------------------------------
# Función: p_error(p)
# --------------------------------------------
# Esta función se ejecuta automáticamente cuando se encuentra un error durante el análisis.
# Además de reportar el token inesperado, incluye un sistema de sugerencias inteligente:
#
# 1. Si el token parece ser un estado inválido ("In progess", "too doo", etc.),
#    se sugiere el valor correcto más parecido y se muestra la lista completa de estados válidos.
#
# 2. Si el token parece un cargo mal escrito ("devloper", "ux desiner", etc.),
#    también se sugiere la corrección más cercana y se muestran todos los cargos válidos.
#
# Esto se logra utilizando la función get_close_matches() de la biblioteca estándar `difflib`,
# que permite encontrar strings similares sin usar librerías externas automáticas (como regex, json, pydantic, etc.).
# 
# Se mantiene así la validación manual exigida por la consigna, pero se mejora enormemente la experiencia del usuario.

from difflib import get_close_matches # Importacion de la biblioteca para mejorar la experiencia del usuario y unicamente sugerir un cambio en caso de que este mal escrito
# El matcheo, tokenizacion, control y demas se realiza de manera manual a travez del lexer y parser y las reglas de la gramatica libre de contexto definida

def p_error(p):
    if p:
        col = calcular_columna(p.lexer.lexdata, p)
        valor = str(p.value).strip()
        mensaje = f"[ERROR Sintáctico] Línea {p.lineno}, Col {col}: token inesperado '{valor}'"

        sugerencia = ""
        val_lower = valor.lower()

        # Solo aplicar sugerencias si el token es un STRING (los estados/cargos vienen como STRING)
        if p.type == "STRING":
            # Recomendaciones sobre estados
            if val_lower not in ESTADOS_LOWER:
                match_estado = get_close_matches(val_lower, ESTADOS_LOWER, n=1)
                if match_estado:
                    sugerencia += f"\n→ ¿Quisiste decir '{match_estado[0].title()}'?"
                if match_estado:
                    sugerencia += f"\n→ Los únicos estados válidos son: {', '.join(sorted(ESTADOS_VALIDOS))}"

            # Recomendaciones sobre cargos
            if val_lower not in [c.lower() for c in CARGOS_VALIDOS]:
                match_cargo = get_close_matches(val_lower, [c.lower() for c in CARGOS_VALIDOS], n=1)
                if match_cargo:
                    sugerencia += f"\n→ ¿Quisiste decir '{match_cargo[0].title()}'?"
                if match_cargo:
                    sugerencia += f"\n→ Los únicos cargos válidos son: {', '.join(sorted(CARGOS_VALIDOS))}"

        mensaje += sugerencia
        print(mensaje)
        errores_sintacticos.append(mensaje)
    else:
        mensaje = "[ERROR] Fin de archivo inesperado"
        print(mensaje)
        errores_sintacticos.append(mensaje)
        
# Se construye el parser con la regla inicial SIGMA
parser = yacc.yacc(start='expresion_SIGMA')


# =================================================================================================================================================================================================
# VALIDACIONES POST-PARSEO
# =================================================================================================================================================================================================

def verificar_valor_obligatorio(campo, valor, contexto=""):
    if valor is None or (isinstance(valor, str) and valor.strip() == ""):
        errores_sintacticos.append(
            f"[ERROR SINTÁCTICO] El campo obligatorio '{campo}'{f' en {contexto}' if contexto else ''} no puede estar vacío ni ser null."
        )

# Función auxiliar que valida estructura de email sin usar librerías externas
# Devuelve mensaje de error personalizado o None si es válido
def validar_email(raw: str) -> str | None:
    """
    Valida un email y devuelve un mensaje de error o None si es válido.
    """
    # 1. Debe haber exactamente un '@'
    if raw.count("@") == 0:
        return "falta el carácter '@'"
    if raw.count("@") > 1:
        return "contiene más de un carácter '@'"

    usuario, dominio = raw.split("@", 1)

    # 2. Partes no vacías
    if not usuario:
        return "la parte antes de '@' está vacía"
    if not dominio:
        return "la parte después de '@' está vacía"

    # 3. No permitir '..' en usuario ni en dominio
    if ".." in usuario:
        return "la parte antes de '@' contiene puntos consecutivos '..'"
    if ".." in dominio:
        return "la parte después de '@' contiene puntos consecutivos '..'"

    # 4. Dominio con al menos un punto y sufijo válido
    if "." not in dominio:
        return "el dominio debe contener al menos un punto (p.ej. 'dominio.com')"
    sufijo = dominio.rsplit(".", 1)[-1]
    if not sufijo.isalpha():
        return f"el sufijo de dominio '{sufijo}' no es válido (solo letras)"

    return None


# Validación manual de valores de 'estado' en proyectos y tareas dentro del AST generado por el parser.
# No utiliza librerías externas. Se asegura que cada 'estado' esté entre los permitidos (ESTADOS_VALIDOS) definidos previamente al inicio del .py,
# Y agrega errores personalizados si encuentra valores inválidos. También normaliza la capitalización.
def validar_cargos_estados(tree):
    """Recorre el AST y añade errores si encuentra valores inválidos."""
    equipos = tree.get('equipos', [])
    for eq in equipos:
        if isinstance(eq, tuple):
            eq = eq[0]  # solo el AST

        nombre_eq = eq.get('nombre_equipo', '<sin nombre>')

        # proyectos
        for pidx, pr in enumerate(eq.get('proyectos', []), start=1):
            if isinstance(pr, tuple):
                pr = pr[0]

            raw_estado = pr.get('estado')
            if raw_estado is None or raw_estado.lower() not in ESTADOS_LOWER:
                errores_sintacticos.append(
                    f"[ERROR SINTÁCTICO] Proyecto #{pidx} en '{nombre_eq}': estado inválido '{raw_estado}'. "
                    f"Debe ser uno de {sorted(ESTADOS_VALIDOS)}."
                )
                pr['estado'] = None
            else:
                pr['estado'] = next(e for e in ESTADOS_VALIDOS if e.lower() == raw_estado.lower())

            # tareas
            for tidx, ta in enumerate(pr.get('tareas', []), start=1):
                if isinstance(ta, tuple):
                    ta = ta[0]

                raw_t = ta.get('estado')
                if raw_t is None or raw_t.lower() not in ESTADOS_LOWER:
                    errores_sintacticos.append(
                        f"[ERROR SINTÁCTICO] Tarea #{tidx} en proyecto '{pr.get('nombre','<sin nombre>')}': "
                        f"estado inválido '{raw_t}'. Debe ser uno de {sorted(ESTADOS_VALIDOS)}."
                    )
                    ta['estado'] = None
                else:
                    ta['estado'] = next(e for e in ESTADOS_VALIDOS if e.lower() == raw_t.lower())


# Validaciones adicionales para formato de email, URL y fechas.
def validar_formatos(tree):
    equipos = tree.get("equipos", [])

    for eq in equipos:
        if isinstance(eq, tuple):
            eq = eq[0]

        # ── link del equipo ──
        link = eq.get("link")
        if link and not es_url_valida(link):
            errores_sintacticos.append(
                f"[ERROR SINTÁCTICO] Equipo '{eq.get('nombre_equipo','<sin nombre>')}': link inválido '{link}'."
            )

        # ── integrantes ──
        for idx, ing in enumerate(eq.get("integrantes", []), 1):
            if isinstance(ing, tuple):
                ing = ing[0]

            mail = ing.get("email")
            if mail and not es_email_valido(mail):
                errores_sintacticos.append(
                    f"[ERROR SINTÁCTICO] Integrante #{idx} en '{eq.get('nombre_equipo','<sin nombre>')}': "
                    f"email inválido '{mail}'."
                )

            foto = ing.get("foto")
            if foto and not es_url_valida(foto):
                errores_sintacticos.append(
                    f"[ERROR SINTÁCTICO] Integrante #{idx} en '{eq.get('nombre_equipo','<sin nombre>')}': "
                    f"URL de foto inválida '{foto}'."
                )

        # ── proyectos ──
        for pidx, pr in enumerate(eq.get("proyectos", []), 1):
            if isinstance(pr, tuple):
                pr = pr[0]

            # fechas y video del proyecto
            for campo in ("fecha_inicio", "fecha_fin"):
                fecha = pr.get(campo)
                if fecha and not es_fecha_valida(fecha):
                    errores_sintacticos.append(
                        f"[ERROR SINTÁCTICO] Proyecto #{pidx} en '{eq.get('nombre_equipo','<sin nombre>')}': "
                        f"{campo} inválida '{fecha}'."
                    )

            video = pr.get("video")
            if video and not es_url_valida(video):
                errores_sintacticos.append(
                    f"[ERROR SINTÁCTICO] Proyecto #{pidx} en '{eq.get('nombre_equipo','<sin nombre>')}': "
                    f"URL de video inválida '{video}'."
                )

            # ── tareas ──
            for tidx, ta in enumerate(pr.get("tareas", []), 1):
                if isinstance(ta, tuple):
                    ta = ta[0]

                for campo in ("fecha_inicio", "fecha_fin"):
                    fecha = ta.get(campo)
                    if fecha and not es_fecha_valida(fecha):
                        errores_sintacticos.append(
                            f"[ERROR SINTÁCTICO] Tarea #{tidx} en proyecto '{pr.get('nombre','<sin nombre>')}': "
                            f"{campo} inválida '{fecha}'."
                        )


# =================================================================================================================================================================================================
# FUNCIONES DE PRETTY PRINT Y HTML
# =================================================================================================================================================================================================

# Muestra el árbol de forma indentada para facilitar la lectura.
def pretty_print_tree(tree, indent=0):
    result = ""
    if isinstance(tree, dict):
        for k, v in tree.items():
            result += '  ' * indent + f"{k}:\n"
            result += pretty_print_tree(v, indent + 1)
    elif isinstance(tree, list):
        if all(isinstance(item, tuple) and len(item) == 2 for item in tree):
            for k, v in tree:
                result += '  ' * indent + f"{k}:\n"
                result += pretty_print_tree(v, indent + 1)
        else:
            for i, item in enumerate(tree):
                result += '  ' * indent + f"- [{i}]\n"
                result += pretty_print_tree(item, indent + 1)
    else:
        result += '  ' * indent + str(tree) + "\n"
    return result


# BIBLIOTECA PARA DECORAR LA PREVISUALIZACION DEL HTML GENERADO EN LA SECCION DE ANALIZAR UNICAMENTE
# SIMILAR AL PRETTY PRINT USADO EN EL ARBOL SINTACTICO, MERAMENTE VISUAL Y DECORATIVO
from html.parser import HTMLParser


# Esta clase embellece el HTML generado. No afecta al análisis.
class HTMLFormatter(HTMLParser):
    def __init__(self):
        super().__init__()
        self.result = []
        self.indent = 0
        self.newline = True

    def handle_starttag(self, tag, attrs):
        if self.newline:
            self.result.append("  " * self.indent)
        attr_str = " ".join(f'{k}="{v}"' for k, v in attrs)
        self.result.append(f"<{tag}{(' ' + attr_str) if attr_str else ''}>\n")
        self.indent += 1
        self.newline = True

    def handle_endtag(self, tag):
        self.indent -= 1
        self.result.append("  " * self.indent + f"</{tag}>\n")
        self.newline = True

    def handle_data(self, data):
        if data.strip():
            self.result.append("  " * self.indent + data.strip() + "\n")
            self.newline = True

def formatear_html(html: str) -> str:
    parser = HTMLFormatter()
    parser.feed(html)
    return "".join(parser.result)


# =================================================================================================================================================================================================
# TEMAS Y COLORES PARA LA INTERFAZ
# =================================================================================================================================================================================================

THEMES = {
    # Modo claro de interfáz
    "claro": {
        "bg": "#f5f6fa",
        "fg": "#222831",
        "btn": "#1976d2",
        "btn_hover": "#1565c0",
        "tab_bg": "white",
        "tab_fg": "#222831",
        "entry_bg": "white",
        "entry_fg": "#222831"
    },

    # Modo oscuro de interfáz
    "oscuro": {
        "bg": "#23272f",
        "fg": "#f5f6fa",
        "btn": "#3949ab",
        "btn_hover": "#283593",
        "tab_bg": "#2c313c",
        "tab_fg": "#f5f6fa",
        "entry_bg": "#23272f",
        "entry_fg": "#f5f6fa"
    }
}


# ================================================================================================================================================================================================
# FRONT END
# ================================================================================================================================================================================================

# Clase principal que define y organiza la UI.
# Desde aqui hasta el final practicamente el 80% del codigo es puramente front end
# Utilizando muchas funciones y atajos del Tkinter, Coloroma y demas para resaltar, decorar y embellecer la interfaz, botones y como se muestra al usuario final
# No cuenta con mucha logica realmente importante para el uso del parser y estudio de la materia, gran parte del mismo fue utilizando referencias de internet e inteligencia artificial
# =================================================================================================
# ANÁLISIS SIN INTERFAZ (reutilizado por la GUI, la línea de comandos y los tests)
# =================================================================================================

def analizar_texto(texto):
    """Corre el análisis léxico, sintáctico y semántico sobre `texto`.

    Devuelve un dict con: tokens, ast, html (fragmento traducido), html_final (documento
    completo con advertencias), errores_lexicos, errores_sintacticos y errores (ambos juntos).
    """
    global errores_sintacticos
    lexer.errores_lexicos.clear()
    errores_sintacticos.clear()

    lexer.html_parcial = ""  # evita arrastrar HTML de un análisis anterior

    # — Léxico —
    lexer.acumular_errores_lexicos = True
    lexer.lexer.lineno = 1
    lexer.lexer.input(texto)
    tokens = [(tok.type, str(tok.value), tok.lineno) for tok in lexer.lexer]

    # — Sintáctico —
    lexer.acumular_errores_lexicos = False
    lexer.lexer.lineno = 1
    lexer.lexer.input(texto)
    lexer.lexer.lexdata = texto  # NECESARIO para calcular columna y línea reales

    try:
        resultado = parser.parse(texto, lexer=lexer.lexer)
    except Exception as e:
        print("[EXCEPCIÓN] Durante el parseo:", e)
        resultado = None

    if resultado is not None:
        ast, html = resultado
        validar_cargos_estados(ast)
        validar_formatos(ast)
    else:
        ast = {}
        # ⚠️ aunque hubo error, intentar recuperar el HTML parcial acumulado
        html = lexer.html_parcial if hasattr(lexer, 'html_parcial') and lexer.html_parcial else ""

    # ✅ Unificamos los errores encontrados
    errores = lexer.errores_lexicos + errores_sintacticos

    # ⚠️ Mensaje de advertencia si hubo errores
    advertencia = ""
    if errores and "Se encontraron errores durante el análisis" not in html:
        advertencia = """
        <div style="color: red; font-weight: bold; padding: 10px; border: 2px solid red; background: #ffeaea;">
            ⚠️ Se encontraron errores durante el análisis. El HTML puede estar incompleto o contener información incorrecta...<br>
            <span style="font-weight: normal; color: #a10000;">Los mismos se detallan al pie de página.</span>
        </div>
        """

    # ✅ Armamos bloque HTML de errores
    errores_html = ""
    if errores:
        errores_html += """
        <div style="margin-top: 20px; padding: 10px; border: 1px solid #cc0000; background: #fff5f5;">
            <h3 style="color: #cc0000;">Detalles de los errores detectados:</h3>
        """

        if lexer.errores_lexicos:
            errores_html += "<h4 style='color: #b30000;'>Errores léxicos:</h4><ul>"
            for err in lexer.errores_lexicos:
                errores_html += f"<li>{err}</li>"
            errores_html += "</ul>"

        if errores_sintacticos:
            errores_html += "<h4 style='color: #b30000;'>Errores sintácticos:</h4><ul>"
            for err in errores_sintacticos:
                errores_html += f"<li>{err}</li>"
            errores_html += "</ul>"

        errores_html += "</div>"

    # ✅ HTML final completo con advertencia y errores incluidos
    html_final = f'''<!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Informe de Análisis - JSON TPI</title>
        <style>
            .equipo {{ border: 1px solid gray; padding: 20px; margin-bottom: 30px; }}
            .integrante, .proyecto {{ margin-left: 20px; }}
            table {{ border-collapse: collapse; margin: 10px 0; }}
            table, th, td {{ border: 1px solid #aaa; padding: 4px; }}
        </style>
    </head>
    <body>
        {advertencia}
        {html}
        {errores_html}
    </body>
    </html>'''

    return {
        "tokens": tokens,
        "ast": ast,
        "html": html,
        "html_final": html_final,
        "errores_lexicos": list(lexer.errores_lexicos),
        "errores_sintacticos": list(errores_sintacticos),
        "errores": list(errores),
    }


class ModernParserApp:
    def __init__(self, root):
        self.root = root
        self.theme = "claro"
        self.tokens_list = []
        self.setup_ui()
        self.apply_theme()

    # Actualiza el panel lateral izquierdo con los números de línea, simulando la apariencia de un editor de texto o IDE.
    # Esta funcionalidad facilita la lectura y depuración, ayudando al usuario a localizar errores rápidamente por línea.
    def actualizar_numeros_linea(self, event=None):
        self.line_numbers.config(state='normal')
        self.line_numbers.delete("1.0", tk.END)

        # Cantidad total de líneas reales
        total = int(self.text_input.index('end-1c').split('.')[0])

        # Es más simple volver a escribir todas las líneas
        numeros = "\n".join(str(i) for i in range(1, total + 1))

        self.line_numbers.insert("1.0", numeros)
        self.line_numbers.config(state='disabled')

        # Mantener alineado el yview (por si el llamado vino por keypress, etc.)
        first, _ = self.text_input.yview()
        self.line_numbers.yview_moveto(first)


    def _on_textscroll(self, first, last):
        # sincroniza barra y numeración cuando scrollea el Text
        self.line_numbers.yview_moveto(first)
        self.scrollbar.set(first, last)

    def _on_scrollbar(self, *args):
        # cuando movés el Scrollbar, mové ambos Text
        self.text_input.yview(*args)
        self.line_numbers.yview(*args)

    def _on_mousewheel(self, event):
        # sincroniza la rueda del mouse
        delta = -1 if event.delta > 0 else 1  # Windows; en Linux/Mac puede ser distinto
        self.text_input.yview_scroll(delta, "units")
        self.line_numbers.yview_scroll(delta, "units")
        return "break"

    def _resaltar_con_flag(self, event=None):
        self.resaltar_sintaxis()
        self.text_input.edit_modified(False)  # reiniciamos el flag de modificación

    # Aplica resaltado de sintaxis al contenido del campo de entrada, identificando claves, valores, números y símbolos JSON.
    # Mejora la estética y la experiencia del usuario, simulando el coloreado típico de un editor de código o IDE.
    def resaltar_sintaxis(self, event=None):
        texto = self.text_input.get("1.0", tk.END)

        # Borramos todas las etiquetas anteriores
        for tag in ["clave", "string", "numero", "boolnull", "simbolo"]:
            self.text_input.tag_remove(tag, "1.0", tk.END)

        # Patrones para cada tipo
        patrones = [
            (r'"[^"]*?"(?=\s*:)', "clave"),                    # Claves antes de ":"
            (r'(?<=:\s)"[^"]*?"', "string"),                   # Strings como valores
            (r'(?<=:\s)(-?\d+(\.\d+)?)', "numero"),            # Números
            (r'\b(true|false|null)\b', "boolnull"),            # Booleanos y null
            (r'[{}\[\]:,]', "simbolo")                         # símbolos JSON
        ]

        for patron, tag in patrones:
            for match in re.finditer(patron, texto):
                start = f"1.0 + {match.start()}c"
                end = f"1.0 + {match.end()}c"
                self.text_input.tag_add(tag, start, end)

        self.text_input.tag_configure("clave", foreground="#d73a49")      # rojo oscuro
        self.text_input.tag_configure("string", foreground="#032f62")     # azul
        self.text_input.tag_configure("numero", foreground="#005cc5")     # azul más claro
        self.text_input.tag_configure("boolnull", foreground="#6f42c1")   # violeta
        self.text_input.tag_configure("simbolo", foreground="#22863a")    # verde
 
    
    # Interfaz General y Principal
    def setup_ui(self):
        # Configuración de la ventana principal
        self.root.title("Analizador JSON - The Parsing Dead")
        self.root.geometry("1100x800")
        self.root.configure(bg=THEMES[self.theme]["bg"])
        pass

        # Menú para cambiar el tema (claro/oscuro)
        menubar = tk.Menu(self.root)
        tema_menu = tk.Menu(menubar, tearoff=0)
        tema_menu.add_command(label="Modo Claro", command=lambda: self.set_theme("claro"))
        tema_menu.add_command(label="Modo Oscuro", command=lambda: self.set_theme("oscuro"))
        menubar.add_cascade(label="Tema", menu=tema_menu)
        self.root.config(menu=menubar)
        pass

        # --- TÍTULO, SUBTÍTULO Y LEYENDA TPI ---
        title_frame = tk.Frame(self.root, bg=THEMES[self.theme]["bg"])
        title_frame.pack(pady=(10, 0))

        title = tk.Label(title_frame, text="🧩 Analizador JSON", font=("Segoe UI", 22, "bold"), bg=THEMES[self.theme]["bg"], fg=THEMES[self.theme]["fg"])
        title.pack(anchor="w")
        subtitle = tk.Label(title_frame, text="Sintaxis y Semántica de los Lenguajes", font=("Segoe UI", 13), bg=THEMES[self.theme]["bg"], fg=THEMES[self.theme]["fg"])
        subtitle.pack(anchor="center", pady=(0, 0), fill="x")

        grupo_label = tk.Label(
            title_frame,
            text="The Parsing Dead",
            font=("Segoe UI", 16, "bold", "italic"),
            bg=THEMES[self.theme]["bg"],
            fg="#1976d2"
        )
        grupo_label.pack(anchor="center", pady=(5, 15), fill="x")

        # Entrada de texto para el JSON
        entry_frame = tk.Frame(self.root)
        entry_frame.pack(pady=5, fill="x", padx=20)
        tk.Label(entry_frame, text="Entrada JSON:", font=("Segoe UI", 11, "bold")).pack(anchor="w")

        # Barra lateral para números de línea
        # --- editor & line numbers ---
        editor_frame = tk.Frame(entry_frame)
        editor_frame.pack(fill="both", expand=1)

        # misma fuente en ambos widgets
        self.fixed_font = ("Consolas", 11)

        self.line_numbers = tk.Text(
            editor_frame, width=4, padx=6, takefocus=0, border=0,
            background="#f0f0f0", foreground="#555555", state='disabled',
            wrap='none', font=self.fixed_font
        )
        self.line_numbers.pack(side="left", fill="y")

        self.scrollbar = tk.Scrollbar(editor_frame, orient="vertical")
        self.scrollbar.pack(side="right", fill="y")

        self.text_input = tk.Text(
            editor_frame,
            width=120, height=10, font=self.fixed_font, wrap="none"
        )
        self.text_input.pack(side="right", fill="both", expand=True)

        # wiring correcto
        self.text_input.config(yscrollcommand=self._on_textscroll)
        self.scrollbar.config(command=self._on_scrollbar)

        # rueda del mouse sincronizada en ambos
        self.line_numbers.bind("<MouseWheel>", self._on_mousewheel)
        self.text_input.bind("<MouseWheel>", self._on_mousewheel)

        # Enlazar eventos para actualizar la barra de líneas
        self.text_input.bind("<KeyRelease>", self.actualizar_numeros_linea)
        self.text_input.bind("<MouseWheel>", self.actualizar_numeros_linea)
        self.text_input.bind("<Button-1>", self.actualizar_numeros_linea)
        self.text_input.bind("<Configure>", self.actualizar_numeros_linea)
        self.text_input.bind("<<Change>>", self.actualizar_numeros_linea)
        self.text_input.bind("<Return>", self.actualizar_numeros_linea)
        self.text_input.bind("<BackSpace>", self.actualizar_numeros_linea)

        # 🔥 Enlazar eventos para resaltar sintaxis
        self.text_input.bind("<KeyRelease>", self._resaltar_con_flag)
        self.text_input.bind("<<Modified>>", self._resaltar_con_flag)

        # Botones principales (analizar, limpiar, cargar archivo, exportar HTML)
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=5)
        self.analyze_btn = tk.Button(btn_frame, text="🔍 Analizar", font=("Segoe UI", 11, "bold"), command=self.analizar, width=12)
        self.analyze_btn.pack(side=tk.LEFT, padx=5)
        self.clear_btn = tk.Button(btn_frame, text="🧹 Limpiar", font=("Segoe UI", 11, "bold"), command=self.limpiar, width=12)
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        self.file_btn = tk.Button(btn_frame, text="📂 Cargar archivo", font=("Segoe UI", 11, "bold"), command=self.cargar_archivo, width=15)
        self.file_btn.pack(side=tk.LEFT, padx=5)
        self.export_btn = tk.Button(btn_frame, text="💾 Exportar HTML", font=("Segoe UI", 11, "bold"), command=self.exportar_html, width=15)
        self.export_btn.pack(side=tk.LEFT, padx=5)

        # Efecto hover en los botones
        for btn in [self.analyze_btn, self.clear_btn, self.file_btn, self.export_btn]:
            btn.bind("<Enter>", self.on_btn_hover)
            btn.bind("<Leave>", self.on_btn_leave)

        # Pestañas para mostrar resultados (árbol, tokens, HTML)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=1, fill="both", padx=20, pady=10)

        # Pestaña: Árbol sintáctico
        self.tab_arbol = tk.Frame(self.notebook)
        self.export_tree_btn = tk.Button(self.tab_arbol, text="⬇️ Exportar árbol a TXT", command=self.exportar_arbol_txt, font=("Segoe UI", 10, "bold"), bg="#1976d2", fg="white", activebackground="#1565c0")
        self.export_tree_btn.pack(pady=5, anchor="e")
        self.result_output = scrolledtext.ScrolledText(self.tab_arbol, width=120, height=20, font=("Consolas", 11), state='disabled')
        self.result_output.pack(fill="both", expand=1, padx=10, pady=10)
        self.notebook.add(self.tab_arbol, text="🌳 Árbol Sintáctico")

        # Pestaña: Tokens léxicos
        self.tab_tokens = tk.Frame(self.notebook)
        self.export_tokens_btn = tk.Button(self.tab_tokens, text="⬇️ Exportar tokens a CSV", command=self.exportar_tokens_csv, font=("Segoe UI", 10, "bold"), bg="#1976d2", fg="white", activebackground="#1565c0")
        self.export_tokens_btn.pack(pady=5, anchor="e")
        self.tokens_tree = ttk.Treeview(self.tab_tokens, columns=("Tipo", "Valor", "Línea"), show="headings", height=18)
        self.tokens_tree.heading("Tipo", text="Tipo de Token")
        self.tokens_tree.heading("Valor", text="Valor")
        self.tokens_tree.heading("Línea", text="Línea")
        self.tokens_tree.column("Tipo", width=150)
        self.tokens_tree.column("Valor", width=400)
        self.tokens_tree.column("Línea", width=60)
        self.tokens_tree.pack(fill="both", expand=1, padx=10, pady=10)
        self.notebook.add(self.tab_tokens, text="🔤 Tokens Léxicos")

        # Pestaña: HTML generado
        self.tab_html = tk.Frame(self.notebook)
        self.preview_html_btn = tk.Button(self.tab_html, text="🌐 Vista previa en navegador", command=self.vista_previa_html, font=("Segoe UI", 10, "bold"), bg="#1976d2", fg="white", activebackground="#1565c0")
        self.preview_html_btn.pack(pady=5, anchor="e")
        self.html_output = scrolledtext.ScrolledText(self.tab_html, width=120, height=20, font=("Consolas", 11), state='disabled')
        self.html_output.pack(fill="both", expand=1, padx=10, pady=10)
        self.notebook.add(self.tab_html, text="🖥️ HTML Generado")

        self.text_input.bind("<KeyRelease>", self.resaltar_sintaxis) # Llamada a la funcion resaltar sintaxis, para actualizar y que se resalten los cambios realizados 

        self.text_input.edit_modified(True)  # Fuerza el primer evento <<Modified>>

        self.actualizar_numeros_linea() # Igual que resaltar sintaxis


    # Aplica el tema visual seleccionado a todos los widgets
    def apply_theme(self):
        t = THEMES[self.theme]
        self.root.configure(bg=t["bg"])
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Label):
                widget.configure(bg=t["bg"], fg=t["fg"])
        # Entrada
        self.text_input.configure(bg=t["entry_bg"], fg=t["entry_fg"], insertbackground=t["fg"])
        # Botones
        for btn in [self.analyze_btn, self.clear_btn, self.file_btn, self.export_btn]:
            btn.configure(bg=t["btn"], fg="white", activebackground=t["btn_hover"])
        # Tabs
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TNotebook', background=t["bg"])
        style.configure('TNotebook.Tab', background=t["tab_bg"], foreground=t["tab_fg"], font=("Segoe UI", 11, "bold"))
        # Salidas
        self.result_output.configure(bg=t["tab_bg"], fg=t["tab_fg"], insertbackground=t["tab_fg"])
        self.html_output.configure(bg=t["tab_bg"], fg=t["tab_fg"], insertbackground=t["tab_fg"])
        # Tokens
        self.tokens_tree.tag_configure('evenrow', background=t["tab_bg"])
        self.tokens_tree.tag_configure('oddrow', background="#e3e3e3" if self.theme == "claro" else "#23272f")

    def set_theme(self, theme):
        self.theme = theme
        self.apply_theme()

    def on_btn_hover(self, event):
        event.widget.configure(bg=THEMES[self.theme]["btn_hover"])

    def on_btn_leave(self, event):
        event.widget.configure(bg=THEMES[self.theme]["btn"])

    # Boton de accion principal que llama al analisis léxico y sintactico completo, para luego exportar el html traducido y generado
    def analizar(self):
        texto = self.text_input.get("1.0", tk.END)
        r = analizar_texto(texto)
        self.tokens_list = r["tokens"]
        self.mostrar_tokens(self.tokens_list)
        errores, ast, html_final = r["errores"], r["ast"], r["html_final"]

        # — Mostrar resultados en la pestaña del árbol
        if errores:
            self.mostrar_arbol("[ERRORES]\n" + "\n".join(errores))
        else:
            bonito = pretty_print_tree(ast)
            self.mostrar_arbol("[OK] Análisis exitoso.\n\n" + bonito)

        # — Mostrar HTML en su pestaña
        html_formateado = formatear_html(html_final)
        self.mostrar_html(html_formateado)

    # Muestra el árbol de derivación generado
    def mostrar_arbol(self, texto):
        self.result_output.config(state='normal')
        self.result_output.delete("1.0", tk.END)
        self.result_output.insert(tk.END, texto)
        self.result_output.config(state='disabled')

    # Muestra los tokens en la tabla de la UI
    def mostrar_tokens(self, tokens):
        for row in self.tokens_tree.get_children():
            self.tokens_tree.delete(row)
        for i, (tipo, valor, linea) in enumerate(tokens):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.tokens_tree.insert("", "end", values=(tipo, valor, linea), tags=(tag,))

    # Muestra el HTML generado en la pestaña correspondiente
    def mostrar_html(self, html):
        self.html_output.config(state='normal')
        self.html_output.delete("1.0", tk.END)
        self.html_output.insert(tk.END, html)
        self.html_output.config(state='disabled')


# Limpia todos los campos y reinicia los resultados.
    def limpiar(self):
        self.text_input.delete("1.0", tk.END)
        self.actualizar_numeros_linea()  # <- Actualiza la barra de líneas
        self.mostrar_arbol("")
        self.mostrar_tokens([])
        self.mostrar_html("")
        self.text_input.edit_modified(True)  # Fuerza el resaltado
        self.resaltar_sintaxis()


# Carga archivo JSON desde disco y lo coloca en el text input.
    def cargar_archivo(self):
        file_path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if file_path:
            try:
                with open(file_path, encoding="utf-8") as f:
                    data = f.read()
                self.text_input.delete("1.0", tk.END)
                self.text_input.insert(tk.END, data)
                self.text_input.edit_modified(True)  # Fuerza el resaltado
                self.resaltar_sintaxis()
                self.actualizar_numeros_linea()  # <- Actualiza después de cargar
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo leer el archivo:\n{e}")
                

# Exporta el HTML generado a un archivo .html
    def exportar_html(self):
        html = self.html_output.get("1.0", tk.END)
        file_path = filedialog.asksaveasfilename(defaultextension=".html", filetypes=[("HTML files", "*.html")])
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(html)
                messagebox.showinfo("Éxito", f"Archivo HTML guardado en:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar a HTML:\n{e}")


# Exporta tokens capturados a CSV
    def exportar_tokens_csv(self):
        if not self.tokens_list:
            messagebox.showwarning("Sin datos", "No hay tokens para exportar.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if file_path:
            try:
                with open(file_path, "w", newline='', encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Tipo de Token", "Valor", "Línea"])
                    for row in self.tokens_list:
                        writer.writerow(row)
                messagebox.showinfo("Éxito", f"Tokens exportados a:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar tokens:\n{e}")


# Exporta el árbol sintáctico a un archivo .txt
    def exportar_arbol_txt(self):
        texto = self.result_output.get("1.0", tk.END)
        if not texto.strip():
            messagebox.showwarning("Sin datos", "No hay árbol sintáctico para exportar.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(texto)
                messagebox.showinfo("Éxito", f"Árbol exportado a:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar árbol:\n{e}")


# Muestra HTML en navegador por defecto.
    def vista_previa_html(self):
        html = self.html_output.get("1.0", tk.END)
        if not html.strip():
            messagebox.showwarning("Sin datos", "No hay HTML para previsualizar.")
            return
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".html", encoding="utf-8") as f:
            f.write(html)
            temp_path = f.name
        webbrowser.open(f"file://{os.path.abspath(temp_path)}")


# =================================================================================================================================================================================================
# INICIO DEL PROGRAMA
# =================================================================================================================================================================================================

# Punto de entrada. Muestra ASCII art y lanza la aplicación.
def main_cli(argv):
    """Modo consola: python parser.py --cli archivo.json [-o salida.html]"""
    import argparse
    ap = argparse.ArgumentParser(prog="parser.py --cli", description="Analiza un JSON del TPI y lo traduce a HTML.")
    ap.add_argument("archivo", help="archivo .json a analizar")
    ap.add_argument("-o", "--salida", help="ruta del HTML a generar (por defecto, junto al JSON)")
    args = ap.parse_args(argv)
    with open(args.archivo, encoding="utf-8") as f:
        r = analizar_texto(f.read())
    salida = args.salida or os.path.splitext(args.archivo)[0] + ".html"
    with open(salida, "w", encoding="utf-8") as f:
        f.write(r["html_final"])
    print(f"Tokens: {len(r['tokens'])} | errores léxicos: {len(r['errores_lexicos'])} | errores sintácticos/semánticos: {len(r['errores_sintacticos'])}")
    for e in r["errores"]:
        print("  " + e)
    print(f"HTML generado en: {salida}")
    return 1 if r["errores"] else 0


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        sys.exit(main_cli(sys.argv[2:]))

    from lexer import print_ascii_art, print_banner
    print_ascii_art()
    print_banner()

    # --- DPI awareness para Windows (escala correcta en pantallas con zoom 125%, 150%, etc.)
    if sys.platform.startswith("win"):
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Per-monitor DPI awareness
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

    root = tk.Tk()

    # --- Maximiza la ventana al iniciar ---
    if sys.platform.startswith("win"):
        root.state('zoomed')  # Funciona perfecto en Windows
    else:
        try:
            root.attributes('-zoomed', True)  # En Linux
        except:
            root.attributes('-fullscreen', True)
            root.bind('<Escape>', lambda e: root.attributes('-fullscreen', False))

    app = ModernParserApp(root)
    root.mainloop()


# ================================================================================================================================================================================================
# COMENTARIOS FINALES
# ================================================================================================================================================================================================

# Esto forma parte de un recuperatorio o re-entrega de la primer version del TPI
# Todos los cambios y actualizaciones hechos se encuentran al inicio o en el indice de este codigo fuente

# Repositorio original del equipo (manejo de archivos y versiones del grupo):
# https://github.com/wolkowyski/TPI-SSL-2025

# FIN 
# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------