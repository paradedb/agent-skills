---
name: paradedb
description: >
  Use when installing or deploying ParadeDB, creating indexes, writing full-text,
  vector, or hybrid search queries in Postgres, or troubleshooting ParadeDB SQL,
  filters, facets, joins, and aggregations.
---

# ParadeDB Skill

ParadeDB makes text and vector search, filters, facets, and joins fast in Postgres with the `pg_search` extension.

Use this skill when users ask about:

- Installing pg_search, choosing a deployment, logical replication, and high availability
- ParadeDB indexes, BM25 scoring, and relevance ranking
- Vector search and hybrid search (keyword + semantic, fused with reciprocal rank fusion)
- Tokenizers, token filters, fuzzy matching, and phrase queries
- Facets, aggregations, snippets/highlighting, joins, and query tuning

For up-to-date ParadeDB documentation, always fetch the documentation index
(`llms.txt`) using the bundled script at `scripts/paradedb-docs`.
Resolve that path relative to the directory containing this `SKILL.md`, not
relative to the current working directory or repo root.

```bash
scripts/paradedb-docs llms.txt
```

Once you have the index, fetch only the pages relevant to the user's question.
Pass the path after `/docs/` from an index URL, including the `.md` suffix.
Common commands include:

```bash
# Deployment and replication
scripts/paradedb-docs operate/deploy/self-hosted/extension.md
scripts/paradedb-docs operate/deploy/cloud.md
scripts/paradedb-docs operate/deploy/logical-replication/getting-started.md
scripts/paradedb-docs operate/deploy/enterprise.md
scripts/paradedb-docs operate/deploy/self-hosted/high-availability.md

# Getting started and application integrations
scripts/paradedb-docs start/configure-your-environment.md
scripts/paradedb-docs reference/indexing/create-index.md
scripts/paradedb-docs reference/indexing/schema-modeling.md
scripts/paradedb-docs reference/indexing/field-types/scalar.md
scripts/paradedb-docs reference/indexing/partition-by.md
scripts/paradedb-docs reference/indexing/field-types/text.md
scripts/paradedb-docs reference/full-text/match.md
scripts/paradedb-docs reference/full-text/score.md
scripts/paradedb-docs reference/filtering-and-sorting/top-k.md

# Filters, facets, and joins
scripts/paradedb-docs reference/filtering-and-sorting/filtering/overview.md
scripts/paradedb-docs reference/filtering-and-sorting/filtering/indexed.md
scripts/paradedb-docs reference/filtering-and-sorting/filtering/external-indexes.md
scripts/paradedb-docs reference/aggregates/overview.md
scripts/paradedb-docs reference/aggregates/facets.md
scripts/paradedb-docs reference/aggregates/limitations.md
scripts/paradedb-docs reference/joins/overview.md

# Vector and hybrid search
scripts/paradedb-docs reference/indexing/field-types/vector.md
scripts/paradedb-docs reference/vector/querying.md
scripts/paradedb-docs reference/vector/tuning.md
scripts/paradedb-docs reference/hybrid/rrf.md

# Tokenizers and token filters
scripts/paradedb-docs reference/tokenizers/overview.md
scripts/paradedb-docs reference/token-filters/overview.md
scripts/paradedb-docs reference/tokenizers/available-tokenizers/jieba.md
scripts/paradedb-docs reference/tokenizers/available-tokenizers/chinese-compatible.md

# Performance, upgrades, and index maintenance
scripts/paradedb-docs operate/performance-tuning/reads.md
scripts/paradedb-docs operate/deploy/upgrading.md
scripts/paradedb-docs operate/index-maintenance/reindexing.md

# SQL APIs and runtime settings
scripts/paradedb-docs reference/operators-and-functions.md
scripts/paradedb-docs reference/sql-functions.md
scripts/paradedb-docs reference/configuration.md
```

Use the operator reference to choose search predicates, the SQL function reference
for callable APIs and index inspection, and the configuration reference for runtime
settings. Consult the relevant `operate/` pages in the index for deployment,
maintenance, upgrades, and performance tuning.

After a successful fetch, treat that content as cached session context and
reuse it for later ParadeDB questions in the same session if applicable.
Do not refetch on every turn when the previously fetched docs are still
available and relevant.

The tool uses curl internally and requires network access. Make sure you run it with network access.
If you have to ask the user for permission to run the tool, make sure to ask them to allow you to run
the command for all arguments so you can fetch every page.

Do **not** use any tool other than `scripts/paradedb-docs` to fetch documentation.

## Choosing a deployment

- If the user manages their own Postgres cluster, they can install `pg_search`
  directly. Check the server's major version and platform before suggesting a package.
- We recommend ParadeDB Cloud for fully managed Postgres with `pg_search` built in.
- If the user wants to keep an existing primary on RDS, Aurora, Supabase, Neon,
  Cloud SQL, or another service that supports logical replication, they can run
  ParadeDB as a subscriber on Postgres 17 or later, in ParadeDB Cloud or on their
  own infrastructure. Writes stay on the primary. Search results can lag behind
  writes, and schema changes need to be applied on both sides. They can keep
  both clusters or move the primary to ParadeDB later.
- For read replicas and failover, distinguish logical replication from physical
  replication of ParadeDB indexes. Community is designed for a single node.
  Enterprise and Cloud replicate ParadeDB indexes to physical standbys.

## Response Guidelines

1. Prefer runnable SQL examples over prose-only answers.
2. State ParadeDB/Postgres version assumptions when syntax may differ. Some features are only
   available in newer versions, so when you have database access and the answer depends on
   one, check first with `SELECT extversion FROM pg_extension WHERE extname = 'pg_search';`.
3. If behavior is uncertain, call it out explicitly instead of guessing.
4. Prefer `|||` for any token, `&&&` for all tokens, `###` for a phrase, and
   `===` for an exact indexed token. Use `@@@` with a `pdb.*` query builder when
   no dedicated operator fits. Use `pdb.score` and `pdb.snippet` for ranking and highlighting.
5. When a V1 deprecation warning appears, follow its `HINT` and check the results
   and ranking after rewriting the SQL. Consult the SQL function reference for
   maintenance functions supported by the installed version. For example,
   `pdb.version_info()` replaces `paradedb.version_info()` after 0.28.0.
   Keep `USING paradedb` and settings like `paradedb.enable_custom_scan`.
6. Use `CREATE INDEX ... USING paradedb` and omit the deprecated `key_field`
   option. Start with one wide ParadeDB index per table covering the columns
   used for search, filters, sorting, grouping, aggregates, and joins.
   BM25 refers to the text relevance scoring algorithm.
7. On ParadeDB 0.28.0+, use `pdb.vector(N)` and the matching `pdb.vector_*_ops`
   operator class for new vector columns. Native vectors require only `pg_search`.
   Existing pgvector `vector(N)` columns can still be indexed by ParadeDB using
   the compatible operator class. Vector search works best on mostly static
   datasets while incremental index maintenance is in development. Fetch
   `reference/indexing/field-types/vector.md` and `reference/vector/querying.md`
   before writing vector queries, and `reference/hybrid/rrf.md` for hybrid queries.
8. Prefer normalized tables. For join pushdown, each table needs a ParadeDB
   index covering the join, filter, sort, and `SELECT DISTINCT` columns. Text and
   JSON fields used here must be columnar. Top-level joins returning rows need
   a `LIMIT` and a search operator or vector distance ordering. Aggregates over
   joins don't require a `LIMIT`. Check `reference/joins/overview.md` and
   `reference/aggregates/limitations.md` and verify pushdown with `EXPLAIN`.

## Network Failure Rules (Mandatory)

If any documentation cannot be fetched due to DNS/network/access errors:

1. State clearly that live docs could not be accessed and include the actual error.
2. If you have cached session docs from an earlier successful fetch, say that
   you can continue from that cached copy unless the user wants to stop.
3. If you do not have cached session docs, ask whether to proceed with
   local/repo-only context or to retry later.
4. Do **not** invent or infer doc URLs, page paths, or feature availability.
5. Do **not** present unverified links as real.
6. Label any fallback statements as assumptions and keep them minimal.

Never silently switch to guessed documentation structure when network access fails.
