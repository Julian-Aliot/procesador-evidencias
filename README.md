# Analizador de evidencias

Versión 1.5.0. Proyecto independiente para usar en su propio chat con Codex. Analiza evidencias de tareas, trabajos o participación en proyectos y entrega únicamente un ZIP con el Excel de dos hojas y las copias de los documentos mediante adjunto descargable y Google Drive privado.

## Uso sencillo

Abre esta carpeta como raíz de proyecto. Escribe «Lee AGENTS.md y sigue la Skill de este proyecto». Después adjunta evidencias y pide «Analiza estas evidencias para Empresa A». Puedes añadir listados de personal bonificado y códigos de proyecto indicando que son referencias para contrastar.

Cada envío es independiente y conserva los anteriores. En DETALLE, cada combinación documentada de persona y tarea genera una fila; sin persona, conserva una fila por tarea. En Resumen, cada documento genera exactamente una fila. Un documento con varias tareas justificadas genera varias filas que apuntan a su copia. Los datos desconocidos quedan pendientes de revisión. Una persona mencionada conserva su rol para poder interpretar la evidencia.

Las columnas NOMBRE BONIFICADO y CÓDIGO BONIFICADO se calculan a partir de coincidencias únicas contra los listados aportados. Los alias requieren autorización o presencia explícita en el listado. Sin listado, ambas columnas permanecen disponibles y se señala contraste pendiente.

## Archivos

`entrada/` puede contener documentos seleccionados expresamente por el usuario. Los resultados se publican en `resultados/<cliente>/<envío>/`. Las ayudas y los controles viven bajo `NO TOCAR/`. El ZIP contiene el Excel y `evidencias/`, con enlaces relativos. Descarga y extrae el ZIP para usar esos enlaces.

## Dependencias y lectura

Se necesitan Python 3.10+ y openpyxl 3.1. El ayudante `NO TOCAR/herramientas/entorno-codex.sh` comprueba dependencias y lectores disponibles. La instalación se explica y autoriza antes de ejecutarla. El entorno de Codex debe proporcionar visión para imágenes y escaneos, lectores PDF locales para extraer/renderizar y un mecanismo de adjunto descargable o una conexión Drive con subida binaria para transferir los resultados. El agente intenta ambas vías disponibles automáticamente.

Los scripts de lectura apoyan PDF, imágenes mediante visión del agente, XLSX/XLSM, texto y formatos Office/OpenDocument. XLS y DOC necesitan un lector compatible disponible. Los documentos que no se puedan leer se conservan y se explican como pendientes. El agente interpreta los documentos con evidencias de origen; los scripts realizan los controles y generan el Excel de dos hojas localmente con openpyxl.

## Publicación en tu nuevo repositorio

Descomprime el paquete y sube el contenido de esta carpeta a un repositorio propio. Incluye los archivos ocultos `.gitignore` y `.gitattributes`. Las carpetas de datos están excluidas de Git. Publica antes de introducir documentos personales. Conserva `.gitkeep` en las carpetas vacías.

Tras publicarlo puedes configurar la URL real en `NO TOCAR/config/config.json`, campo repositorio_url. También se reconoce el remoto origin de un clon del nuevo repositorio. Los envíos posteriores comprobarán la rama main según la referencia versiones.md.

## Arranque de otro chat

Puedes pegar este texto y sustituir la URL cuando exista.

> Descarga la rama main de MI_REPOSITORIO en una carpeta nueva y ábrela como raíz del proyecto. Lee AGENTS.md, NO TOCAR/AGENTS.md y NO TOCAR/skills/analizador-evidencias/SKILL.md con sus referencias. Comprueba las dependencias y las dos capacidades de entrega de entrega.md. Intenta adjuntar el ZIP y subirlo también a mi Drive conectado, sin preguntarme qué vía usar. Cada envío es independiente. Analiza únicamente los adjuntos que seleccione, conserva anteriores y entrega únicamente el ZIP privado con el Excel y las evidencias. Espera a que adjunte evidencias e indique el cliente. Si aporto listados de personal bonificado o códigos de proyecto, úsalos para las dos columnas de detección.

## Verificación del programa

Las pruebas locales usan datos sintéticos dentro de directorios temporales. Comprueban separación de envíos, enlaces, integridad, listados, protección de fórmulas y seguridad ZIP.

```bash
python -m unittest discover -s 'NO TOCAR/tests' -v
```

Este paquete contiene programa, documentación y plantillas vacías. Las entregas de usuarios contienen sus propios resultados y se entregan como adjunto descargable y se guardan también privadas en Drive cuando ambas capacidades están disponibles.

## Resumen documental (versión 1.4.0)

La primera hoja, Resumen, tiene exactamente nueve columnas: NOMBRE PRINCIPAL DE LA EVIDENCIA, OTROS NOMBRES, CÓDIGO DE PROYECTO, CÓDIGO DETECTADO, FECHA, TÍTULO, RESUMEN, NOMBRE DETECTADO, DESCRIPCIÓN TAREA. Una fila por identidad del manifiesto: siete PNG producen siete filas, aunque sean idénticos o tengan varias tareas. Un PDF de varias páginas cuenta como un documento.

Nombre principal es la persona protagonista de la evidencia, respaldada por su contexto; otros nombres recoge las restantes personas únicas. No elijas protagonista por orden de aparición ni por pertenecer al listado bonificado. Si hay varias personas sin principal inequívoco, deja principal vacío y conserva todas en otros nombres. Código de proyecto conserva códigos literales; código detectado contiene únicamente coincidencias canónicas con el listado de proyectos opcional. Sin listado, queda vacío. Si hay varios códigos, consérvalos en la misma celda. Fecha contiene una fecha única; con varias fechas distintas queda vacía y el comentario remite al detalle. Título y resumen sintetizan el documento completo sin multiplicar filas. El título enlaza a la copia; su comentario conserva archivo original, ID, citas e incidencias. Si no consta título, usa la etiqueta «Sin título identificado».

DETALLE conserva las once columnas. El cruce de NOMBRE BONIFICADO se realiza para la persona de cada fila, con coincidencias exactas, abreviadas o por alias cuando la identificación es inequívoca. El comentario del enlace conserva nombre canónico, origen del listado y citas del documento; permite trazar Resumen → DETALLE → copia original. No completes el campo con otros compañeros de la misma tarea. Sin listado, el campo queda vacío y REVISIÓN indica contraste pendiente.

La entrega al usuario es únicamente el ZIP. El Excel de dos hojas va dentro, junto con evidencias/. No se publica por separado.

En Resumen, NOMBRE DETECTADO reúne los nombres canónicos contrastados de todas las personas de la evidencia, una vez por nombre. Para DESCRIPCIÓN TAREA, redacta en resumen_documento.descripcion_tarea una frase breve de acción y objeto con valor, ubicación y cita. Por ejemplo, «Desarrollo del modelo de la cabra» o «Compositing del plano 024». Si hay varias tareas, sintetiza el trabajo acreditado. Si no se puede identificar, deja el valor vacío y anota el motivo en incidencias_documento.

Al preparar el envío, pasa el Excel o CSV de personal con --personal y el de proyectos con --proyectos. Un libro con ambas hojas puede usarse para ambos parámetros. Comprueba referencias_importadas. Si los encabezados o el formato requieren lectura manual, conserva los listados y completa catalogo.json con los valores y ubicaciones verificados antes de ejecutar completar. Los listados son opcionales e independientes.

El comando revisar conserva sus recuentos y nombres_sin_cruce, y añade diagnóstico por detección con archivo, ubicación, nombre literal y motivo. Muestra los registros y alias del listado importado y verifica extracción → DETALLE. Después de completar, revisa también el Excel y los enlaces dentro del ZIP actual. Resumen conserva una fila por imagen/documento con todos sus nombres y tareas; DETALLE mantiene una fila por nombre y actividad. Se conservan las hojas y sus encabezados.
