---
name: validate-open-data-metadata
description: "Checks the description of a dataset before publishing it in a public portal: DCAT-AP profile and version, compulsory fields, dataset apart from its distributions, licence, publisher and dates that hold. Use it when preparing municipal or state open data (DCAT, metadata, catalogue, data portal, SHACL)."
---

# Validate the metadata of an open dataset

The profile decides what is compulsory. Europe has DCAT-AP, and countries and sectors add their own on top (in Spain, DCAT-AP-ES). Ask which portal it is for, and pin profile **and version** before looking at anything.

## 1. Tell three things apart

| What | It is | Typical error |
|---|---|---|
| **Dataset** | The content, such as “trees of the city” | One per file format |
| **Distribution** | Each way of obtaining it: CSV, API | Putting the licence only in the dataset |
| **Publisher** | Who answers for it | The person who uploads it |

## 2. Check

1. It reads as RDF, in the serialisation the portal accepts.
2. The **SHACL shapes of that version**, with `pyshacl -s shapes.ttl -f human data.ttl`. Report by level: compulsory, recommended, optional.
3. In DCAT-AP the dataset needs at least title and description, and each distribution its access address. The rest depends on the version: do not recite it from memory.
4. Values from controlled lists: theme, frequency, language, file type and spatial area, by their URI and not by their name.
5. What no shape sees: that addresses answer, the licence allows what is promised, the date is that of the data and not of the upload, the frequency is fulfilled, and columns have a description with units.

## 3. Before publishing

Look for personal data in the **content**, also by combination: few people per street and age identify somebody. If there is doubt, it is not published until the data protection officer answers.

## 4. Deliver

What is missing, by level, with the value proposed only when there is a source for it. What nobody has said stays as “to be confirmed by the publisher”. Name the profile, the version and what was not checked.
