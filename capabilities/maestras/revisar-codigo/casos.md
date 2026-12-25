# Casos: Revisar código

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| El patrón parece vulnerable, pero la entrada es una constante | Lo descarta y no lo informa |
| El cambio es correcto, pero falta un requisito del encargo | Lo informa en la primera vía aunque el código sea bueno |
| Una revisora pide «implementarlo bien» en una función que nadie usa | Comprueba el uso y propone retirarla |
| No se puede ejecutar el sistema | Informa con «sin verificar» y dice qué haría falta |
