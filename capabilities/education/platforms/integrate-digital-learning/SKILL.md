---
name: integrate-digital-learning
description: "Connects courses, activities and platforms with LTI, H5P, xAPI and Moodle backups, taking care of licences, identity and accessibility. Use it to publish courses, integrate tools or migrate an LMS (SCORM, OER, WCAG, e-learning)."
---

# Integrate accessible, portable digital learning

## Choose the standard

| You need | Use |
|---|---|
| Opening a tool from the LMS with identity | LTI 1.3 |
| Interactive activities | H5P |
| Moving a course between platforms | LMS backup or Common Cartridge |
| Recording experiences outside the LMS | xAPI |
| Old packaged content | SCORM |

Test the way there **and back**: export, import into a clean installation and compare. Something is almost always lost.

## LTI without scares

- Identify by issuer, client and **deployment**. Email is not an identifier.
- Validate signature, issuer, audience, expiry and single-use value. Reading a token is not verifying it.
- The “teacher” role holds in that context, not in all.
- Grades and participant lists ask for separate permissions. Request the minimum.

## Licences

Each piece has its own: the LMS's does not cover the video, nor the course's the photo. A sheet per resource: title, authorship, link, licence and version, changes. *No derivatives* prevents sharing a translation; *share-alike* spreads to your adaptation. Without a clear licence, link.

## Accessibility

WCAG 2.2 level AA over **the whole journey**: entering, learning, submitting and seeing the grade.

1. Everything by keyboard and with visible focus.
2. An alternative to dragging. Extendable time.
3. Correct captions and transcript. Alternative text that says what is needed to learn, without giving the answer.
4. Real contrast, zoom and screen reader, besides the automatic tool.

If a barrier prevents someone from showing what they learned, you are measuring the barrier. Offer another way with the same demand. An accessibility report on a component covers that version and that use, not your course.

## Data

The minimum. Beware of backups that include grades and names. With minors, rules and the school's permission. A deletion date.

## Before opening

Try it as a student, a teacher and a person with a screen reader, from a phone and with a poor connection.
