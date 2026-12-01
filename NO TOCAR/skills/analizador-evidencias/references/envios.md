# Procedimiento de un envío

Usa la carpeta del proyecto como raíz. Los siguientes comandos se ejecutan en ella, con Python 3.10+ disponible.

1. Cargar el ayudante de entorno y comprobar las capacidades de adjunto descargable y de subida binaria a Drive según entrega.md. La falta de una vía permite continuar con la otra.
2. Descarga los adjuntos mediante el mecanismo de archivos de la sesión a una ubicación técnica. Selecciona únicamente las evidencias expresas. Un ZIP de listados se puede descomprimir con las mismas comprobaciones de `safe_members` en un directorio nuevo bajo el envío, sin incorporarlo como evidencia.
3. Ejecuta el preparador. Devuelve las rutas de envío, extracción y catálogo.

```bash
source 'NO TOCAR/herramientas/entorno-codex.sh'
python 'NO TOCAR/skills/analizador-evidencias/scripts/envios.py' preparar \
  --root . --cliente 'Empresa A' --archivos '/ruta/adjuntos/evidencias.zip'
```

4. Conserva los listados originales en `<envío>/listados/`, sin sobrescribir otros archivos. Guarda allí hashes SHA-256 y nombre de origen para poder verificar su integridad. Completa `<envío>/catalogo.json` según listados.md. La ausencia de un listado conserva null en su categoría.
5. Lee `<envío>/manifiesto.json`. Revisa cada copia en `<envío>/originales/`, usando lectura.py y visión donde proceda. Guarda ayudas de lectura en subcarpetas nuevas bajo ese mismo envío. Completa `<envío>/extraccion.json` según extraccion.md.
6. Ejecuta el completador con la ruta del envío devuelta por preparar.

```bash
source 'NO TOCAR/herramientas/entorno-codex.sh'
python 'NO TOCAR/skills/analizador-evidencias/scripts/envios.py' completar \
  --root . --envio '/ruta/absoluta/devuelta/por/preparar'
```

7. El script verifica identidades y originales, cruza listados, copia documentos, genera y vuelve a abrir el XLSX y valida el contenido del ZIP. Publica en `resultados/<cliente>/<envío>/`. Devuelve únicamente la ruta del ZIP, junto con recuentos y hashes.
8. Comprueba el informe `<envío>/entrega.json`. Cada documento tiene una copia y una o varias filas. Verifica también los hashes de los listados originales antes de entregar. Entregar únicamente el ZIP devuelto por ambas vías de entrega.md y compartir sus dos enlaces verificados, o el disponible con la otra transferencia pendiente.

Los originales adjuntos deben seguir disponibles para verificar su integridad al completar o reintentar. Si desaparecen, conserva el envío y restaura sus archivos exactos. Un bloqueo de escritor exige comprobar primero si hay un proceso activo. Las salidas existentes se verifican al reintentar; los cambios externos se comunican para conciliación.

Un error durante el trabajo conserva las áreas técnicas para diagnóstico. La publicación final usa una carpeta nueva. Cada entrega incorpora un informe previo a la publicación que permite recuperar una interrupción posterior. Un ZIP de entrega perdido o dañado se reconstruye desde la copia técnica verificada.

Al preparar el envío, pasa el Excel o CSV de personal con --personal y el de proyectos con --proyectos. Un libro con ambas hojas puede usarse para ambos parámetros. Comprueba referencias_importadas. Si los encabezados o el formato requieren lectura manual, conserva los listados y completa catalogo.json con los valores y ubicaciones verificados antes de ejecutar completar. Los listados son opcionales e independientes.

Intentar siempre las dos entregas del mismo ZIP terminado, como adjunto descargable en la conversación y en Drive privado, según entrega.md. Comunicar por separado el resultado de cada transferencia.

## Diagnóstico antes y después de completar

Ejecutar revisar con --root y --envio. Se mantienen personal_en_listado, filas_con_nombre_detectado, filas_con_nombre_bonificado y nombres_sin_cruce. diagnostico_sin_cruce contiene una entrada por detección sin correspondencia, con documento_id, archivo, actividad, deteccion, fila_detalle, ubicacion, nombre_literal, cita y motivos. Una misma forma abreviada en dos actividades conserva dos diagnósticos aunque aparezca una sola vez en nombres_sin_cruce.

listado_personal informa de registros, aliases y archivos preservados con su SHA-256. comprobacion_detalle indica filas_detalle, detecciones y si el ZIP está comprobado. Antes de completar, el estado previsto acredita únicamente la correspondencia de la extracción con las filas que se generarán. Tras completar, verificado indica que se ha abierto y contrastado el Excel dentro del ZIP y que sus enlaces resuelven a archivos incluidos. Los estados entrega_anterior y zip_pendiente describen una entrega de otros datos/versión o un ZIP ausente. Conservar las salidas existentes y seguir el procedimiento de reintento o nuevo envío según corresponda.
