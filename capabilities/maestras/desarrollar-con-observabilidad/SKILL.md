---
name: desarrollar-con-observabilidad
description: "Usa trazas, métricas y registros como parte del desarrollo: define qué deberá verse, instrumenta, observa una ejecución real y corrige con pruebas de antes y después. Úsala en desarrollo dirigido por observabilidad o por resultados, y ante fallos que las pruebas no ven (ODD, observability-driven, outcome-driven, OpenTelemetry, traces)."
---

# Desarrollar guiándose por lo observado

ODD se usa con dos sentidos que se complementan: desarrollo dirigido por la **observabilidad**, que mira qué hace el sistema, y por los **resultados**, que mira si sirvió. Aquí van juntos.

## Antes de programar

1. **Resultado:** qué cambia para quien lo usa y con qué dato se verá.
2. **Preguntas:** ¿qué querré saber cuando falle? ¿Quién lo sufrió, dónde tardó, qué decidió?
3. **Señales** que las contestan. Si ninguna decisión depende de una señal, no la añadas.

## Instrumenta

- Una traza por petición, de extremo a extremo, con el contexto propagado también en colas.
- Atributos con los que quieras filtrar: versión, tipo de cliente, tamaño, resultado.
- Nombres estándar de OpenTelemetry antes que propios.
- Nada de datos personales, claves ni contenido completo.
- En agentes: modelo, tokens, coste, herramienta, reintentos y motivo de parada.

## Observa

1. Escribe un **escenario repetible**: una orden, datos fijos y estado inicial.
2. Anota versión y hora. Calienta y descarta las primeras ejecuciones.
3. Ejecuta y **predice antes de mirar**. Lo que sorprende es lo valioso.
4. Busca consultas repetidas, esperas en serie, errores tragados, reintentos ocultos y trabajo que nadie pidió.

## Corrige y compara

Cambia una cosa. Repite el **mismo** escenario. Compara con varias muestras y percentiles. Conserva la traza de antes y la de después como prueba. Si no mejora, deshaz.

Convierte cada hallazgo en una comprobación: un límite de consultas, un tiempo máximo o una traza esperada en las pruebas.

## En producción

Entrega a pocos usuarios, mira la señal prevista y decide: ampliar, corregir o retirar. Una función sin la señal acordada no está terminada. Y si a las semanas nadie obtuvo el resultado, retírala.
