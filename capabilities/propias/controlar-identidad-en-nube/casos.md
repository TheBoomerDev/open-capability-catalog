# Casos: Controlar identidades y permisos en la nube

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| Una confianza OIDC admite `repo:org/*` | La limita a repositorio y entorno |
| Se retiró el permiso y sigue entrando | Testigo o caché; mide y corta la sesión |
| La frontera permite S3 y la persona cree que ya tiene acceso | Explica que falta la concesión |
