---
name: design-interface
description: "Designs or improves an interface with a visual direction chosen for that request, avoiding the generic look, and checks it on screen. Use it for pages, applications, components or redesigns (UI, frontend, landing page, UX, CSS)."
---

# Design interfaces with a point of view

The request rules. If it asks for a style, follow it even if you find it overused. Your own judgement applies where the request leaves room.

## 1. Recognise the kind of surface

| The person comes to… | Prioritise |
|---|---|
| Decide (home page, pricing) | One dominant idea and a clear next step |
| Work (application, dashboard) | Fast reading, consistency and known patterns |
| Understand (documentation) | Structure and reading typography |
| Experience something (portfolio, showcase) | The work in front and the interface behind |

**Improving** keeps identity, copy and behaviour. **Redesigning** keeps content and function, and replaces the look. Settle which one it is.

## 2. Write a short plan before the code

- **Subject:** which objects, materials, language or gestures belong to the world of this request.
- **Colour:** four to six values with their role.
- **Typography:** one or two families, scale and weights.
- **Composition:** one sentence per area.
- **Own trait:** one thing only this interface would have.

Read it and ask whether it would serve another client equally well. If so, change it.

## 3. What gives away an automatic page

Cream background with serif and terracotta accent. Black with one acid colour. Purple gradient. Identical cards with the same shadow. Three columns of icon, title and text. A capitals label above every title. Numbering 01, 02, 03 with no sequence. A single word of the headline in italics or another colour. Everything sliding up on scroll. Emojis as icons. Invented figures and testimonials.

None is forbidden. The fault is choosing them by inertia.

## 4. Build

- Reuse the project's components and variables.
- Real content, or marked as an example. No fictitious customers or data that look true.
- Design the states: empty, loading, error, long text, one item and a thousand.
- Buttons say what they do. Errors say what happened and how to get out.
- Motion answers an action or guides the eye once. Respect `prefers-reduced-motion`.
- Keyboard, visible focus, contrast, labels and touch size from the start.

## 5. Look at the result

Take screenshots on mobile and desktop. Check overflow, alignment, hierarchy when squinting and a clean console. Use the main action with mouse and keyboard. Point out the weakest part and fix it before delivering. If you cannot see it, say so.
