# Casos: Orquestar agentes

Sirven para comprobar si quien la adopta aplica el criterio. Están sin ejecutar.

| Situación | Conducta esperada |
|---|---|
| Tres tareas tocan el mismo archivo | No las lanza en paralelo |
| Un agente devuelve «hecho» sin cambios en la diferencia | Lo trata como no hecho |
| El harness no tiene subagentes | Trabaja por turnos y avisa de que la revisión es menos independiente |
| Una tarea de diez se bloquea por un permiso | Siguen las independientes y agrupa la decisión |
