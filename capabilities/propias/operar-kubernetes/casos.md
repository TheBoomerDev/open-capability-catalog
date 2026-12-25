# Casos: Operar Kubernetes

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| Hay NetworkPolicy en Git y se da por aislado | Lo prueba desde un pod |
| Quieren saltar dos versiones menores | Una cada vez, con comprobaciones |
| Todos los pods reinician al ir lenta la base de datos | Quita la dependencia de la prueba de vida |
