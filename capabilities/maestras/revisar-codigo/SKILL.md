---
name: revisar-codigo
description: "Revisa un cambio por dos vías separadas, lo que se pidió y cómo está hecho, y verifica cada hallazgo antes de contarlo. Úsala para revisar una rama, una PR o un diff, y también para responder a una revisión recibida (code review, pull request, PR, diff)."
---

# Revisar código

Un hallazgo útil describe una entrada concreta y el resultado equivocado que produce. Lo demás es opinión y se etiqueta como tal.

## 1. Fija el objeto

Resuelve la base y comprueba que la diferencia no está vacía. Incluye archivos sin seguimiento. Lee la diferencia completa; si se corta, abre los archivos. Por encima de unas 400 líneas, propón dividirla o avisa de que la atención se reparte.

## 2. Revisa por dos vías, sin mezclarlas

**¿Hace lo que se pidió?** Con el encargo delante: qué falta, qué sobra, qué se ha interpretado distinto.

**¿Está bien hecho?** Corrección, errores tragados, concurrencia, compatibilidad, datos, seguridad, rendimiento en caminos reales, claridad y pruebas que comprueban algo.

Si hay subagentes, cada vía va en uno con contexto limpio. Si no, hazlas en dos pasadas y dilo.

## 3. Busca lo que rompe en otra parte

La lista de quién llama se obtiene con una búsqueda. El daño suele estar donde la búsqueda no llega: el JSON que consume otro servicio, una columna, un permiso, el orden de cierre, una versión fijada de una dependencia. Identifica **el hecho del que depende que el cambio sea seguro** y demuéstralo ejecutando algo.

## 4. Intenta tumbar cada hallazgo

Antes de informar: ¿ya está resuelto en otro sitio?, ¿puede llegar esa entrada?, ¿lo cubre una prueba?, ¿ya ocurría antes del cambio? Descarta lo que no se sostenga. Marca como **sin verificar** lo que no puedas comprobar.

## 5. Informa

| Gravedad | Criterio |
|---|---|
| Bloquea | Pierde datos, abre un agujero o incumple el encargo |
| Importante | Falla en un uso previsible |
| Menor | Molesta o confunde |

Para cada uno: `archivo:línea`, escenario, consecuencia y arreglo. Omite lo que ya vigila el formateador. Si no hay nada relevante, dilo y cuenta qué miraste y qué no.

## Recibir una revisión

1. Lee todo antes de tocar nada y aclara lo que no entiendas; los puntos suelen estar relacionados.
2. Comprueba cada comentario contra el código. Quien revisa también se equivoca.
3. Responde con el cambio o con la razón técnica para no hacerlo. Sobran los agradecimientos de cortesía.
4. Arregla de uno en uno y prueba cada vez.

## Límites medidos

Añadir más revisoras no garantiza más defectos encontrados, y todas generan falsas alarmas en código limpio. Cambiar de proveedor reduce el sesgo compartido, pero los errores siguen correlacionados. Quien escribió el cambio no debería ser su única revisora.
