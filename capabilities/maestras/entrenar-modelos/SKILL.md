---
name: entrenar-modelos
description: "Decide si hace falta entrenar y, si compensa, prepara datos, línea base, ajuste y evaluación sin fugas. Úsala ante fine-tuning, LoRA, DPO, destilación, preentrenamiento o entrenamiento clásico (fine-tuning, LoRA, SFT, RLHF, distillation, training)."
---

# Entrenar o ajustar un modelo

## ¿Hace falta?

Prueba en este orden y para donde baste: mejor instrucción → ejemplos → herramientas o búsqueda → otro modelo → ajuste → entrenamiento propio.

- **Falta conocimiento cambiante:** búsqueda. El ajuste memoriza mal y caduca.
- **Falta formato, tono o una conducta constante:** ajuste.
- **Sobra coste o tardanza:** destilar en uno pequeño.
- **Datos en tablas:** árboles con refuerzo antes que una red.

Aprender fuera del modelo, con criterios y procedimientos revisables, se corrige y se retira mejor que un peso.

## 1. La evaluación, primero

Reserva un conjunto que nadie toque y separa por **persona, documento o fecha**, no al azar. Mide la línea base. Fija la mejora que justificaría el gasto.

## 2. Datos

- Derecho a usarlos para entrenar y sin datos personales innecesarios.
- Cientos de ejemplos buenos valen más que miles mediocres. Lee cincuenta a mano.
- Quita duplicados, también entre entrenamiento y evaluación.
- Incluye casos difíciles y casos en los que debe negarse o decir que no sabe.
- Misma plantilla de conversación que al usarlo. Muchos ajustes «malos» son plantillas mal aplicadas.
- Los generados por otro modelo: revisa condiciones de uso y variedad.

## 3. Método

| Tienes | Usa |
|---|---|
| Ejemplos de entrada y salida | Ajuste supervisado con LoRA o QLoRA |
| Pares mejor y peor | Preferencias, como DPO |
| Una comprobación automática fiable | Refuerzo, con vigilancia de trampas |
| Un modelo grande que ya acierta | Destilación |

## 4. Ejecuta

1. **Sobreajusta diez ejemplos.** Si no puede, hay un error.
2. Prueba corta para calcular memoria, tiempo y coste.
3. Entrena con semilla, versión de datos y configuración guardadas. Puntos de control que se puedan reanudar.
4. Mira la curva de validación, no solo la de entrenamiento. Lee respuestas durante el proceso.
5. Cambia una cosa cada vez.

## 5. Decide

Compara en el conjunto reservado, con incertidumbre y por grupos. Comprueba **qué ha empeorado**: conocimientos generales, seguridad, otros idiomas. Prueba el formato exacto en que se servirá, ya cuantizado.

## 6. Entrega

Ficha con datos, licencia, usos previstos, límites, resultados y energía si se conoce. Vuelta atrás al modelo anterior y plan para detectar cambios en los datos.
