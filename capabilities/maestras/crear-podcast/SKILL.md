---
name: crear-podcast
description: "Convierte documentos, webs o notas en un episodio de audio conversado, fiel a las fuentes, con guion revisable, voces y montaje, al estilo de NotebookLM pero con herramientas abiertas o locales. Úsala para generar podcasts, audioresúmenes o locuciones (podcast, NotebookLM, open notebook, text to speech, TTS, audio overview)."
---

# Crear un podcast a partir de documentos

El guion decide la calidad. Se revisa en texto, que es barato, antes de gastar en voz.

## 1. Encargo

Para quién es, qué debe saber al terminar, minutos, idioma y tono. Una idea central. Calcula unas 150 palabras por minuto en español.

## 2. Hechos antes que guion

Extrae de cada fuente las afirmaciones que usarás, con su cita. Separa lo que dice la fuente, lo que interpretas y lo que discuten entre ellas. Lo que no tenga cita no entra como dato.

## 3. Estructura

- **Arranque** de menos de treinta segundos: la pregunta que importa a quien escucha. Sin presentaciones largas.
- **Tres a seis tramos**, cada uno con una pregunta, un ejemplo y una consecuencia.
- **La mejor objeción**, contestada con honestidad.
- **Cierre** con lo que cambia para quien escucha.

## 4. Personajes con función

Dos voces bastan: una explica y la otra pregunta lo que preguntaría el público. Dales conocimientos y opiniones distintos. Si ambas asienten a todo, sobra una. No inventes experiencias personales, y evita muletillas y risas de relleno.

Escribe por tramos y pasa al siguiente lo ya contado, para que no se repitan ni vuelvan a saludar.

## 5. Escribe para el oído

Frases cortas. Números redondeados y comparados. Siglas explicadas. Nada de «como ves en la tabla». Añade una lista de pronunciación para nombres y términos.

## 6. Revisa el guion

Contrasta cada dato con su cita, léelo en voz alta y enséñaselo a la persona. Una vez aprobado, se graba.

## 7. Voz y montaje

1. Prueba veinte segundos de cada voz antes de generar todo.
2. Genera por intervención y guarda cada archivo, para poder rehacer una sin repetir el resto.
3. Une con pausas naturales, iguala el volumen y exporta. Una referencia habitual es −16 LUFS en estéreo, con picos por debajo de −1 dBTP; comprueba la de tu plataforma.
4. **Escucha el resultado**, o transcríbelo y compáralo con el guion. Busca nombres mal dichos, cortes y saltos de voz.

## Herramientas

| Necesidad | Opción |
|---|---|
| Aplicación completa y propia | Open Notebook |
| Biblioteca o terminal | Podcastfy |
| Todo en local | Modelo de lenguaje local, motor de voz local y FFmpeg |
| Edición fina | Audacity |

Si las fuentes son confidenciales, la voz también se genera en local: el guion las contiene.

## Al publicar

Di que las voces son sintéticas. Incluye fuentes, transcripción y licencia de la música.
