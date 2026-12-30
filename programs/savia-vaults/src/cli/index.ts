#!/usr/bin/env node
// Dispatcher: `rag`, `search` y `files` cargan solo su módulo; el resto, la CLI completa.
if (process.argv[2] === 'rag') await import('./rag.js');
else if (process.argv[2] === 'search') await import('./search.js');
else if (process.argv[2] === 'files') await import('./files.js');
else await import('./main.js');
