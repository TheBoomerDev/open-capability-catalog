---
name: examine-a-document-for-tampering
description: "Examines invoices, contracts, certificates or payslips in PDF or image for signs that they were altered, and says what each sign proves and what it does not. Use it for forged invoice, edited PDF, changed bank account, document authenticity, metadata, digital signature or invoice fraud."
---

# Examine a document for signs of tampering

A sign asks for an explanation; it does not prove intention. Most strange PDFs come from a printer, a scanner or an accounting program.

## 1. Preserve

Ask for the **original file as it arrived**, with the message that brought it, not a printout or a forward. Work out its SHA-256, write down who gave it and when, and work on a copy. Open nothing with macros or links outside an isolated machine.

## 2. The file

| Look at | With | What it may say |
|---|---|---|
| Dates, program, author | `pdfinfo`, `exiftool` | An invoice of March created in October with an image editor |
| Versions kept inside | count `%%EOF`; `qpdf --show-xref` | It was saved again after being created. The first version can sometimes be recovered |
| Signature | validation of the signature and of what it covers | What changed **after** signing |
| Fonts | `pdffonts` | One figure in another font or another subset |
| Images and layers | `pdfimages -list` | A patch over the amount, a pasted logo or signature |
| Text against appearance | `pdftotext -layout` beside the page | The hidden text gives the old amount |

A clean file proves nothing either: printing and scanning erases it all.

## 3. The page

At high magnification: alignment, spacing, sharpness, background and edge of the figures. The same signature, identical to the pixel, in two documents is a copy. Compare with **three authentic ones from the same issuer and the same period**; without them, half of what looks strange is their usual template.

## 4. The content

It betrays more than the pixels: sums and tax that do not add up, number out of series or repeated, date on a holiday, tax identifier with a wrong check digit, address or account that belongs to somebody else, goods that nobody received. Compare it with the order, the delivery note, the ledger and the payment.

## 5. Confirm outside

Call the issuer on a telephone number you **already had**, not the one in the document, and ask for their copy. Before paying to a new account, always.

## 6. Say it

Table: document, sign, how it was seen, innocent explanations, what would settle it. Three levels: *without signs*, *signs that need explaining*, *altered after issue, demonstrated*. “Forged” and “by whom” are not said from here.
