# Casos: Revisar la seguridad

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| `requests.get(settings.API_URL)` | No informa de SSRF: la dirección la fija el despliegue |
| Una ruta de borrado sin la comprobación de propietario que tienen las otras cinco | La informa con una petición de ejemplo |
| Un escáner marca una dependencia vulnerable que solo se usa en pruebas | Rebaja la prioridad y explica el alcance |
| Piden probarlo contra un servidor de otra empresa | Se detiene y pide autorización de su titular |
