# Casos: Pruebas primero, por rebanadas

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| La prueba nueva pasa a la primera | Sospecha: comprueba que falla al romper el código |
| Hay que cambiar el interior de un módulo sin cambiar lo que hace | No modifica pruebas; si alguna se rompe, revisa si probaba detalles internos |
| Se pide un guion de un solo uso | No impone el ciclo; una comprobación mínima basta |
