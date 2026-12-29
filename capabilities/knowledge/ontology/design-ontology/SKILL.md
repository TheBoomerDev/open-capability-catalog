---
name: design-ontology
description: "Models the concepts, relations and rules of a domain so that people and systems use the same meaning, and checks it with questions. Use it to create ontologies, vocabularies, taxonomies, knowledge graphs or a common language (OWL, SKOS, SHACL, RDF)."
---

# Design an ontology

There is no single correct model. There is one that answers your questions with the least commitment.

## 1. Competency questions

Write ten to twenty real questions it must answer, with their expected answer. They are both the scope and the tests. Note what stays out.

## 2. Reuse

Look for existing vocabularies: Dublin Core, schema.org, PROV, SKOS, FOAF, GS1, SNOMED or your sector's standard. Check licence and maintenance. Link instead of copying, and do not force an equivalence that is only similar.

## 3. Choose the simplest language that is enough

| You need | Use |
|---|---|
| Terms, synonyms and hierarchy | **SKOS** |
| Shared classes and properties | **RDFS** |
| Deducing new facts | **OWL** |
| Validating that data are complete | **SHACL** |
| A team's internal vocabulary | A Markdown glossary with identifiers |

OWL assumes that what is not stated might be true; SHACL checks what is there. Confusing them yields validations that never fail.

## 4. Model

1. Gather terms from texts and people. Merge synonyms and split words with two meanings.
2. Decide what is a **class**, what is an **instance**, what is a **relation** and what is only an **attribute**.
3. For each “is a”, check that everything true of the parent is true of the child. “Is part of”, “plays the role of” and “was” are different relations.
4. Define each concept in a sentence that lets you decide whether a case belongs. Add one example that does and one that does not.
5. Give stable identifiers without meaning. Labels change; identifiers do not.
6. Record provenance, dates and units. A post or a price holds for a period.

## 5. Check separately

That it can be read, that it is consistent when reasoning, that the data meet the constraints, that it answers the questions and that an expert recognises it as their domain. Include cases that **must** fail. In SHACL, ask for the node, the field and the rule that is missing: an authorisation without an expiry date breaks a `sh:minCount 1`. Whether it is **still in force today** is another question, and is decided apart. Whatever has not been run is recorded as “unchecked”.

When moving the graph to another store, compare before and after: number of nodes and of relations by type, ends of each relation, identifiers, and the competency questions with the same answer. Matching totals can hide relations that changed ends.

## 6. Govern

A responsible person, a version and a change log. Whatever a model generates enters as a draft and is certified by a person. A retired term is marked and points to its replacement; its identifier is not reused.

If it has to answer about data, tie each concept to the table and the column that hold it: “customer who left” is a definition **and** a filter. Whoever may not read the table does not see the link.

What a program brings from a wiki or a glossary stays in a layer of its own, with its source and its date, until somebody promotes it. Where the two differ, the certified definition wins. A load that would empty most of a source stops and asks: the source was probably cut.

## Smells

A class for every possible value. Hierarchies over five levels deep with no questions using them. Relations called “related to”. A model that copies the current tables with their flaws.
