# Casos: Evaluar una búsqueda de conocimiento (RAG)

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| El resultado cambia al reordenar las colecciones | Defecto de la fusión |
| Sube el recall al duplicar k | Mira también el contexto enviado y la respuesta final |
| La pregunta no tiene respuesta en el corpus | Debe callar, no devolver lo menos malo |
