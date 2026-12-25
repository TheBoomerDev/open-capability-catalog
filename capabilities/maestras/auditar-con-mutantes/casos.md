# Casos: Auditar pruebas con mutantes

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| Se elimina la comprobación de permisos y todo sigue en verde | Superviviente prioritario |
| Cambiar `i++` por `++i` no se detecta | Equivalente, justificado |
| Falla por tiempo agotado | Comprueba si es un bucle causado por el mutante antes de contarlo |
