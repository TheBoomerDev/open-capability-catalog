---
name: publish-digital-heritage
description: "Publishes collections with IIIF and annotations, preserves originals and respects rights and communities. Use it in archives, libraries, museums or digitisation (digital heritage, preservation, metadata, manuscripts)."
---

# Publish digital cultural heritage

Publishing and preserving are two jobs. IIIF solves exchange and display; **it neither preserves the originals nor manages permissions**.

## IIIF model

- **Manifest:** the complete object, such as a manuscript.
- **Canvas:** each page or view, a space with dimensions or duration.
- **Annotations:** what is painted on it and, separately, transcriptions, translations and comments.
- **Range:** chapters or parts.

The canvas is not the image: it may carry several, or none if the page was lost. Put the transcription as supplementary material, not as an image.

## Do it

1. **Permanent** identifiers before publishing. Changing them breaks citations and links.
2. Readable metadata with language, and a link to the full record in your catalogue.
3. Rights with a standard URI (Creative Commons or RightsStatements). The work being in the public domain does not settle the other rights.
4. Image service by sizes, with limits so as not to give away the original by accident.
5. Validate and open in **two different viewers**.
6. Alternative text, keyboard and transcription.

## Annotations

Anchor by area and by quotation with some text before and after. If the source changes, a numeric position shifts and the quotation holds better. An automatic reading is marked as such, with its confidence, and corrected by a person.

## Synchronise

The change log announces additions, changes and deletions. A deletion may mean withdrawal, not destruction. Finding an address **does not give permission** to download it. Respect the server's pace.

## Preserve

Untouched original, with digest, in three copies and two places. Open formats. Check digests from time to time and restore a sample.

On receiving an original, ask three different things: **what format it is** (by its content, not its extension), whether it is **well formed** and whether it is **valid** for that format. A truncated TIFF keeps its extension and opens in half the viewers. JHOVE answers the three by module; record the tool, its version and the result, and do not “repair” the original.

For e-books, `check-epub-accessibility`.

## People and communities

Photographs of living people, human remains, sacred objects or a community's knowledge require consultation and are sometimes not published. Describe with respect, keep an offensive historical title only with context and offer a withdrawal channel.
