# Contrato de extracción

El preparador crea un JSON con version, envio_id y documentos. Conserva los campos id y sha256 de cada documento. `lectura_completa` se establece en true después de revisar todo el contenido relevante, incluidas imágenes y hojas ocultas. Los documentos ilegibles conservan false, una incidencia y una actividad con datos pendientes.

Cada documento contiene `incidencias_documento` como lista de textos y `actividades` con al menos un elemento. Divide en varias actividades cuando el documento respalde tareas, fechas o relaciones diferentes. Evita multiplicar combinaciones de personas y proyectos sin respaldo. Los listados de referencia orientan las coincidencias, mientras los datos extraídos proceden de la evidencia.

Cada actividad sigue esta estructura. Los valores de demostración ilustran el esquema y se sustituyen por los datos del documento.

```json
{
  "personas": [
    {"valor": "Nombre literal", "rol": "participante", "ubicacion": "Página 1, sección Asistentes", "cita": "Asistentes: Nombre literal"}
  ],
  "codigos_proyecto": [
    {"valor": "PR-001", "ubicacion": "Página 1, encabezado", "cita": "Proyecto PR-001"}
  ],
  "nombre_proyecto": {"valor": null, "ubicacion": null, "cita": null},
  "fecha": {"valor": "2026-11-19", "ubicacion": "Página 1, Fecha de actividad", "cita": "Fecha de actividad: 19/11/2026"},
  "tipo_fecha": "realizacion",
  "descripcion_tarea": {"valor": "Compositing del plano 024", "ubicacion": "Panel de tareas", "cita": "Plano 024, compositing"},
  "titulo_tarea": {"valor": "Título literal", "ubicacion": "Página 1, título", "cita": "Título literal"},
  "resumen": {"valor": "Descripción breve de la evidencia.", "ubicacion": "Página 1, cuerpo", "cita": "Fragmento que respalda el resumen"},
  "motivos_revision": []
}
```

`valor` es texto literal salvo el resumen, que se redacta en español apoyado en una cita. `ubicacion` y `cita` son obligatorias para cada valor conocido. En hojas de cálculo usa hoja y celda o rango; en texto, líneas; en imágenes, imagen y región; en documentos, página o párrafo. Guarda citas breves y suficientes para comprobar la relación.

Los roles admitidos son participante, autor, responsable, destinatario, mencionado y no_determinado. La última opción genera revisión. Un nombre en una firma o en una copia de correo conserva ese contexto. Un código en un pie de página o catálogo general requiere revisión antes de vincularlo a la tarea.

Priorizar la fecha de realización o participación de la tarea. Si no aparece, seleccionar otra fecha completa y legible visible en la evidencia, por orden de contexto: fecha del documento o publicación, fecha del mensaje o envío y otra fecha visible relacionada. Guardar su ubicación y cita y marcar tipo_fecha como documento, envio u otra según corresponda, con motivo que explique que se usa como referencia al faltar la fecha de tarea. Si aparecen varias alternativas, elegir la más vinculada al contenido de la actividad y explicar la elección. No usar la fecha actual ni metadatos del sistema de archivos como sustituto. Dejar vacía solo si no hay una fecha completa interpretable. Aplicar esta regla a cada actividad y conservar las fechas en Resumen y DETALLE.

Las fechas usan AAAA-MM-DD. Su tipo es realizacion, participacion, documento, envio u otra. Los tipos documento, envio y otra se explican en REVISIÓN. Las fechas ambiguas o periodos sin día concreto se conservan en citas y resumen, dejando fecha vacía y un motivo. Para varias fechas de realización distintas, crea actividades distintas cuando se puedan atribuir.

Conserva completos los códigos, las nomenclaturas y el título observado. Los nombres abreviados se mantienen tal como aparecen. Una captura puede carecer de título, proyecto o fecha; registra esa ausencia. Los documentos corruptos y formatos sin lector conservan una copia y una fila pendiente.

El control automático comprueba estructura, tipos, procedencia declarada e integridad. El agente verifica que las citas realmente figuren y apoyen los valores. La fila expresa la evidencia encontrada y sus límites.

## Resumen por documento

Cada documento puede incluir `resumen_documento`, objeto con `nombre_principal`, `titulo` y `resumen`, cada uno con el contrato `{valor, ubicacion, cita}` (null para ausencias). Cumplimenta título y resumen con una síntesis respaldada del documento completo. Nombre principal debe coincidir literalmente con una persona de sus actividades y tener respaldo contextual. Para varios nombres sin protagonista inequívoco, usa null. Sin este objeto, el script agrupa valores únicos de las actividades; selecciona nombre principal automáticamente solo cuando hay una única persona. No inventes una persona para completar el resumen.

En actividades, vincula únicamente personas realmente relacionadas con la tarea y conserva sus roles. El generador desdobla cada actividad en una fila por persona (o una fila pendiente si no hay personas). Las coincidencias se contrastan y trazan individualmente. No crees duplicados artificiales ni relaciones por mera proximidad textual.

En Resumen, NOMBRE DETECTADO reúne los nombres canónicos contrastados de todas las personas de la evidencia, una vez por nombre. Para DESCRIPCIÓN TAREA, redacta en resumen_documento.descripcion_tarea una frase breve de acción y objeto con valor, ubicación y cita. Por ejemplo, «Desarrollo del modelo de la cabra» o «Compositing del plano 024». Si hay varias tareas, conservar una descripción por actividad y redactar además la síntesis documental. El generador mantiene todas las tareas distintas de DETALLE en DESCRIPCIÓN TAREA de Resumen, junto a la síntesis aportada, mediante saltos de línea. Si no se puede identificar, deja el valor vacío y anota el motivo en incidencias_documento.

En capturas, transcribe códigos junto con sus prefijos o sufijos visibles en codigos_proyecto, con región y cita. Conserva cada nombre literal. Si es dudosa la correspondencia de identidad, añade identidad_dudosa: true a esa persona.

Completa descripcion_tarea por actividad en DETALLE y resume el conjunto en resumen_documento.descripcion_tarea para Resumen. En ambos casos redacta acción y objeto con respaldo documental.

Ejemplo ficticio de una cuenta con un perfil visible en la misma captura. Transcribe los valores reales y omite los campos opcionales que carezcan de respaldo.

```json
{"valor":"Luz.Nube","rol":"autor","ubicacion":"Historial, autor","cita":"Luz.Nube","ambito_cuenta":"Git del estudio Nube","perfil_vinculado":{"valor":"Luz Vidal","ubicacion":"Ficha de la cuenta","cita":"Luz.Nube · Luz Vidal"}}
```

Si únicamente se ve la cuenta y hay prueba del sufijo de equipo, usa por ejemplo `"sufijo_equipo":{"valor":"Nube","ubicacion":"Cabecera e historial","cita":"Equipo Nube · Luz.Nube · Mario.Nube"}`. Usa el mismo ámbito solo si puedes identificar el mismo servicio y espacio de cuentas. Un nombre de pila suelto no identifica una cuenta reutilizable.

Antes de cerrar la lectura de cada documento, repasar las personas visibles y comprobar que todas estén registradas en personas[] de la actividad correspondiente. Una mención o un destinatario puede producir una detección con su rol observado. Conservar su ubicación y cita. Mantener los usuarios abreviados en valor. Los perfiles y alias sirven para el contraste del nombre bonificado. Las personas mencionadas en el texto libre del resumen también deben tener su detección documentada cuando sean identificables en la evidencia.

Conservar una fecha completa por actividad. Cuando varias actividades tienen fechas distintas, separarlas en DETALLE. La fecha global de Resumen permanece vacía si se observan fechas diferentes. Las fechas de documento o envío se presentan como fecha de referencia en REVISIÓN; tipo_fecha, ubicación y cita se conservan en la extracción y la trazabilidad del Excel. Una fecha incompleta o ambigua usa valor null, conservando el texto observado en la cita o el motivo.

Para capturas de gestores con tablas de tareas, revisar al tamaño original y ampliar por zonas si hay letra pequeña. Recorrer todas las filas visibles, también las que carecen de resaltado. Para cada fila, leer el nombre de la tarea, sus columnas de personas (por ejemplo, Assigned To y Reviewer), el estado y la fecha con su etiqueta. Registrar ubicación con fila, nombre de tarea y columna, y conservar puntos suspensivos de nombres recortados por la interfaz. Evitar completar el nombre desde el nombre del archivo. Distinguir las secciones plegadas de las filas visibles. Si una fila no se puede leer tras ampliarla, anotar la zona pendiente. Antes de cerrar cada imagen, cotejar cada celda de persona legible con la actividad correspondiente en DETALLE. Un inicio previsto o vencimiento de tarea puede registrarse como fecha de referencia si falta la fecha de ejecución.
