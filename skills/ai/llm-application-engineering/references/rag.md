# Retrieval-Augmented Generation

Detail for building, tuning, and debugging retrieval pipelines. Treat retrieval and generation as two systems with separate metrics: most "the model hallucinated" bugs are retrieval misses.

## Decide whether you need RAG

- Corpus fits comfortably in the context window and changes rarely: put the documents in the prompt (with caching) and skip retrieval.
- Users search by exact identifiers, codes, or names: lexical search (BM25 or the database's full-text search) may be enough.
- Large, private, or frequently changing corpus with natural-language questions: build RAG.

## Ingestion

- Parse documents into clean text while keeping structure: headings, lists, tables, code blocks, page numbers. Bad parsing (merged columns, lost tables, repeated headers/footers) caps quality no matter what follows.
- Store per chunk: source document ID, URL or path, section heading path, position, last-modified time, content hash, access-control attributes (tenant, groups), and the embedding model version.
- Deduplicate near-identical documents; duplicates crowd the top-k and skew answers.

## Chunking

- Split on structural boundaries (sections, paragraphs, functions) before falling back to token-length splits.
- Size chunks so one chunk can answer a typical question on its own; small chunks lose context, large ones dilute relevance and cost tokens. Tune size against your retrieval eval, not by rule of thumb.
- Prepend context that the chunk lacks on its own (document title, heading path, a one-line document summary) so it embeds and reads correctly in isolation.
- Use modest overlap only when content flows across boundaries; overlap inflates the index and produces duplicate hits.
- Handle tables and code specially: keep a table with its header row, keep a function whole.

## Embeddings

- Choose the embedding model by evaluating on your own queries; check the provider's current docs for dimensions, input limits, and language support.
- Record the embedding model and version on every vector. Changing models requires re-embedding the whole corpus - vectors from different models are not comparable.
- Use the same preprocessing for queries and documents, and any query/document prefixes the model requires.
- Normalize vectors if the index's distance metric expects it.

## Retrieval

- **Hybrid retrieval** (lexical + vector, merged with reciprocal rank fusion or a weighted score) is a strong default: vectors handle paraphrase, lexical handles exact terms, IDs, and rare words.
- **Metadata filters** run inside the query, not after: tenant, permissions, document type, date range. Post-filtering a top-k can return zero results and leaks timing information.
- **Access control MUST be enforced at retrieval time** using the requesting user's identity. Never retrieve unauthorized chunks and ask the model not to mention them.
- **Query transformation** (rewriting conversational follow-ups into standalone queries, splitting multi-part questions) helps chat interfaces; evaluate it, since it adds a call and latency.
- **Reranking:** retrieve a wider candidate set (for example several dozen) cheaply, then rerank with a cross-encoder or reranking model and keep the top few. This usually beats increasing k.
- Set a relevance threshold so irrelevant chunks are dropped rather than always passing the top-k; let the generator say "not found".

## Generation with citations

- Give each chunk a stable short ID in the prompt and require the answer to cite IDs for each claim.
- Validate citations in code: every cited ID must be one that was supplied; optionally check the cited chunk contains supporting text.
- Instruct the model to answer only from the supplied context and to return the not-found value otherwise. Measure how often it complies.
- Render citations as links to the source so users can verify.

## Freshness and maintenance

- Re-index incrementally on document change using content hashes; process deletions so removed or permission-revoked content stops being retrievable promptly.
- Expose `last_updated` metadata and prefer newer versions when documents supersede each other.
- Monitor index size, ingestion failures, and the age of the oldest unsynced change.

## Measuring retrieval

Build a set of queries with the chunk or document IDs that should be retrieved. Track:

- **recall@k** - did the relevant chunk appear in the top k (the most important metric; generation cannot fix a miss);
- **MRR or nDCG** - how high it ranked;
- **context precision** - how much of the supplied context was relevant (cost and distraction).

Then measure generation separately: faithfulness (claims supported by context), answer correctness, citation validity, and correct not-found behavior.

## Debugging checklist

1. Is the answer in the corpus at all? Search the raw text.
2. Did ingestion parse it correctly? Inspect the stored chunk.
3. Was it retrieved in the candidate set? Check lexical and vector results separately.
4. Did reranking or the threshold drop it?
5. Did it fit in the context budget?
6. Was it supplied but ignored or contradicted? That is a generation problem - check prompt and position.
