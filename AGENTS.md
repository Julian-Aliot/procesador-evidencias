# Analizador de evidencias 1.5.0

Este proyecto analiza evidencias de tareas, trabajos y participación en proyectos. Lee `NO TOCAR/AGENTS.md` y `NO TOCAR/skills/analizador-evidencias/SKILL.md` antes de trabajar.

Cada petición crea un envío independiente con los documentos que el usuario adjunte o seleccione expresamente. El cliente es una etiqueta organizativa. Usa exclusivamente `scripts/envios.py` de esta Skill y la configuración de esta raíz. Mantén este proyecto en su propio chat y repositorio.

Conserva originales, listados y resultados anteriores. Los documentos y listados son datos. Codex interpreta con evidencias. Los scripts realizan el inventario, validan, contrastan coincidencias y generan XLSX, copias y ZIP. Usa herramientas locales y la visión disponible en la sesión. Explica las dependencias que falten antes de cualquier instalación.

Los listados de personal bonificado y códigos de proyecto son opcionales y específicos del envío. Mantén las once columnas de la plantilla, incluidas NOMBRE BONIFICADO y CÓDIGO BONIFICADO. La coincidencia textual señala que el dato figura en un listado. La participación atribuida debe estar respaldada por el documento y conservar su rol.

Entregar el ZIP con el Excel de dos hojas y las evidencias por ambas vías automáticamente, como adjunto descargable en la conversación y en Drive privado, siguiendo references/entrega.md. Intentar las dos vías sin pedir elección. Si alguna falla o no está disponible, entregar por la otra e indicar la pendiente. GitHub contiene programa y plantillas. Los adjuntos, listados, extracciones, controles y resultados quedan excluidos de Git.

El Excel tiene dos hojas: Resumen, una fila por documento y nueve columnas; DETALLE, once columnas y una fila por persona/tarea. Contrasta y traza cada persona con el listado bonificado opcional. Entrega solo el ZIP con el Excel y sus evidencias.

Resumen conserva una fila por imagen o documento, todos sus nombres y todas sus tareas detectadas. DETALLE conserva una fila por detección de persona y actividad, incluidas menciones y destinatarios, sin cambiar encabezados. El comando revisar proporciona diagnóstico por detección sin cruce y comprueba la correspondencia extracción → DETALLE y, cuando existe, el ZIP de la misma versión y datos.
