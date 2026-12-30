---
name: look-up-java
description: "Answers a question about Java, the JVM, Spring, Jakarta EE or persistence from a checked reference, reading only the section that speaks of it, and says for which version it holds. Use it to know how something works, which version brought it or what changes when upgrading, and to study for an interview (virtual threads, garbage collection, generics, records, streams, Optional, JPA, Kafka, Flyway, Java 8 to 27)."
---

# Look up Java

Java changes twice a year, and an answer from memory mixes versions. [JavaDev Bible](https://karlete.github.io/javadevbible/javabible/index.html) explains 106 topics in English and in Spanish, with code. Each page says against which version it was checked, and on what day.

## 1. Fix the version before the question

`maven.compiler.release` or `java.version` in `pom.xml`, the toolchain in `build.gradle`, or `java -version`. What is right in Java 25 may not compile in 17. With no project, take the current long-term version and say so.

## 2. Have the reference at hand

Once, outside the person's project. It is 10 MB of text and runs nothing. If a download was not foreseen, ask first.

```bash
git clone --filter=blob:none --no-checkout https://github.com/karlete/javadevbible && cd javadevbible
git sparse-checkout set javabible/topics javabible/es/topics
git checkout 7c76ff19d9e4b5d016b56b793fb45803a2f2bb08
```

## 3. Find the section and read only that one

With `find-doc-section`, a tool of this catalogue. `javabible/topics` is in English and `javabible/es/topics` in Spanish.

```bash
python3 tool.py javabible/topics virtual threads pinned
python3 tool.py javabible/topics --read "advanced/multithreading.html#virtual-threads-java-21--the-game-changer"
```

Search with two or three words that its author would use, not with the whole question. Look at the first three before choosing: an “Interview Questions” section often comes first and only gives the short answer. If two attempts bring nothing, the reference does not cover it: say so and go to the official documentation.

## 4. Answer for their version

- First what they asked, for the version they have. If it needs a later one, say which, and what is done until then.
- If the example uses something their version lacks (`var`, records, a text block), rewrite it.
- What is in preview needs `--enable-preview` and can change in the next version: do not recommend it for production.
- Say where it comes from: page, section and what the page says it was checked against, with the link `https://karlete.github.io/javadevbible/javabible/topics/<page>`.

## 5. Confirm what a decision rests on

It is the work of one person, who reviews it by hand. Before a default value, a removal, a date of support or something about security decides a release, confirm it in the official source: the JEP in openjdk.org, the API documentation of that version, or the release notes of Spring. If they disagree, the official one wins, and say so.

To change code, and not only explain it, search the catalogue for the method of that matter: concurrency, profiling, tests, Maven, Spring, Quarkus and Micronaut have theirs.
