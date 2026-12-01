# Vía de entrega privada en Google Drive

La petición de analizar y entregar autoriza subir únicamente el ZIP de resultados a la cuenta de Drive conectada. Aplicar también la entrega directa de entrega.md y comprobar herramientas de subida binaria al comenzar. Si falta capacidad, informar de que Drive está pendiente, conservar lo generado e intentar el adjunto descargable de entrega.md.

Usa `Analizador de evidencias / <cliente> / <envío>`. Consulta las carpetas por nombre y padres, verifica sus identificadores y reutiliza únicamente destinos confirmados. Si hay carpetas homónimas ambiguas sin destino confirmado, registrar Drive pendiente por destino ambiguo y completar la entrega directa disponible. Conserva los identificadores en `NO TOCAR/control/drive.json`, excluido de Git. Cada envío usa una nueva carpeta de ejecución, conservando las anteriores.

La carpeta raíz de este programa es independiente de la del procesador de facturas. Mantén permisos privados y comprueba si el destino tiene permisos heredados compartidos antes de subir datos. Si está compartido, utiliza un destino privado de la cuenta que satisfaga la organización solicitada o registrar Drive pendiente por falta de destino privado y completar la entrega directa disponible.

Subir únicamente el ZIP devuelto por completar, con nombre `<Nombre Empresa> - Evidencias.zip` para envíos nuevos y MIME application/zip. Conservar su nombre al subirlo a Drive. El ZIP contiene el Excel binario de dos hojas y evidencias/. No subas ni enlaces el Excel por separado ni otros auxiliares.

Antes de repetir una subida incierta, consulta la carpeta y compara sus metadatos con la entrega. Verifica identificador, nombre, tipo, tamaño y, si se expone, checksum del ZIP subido. Lee sus metadatos antes de declarar entrega completa. Devolver el enlace real observado al ZIP en Drive junto al adjunto descargable o su estado según entrega.md. Si son enlaces de apertura, explica que se descargan desde el menú Descargar de Drive. Para los enlaces relativos hay que descargar y extraer juntos Excel y evidencias.

Ante fallo exclusivo de transferencia, comunica «Procesamiento terminado; entrega por Drive pendiente» con la causa concreta y reintenta únicamente esa transferencia. Un visor local se presenta como tal si llega a utilizarse. Los datos privados permanecen fuera de GitHub.
