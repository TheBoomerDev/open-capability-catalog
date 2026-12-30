// Core types for SaviaVaults

export interface VaultConfig {
  name: string;
  path: string;
  allowedExtensions: string[];
  deniedPaths: string[];
  maxDepth: number;
  maxFileSize: number;
  schemaDir?: string;
  /** Nivel de la cúpula; con él, las notas de nivel superior no se sirven. Sin él (CLI local), todo. */
  confidentiality?: string;
}

export interface Frontmatter {
  title?: string;
  tags?: string[];
  created?: string;
  modified?: string;
  [key: string]: unknown;
}

export interface Note {
  path: string;
  name: string;
  frontmatter: Frontmatter;
  tags: string[];
  content: string;
  created: string;
  modified: string;
}

export interface SearchQuery {
  query: string;
  maxResults?: number;
  pathPrefix?: string;
  /** Enriquecer con score del grafo (context enrichment). */
  enrich?: boolean;
  /** Incluir deprecated/superseded/archived y vencidos (def. `DEFAULT_INCLUDE_STALE`). */
  includeStale?: boolean;
  /** Estados excluidos cuando `includeStale` es falso (def. los de RAG). */
  excludeStatuses?: string[];
}

export interface SearchResult {
  path: string;
  score: number;
  snippet: string;
  tags: string[];
  /** Solo si la consulta lleva un identificador con forma de código. */
  exactMatch?: boolean;
  warnings?: string[];
}

export interface VaultStats {
  name: string;
  noteCount: number;
  totalSize: number;
  commitCount?: number;
  /** Notas fuera de nivel (ocultas); solo el número. */
  outOfLevel?: number;
  /** Notas en cuarentena (clasificación explícita no interpretable); solo el número. */
  quarantined?: number;
}

export interface CommitEntry {
  hash: string;
  date: string;
  message: string;
}

export interface Receipt {
  vault: string;
  path: string;
  contentHash: string;
  signature: string;
  timestamp: string;
  /** Whether the write is in the history of the dome. */
  committed: boolean;
}
