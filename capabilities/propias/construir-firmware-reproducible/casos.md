# Casos: Construir firmware reproducible

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| Dos compilaciones difieren en cuatro bytes | Busca marca de tiempo o ruta |
| El SDK está en «master» | Fija el commit antes de comparar |
| Quieren activar el arranque seguro | Advierte de que es irreversible y ensaya en una placa sacrificable |
