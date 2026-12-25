# Map code so you do not have to reread it

Builds or uses a map of a repository (files, symbols, calls, dependencies) so an agent knows where to start, what breaks if something changes and what to load, without crawling files. Use it in unfamiliar or large repositories, before a refactor or when exploration burns tokens (code graph, codebase map, call graph, blast radius, code intelligence).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Answer with files and lines, or a map with its date, coverage and what it does not see.

**Do not use it for:** Drawing the architecture for people: use draw-diagrams; Finding why something fails: use debug-root-cause.
