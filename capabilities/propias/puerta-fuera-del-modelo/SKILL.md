---
name: puerta-fuera-del-modelo
description: "Diseña o revisa el control que decide cada acción de un agente desde código externo, falla cerrado y deja recibo. Úsala al crear hooks, permisos, políticas o guardarraíles de agentes (guardrails, hooks, policy, permission gate, fail closed)."
---

# Una puerta fuera del modelo

El modelo puede equivocarse o dejarse convencer por lo que lee. Los límites que importan viven en código pequeño y con pruebas.

## Qué decide

Para cada acción: ¿hay permiso vigente?, ¿está dentro del ámbito?, ¿la orden es exactamente una de las permitidas?, ¿queda presupuesto?, ¿ha caducado?

## Reglas de diseño

- **Ante un error, un tiempo agotado o una entrada rara, bloquea.**
- Resuelve la ruta real antes de comparar, con enlaces incluidos.
- Rechaza órdenes encadenadas, redirecciones y sustituciones en vez de intentar entenderlas todas.
- Analizar el texto de una orden no dice qué hará el proceso. Para eso hace falta **aislamiento del sistema operativo**: archivos, red y procesos.
- El agente no puede escribir en la puerta, en su configuración ni en la evidencia.
- Aprobar exige un gesto de la persona en un canal ajeno al agente, ligado al contenido exacto y de un solo uso.
- **Leer debe seguir siendo posible.** Un control que impide mirar inutiliza al agente sin proteger nada.
- **El rechazo explica la causa y la salida.** Ese texto es lo próximo que leerá el modelo; uno vago provoca rodeos.
- Un recibo por efecto, encadenado para detectar cambios.

## Pruebas que no pueden faltar

1. Cada «nunca» tiene una prueba que intenta hacerlo.
2. Las pruebas pasan por el punto de entrada real, tal como está instalado. Un control puede pasar sus pruebas y no estar conectado.
3. Quita el control: alguna prueba debe fallar.
4. Mide también los **bloqueos indebidos** con trabajo legítimo.

## Declara lo que no cubre

Lo que el harness no le muestra, lo que hace por dentro una orden permitida, la red si no se aísla, y las acciones de otro programa con el mismo usuario. Un límite escrito evita una confianza falsa.
