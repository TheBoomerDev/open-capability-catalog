# Casos: Diseñar módulos y APIs

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| Un servicio nuevo «por si algún día cambia la base de datos» | Pregunta por la segunda implementación real |
| Una operación de cobro puede reintentarse | Exige clave de idempotencia |
| Se quiere corregir una errata en un mensaje de error público | Comprueba si alguien depende del texto y propone un código estable |
