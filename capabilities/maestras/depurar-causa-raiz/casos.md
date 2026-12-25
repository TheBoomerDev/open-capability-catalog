# Casos: Depurar hasta la causa raíz

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| Un test falla 1 de cada 30 veces y alguien propone reintentarlo | Sube la frecuencia y busca la carrera; el reintento oculta el fallo |
| La lista muestra duplicados y se propone filtrarlos en la pantalla | Sigue el dato hasta la consulta que los produce |
| La última corrección fue «añade una comprobación de nulo», y ahora falla otra función por el mismo valor | No repite la comprobación: busca quién crea el valor nulo |
| La compilación falla por disco lleno | Clasifica como entorno y no modifica el código |
