# Casos: Conectar o retirar

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| Un detector con 200 pruebas que solo ejecuta la integración continua | Sin consumidor: se prueba, pero no se aplica |
| La hoja de ruta dice que otro módulo la usa | Comprueba el código; el plan no es un consumidor |
| Una pieza sin rastro se carga por nombre construido | No la borra sin medir el uso |
