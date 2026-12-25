---
name: depurar-causa-raiz
description: "Encuentra la causa de un fallo antes de tocar el código y demuestra que el arreglo la elimina. Úsala ante un bug, un test roto, un fallo intermitente, un error de compilación o una regresión (debug, root cause, flaky test, error, bug)."
---

# Depurar hasta la causa raíz

El trabajo principal es conseguir una señal que se ponga roja con *este* fallo. Con ella, la causa aparece. Sin ella, cualquier teoría parece buena.

## 1. Construye la señal

Consigue **una orden** que reproduzca el síntoma exacto que describió la persona. Prueba, por este orden: un test en el punto más cercano; una petición o una llamada de CLI con entrada fija; un navegador sin interfaz; una traza real reproducida en local; un arnés desechable con lo mínimo; entradas aleatorias; `git bisect`; la versión vieja y la nueva con la misma entrada.

La señal sirve si ya la has ejecutado, falla por el motivo correcto, da siempre el mismo veredicto y tarda segundos. Oculta los secretos en todo lo que muestres.

**Si es intermitente**, sube la frecuencia: repite cien veces, añade carga, estrecha las ventanas de tiempo. Con un 50 % se puede trabajar; con un 1 %, no.

**Si no puedes construirla**, dilo, enumera lo que probaste y pide acceso al entorno, una captura sin datos sensibles o permiso para instrumentar. No sigas a base de hipótesis.

## 2. Redúcela

Quita entradas, configuración y pasos de uno en uno, y vuelve a ejecutar tras cada corte. Termina cuando quitar cualquier pieza haga desaparecer el fallo.

## 3. Localiza la capa

En un sistema con varias piezas, registra qué entra y qué sale en cada frontera antes de opinar. Sigue el valor malo hacia atrás hasta donde nace. Compara con un caso parecido que funcione y anota todas las diferencias, también las que «no pueden importar».

## 4. Plantea varias causas

Escribe entre tres y cinco, ordenadas, cada una con su predicción: «si es X, al cambiar Y el fallo desaparece». La que no prediga nada, fuera. Prueba una variable cada vez y empieza por la que descarta más.

## 5. Arregla en el origen

1. Convierte el caso reducido en un test y míralo fallar.
2. Busca a todos los que llaman al código afectado y arregla una vez, donde nace el problema.
3. Un cambio por vez, sin mejoras de paso.
4. Comprueba que pasa. Retira el arreglo y comprueba que vuelve a fallar. Restáuralo.
5. Ejecuta la señal original y el resto de las pruebas.
6. Quita la instrumentación.

## Cuándo parar

- **Tres arreglos fallidos**: el problema está en el diseño o en tu modelo del sistema. Cuenta lo aprendido antes del cuarto.
- **La misma acción repetida con variantes superficiales** es un bucle.
- **El fallo es del entorno** (disco, cuota, sesión caducada): dilo así. No toques el código para esquivarlo.

## Entrega

Síntoma, causa con su prueba, cambio, orden que lo demuestra y qué quedó sin comprobar. Si solo quitaste el síntoma, dilo.
