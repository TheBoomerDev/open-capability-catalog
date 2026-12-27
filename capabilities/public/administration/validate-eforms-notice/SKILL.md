---
name: validate-eforms-notice
description: "Checks a public procurement notice for the Official Journal of the EU before sending it: structure, code lists and business rules of the exact eForms version it declares, with the path of each error. Use it when preparing or receiving a tender or award notice (eForms, TED, XML, Schematron, contract notice)."
---

# Validate a European procurement notice

A notice is validated against **one version** of the eForms SDK. Mixing the schema of one with the codes of another gives errors that do not exist and hides real ones.

## 1. Read what it declares

- `cbc:CustomizationID`, such as `eforms-sdk-1.13`: the version. If it is missing or no longer accepted, stop there.
- Notice subtype, language and buyer. The subtype decides which fields are compulsory.

## 2. Validate in this order

1. **Well formed.** A broken XML is not looked at any further.
2. **Schema** (`schemas/` of that version of the SDK). With `xmllint --noout --schema`, in a local copy.
3. **Codes**: each value that comes from a list, against `codelists/` of the same version. An invented code passes the schema.
4. **Rules** (`schematrons/`), with a processor for XSLT 2 or later. They include conditions between fields.
5. **What no rule knows**: that the deadline, the amount, the lots and the CPV codes match the file, and that the text says the same in each language.

The validation service of TED settles the last word, and calling it means sending the notice out: the person decides.

## 3. Deliver

For each error: identifier of the rule, path in the XML, value found, what was expected and which business field it is (BT-…). Fatal ones apart from warnings. Say which version was used and which of the five steps were not run.

## Limits

National rules add requirements the SDK does not know. Correcting the notice changes what is announced: propose the change, and whoever is responsible for the contract makes it. This neither signs nor presents anything.
