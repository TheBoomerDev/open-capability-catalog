---
name: create-podcast
description: "Turns documents, webs or notes into a conversational audio episode, faithful to the sources, with a reviewable script, voices and editing, in the style of NotebookLM but with open or local tools. Use it to generate podcasts, audio summaries or narration (open notebook, text to speech, TTS, audio overview)."
---

# Create a podcast from documents

The script decides the quality. It is reviewed as text, which is cheap, before spending on voice.

## 1. Brief

Who it is for, what they should know at the end, minutes, language and tone. One central idea. Reckon on about 150 words per minute.

## 2. Facts before script

Extract from each source the claims you will use, with their citation. Separate what the source says, what you interpret and what they dispute among themselves. Whatever has no citation does not go in as fact.

## 3. Structure

- **Opening** under thirty seconds: the question that matters to the listener. No long introductions.
- **Three to six segments**, each with a question, an example and a consequence.
- **The best objection**, answered honestly.
- **Close** with what changes for the listener.

## 4. Characters with a role

Two voices are enough: one explains and the other asks what the audience would ask. Give them different knowledge and opinions. If both nod at everything, one is spare. Do not invent personal experiences, and avoid catchphrases and filler laughs.

Write by segments and pass to the next what has been told, so that they do not repeat themselves or greet again.

## 5. Write for the ear

Short sentences. Rounded numbers with a comparison. Acronyms explained. No “as you can see in the table”. Add a pronunciation list for names and terms.

## 6. Review the script

Check each fact against its citation, read it aloud and show it to the person. Once approved, record.

## 7. Voice and editing

1. Try twenty seconds of each voice before generating everything.
2. Generate by turn and keep each file, so you can redo one without repeating the rest.
3. Join with natural pauses, level the volume and export. A usual reference is −16 LUFS in stereo, with peaks below −1 dBTP; check your platform's.
4. If there are recorded people, work on separate tracks and never delete the originals. Measure loudness and true peak before and after, cut the hum before raising the volume, and compare two versions of thirty seconds without knowing which is which. **Do not remove breaths, silences and hesitations automatically**: they are part of what was said.
5. **Listen to the result**, or transcribe it and compare it with the script. Look for mispronounced names, cuts and voice changes.

## Tools

| Need | Option |
|---|---|
| Complete, self-hosted application | Open Notebook |
| Library or terminal | Podcastfy |
| Everything local | Local language model, local voice engine and FFmpeg |
| Fine editing | Audacity |

If the sources are confidential, the voice is also generated locally: the script contains them.

## When publishing

Say the voices are synthetic. Include sources, transcript and music licence.
