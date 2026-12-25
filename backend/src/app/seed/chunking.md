When building a Retrieval-Augmented Generation (RAG) assistant for Nepali construction records, the hardest failure mode rarely comes from the language model itself. It happens earlier—when naive text splitters slice through bill-of-quantities tables, unit rates, and bilingual specifications.

## 1. Why Fixed-Size Chunking Fails

Standard recursive character splitters treat every line as prose. In engineering schedules and municipal tender PDFs, however, a single row only makes sense alongside its column headers and section title. Splitting a 1,000-token window mid-table detaches material quantities from their units and rates.

> "If a retriever returns a row of numbers without its header context, even the strongest generative model is forced to guess."

![Technical diagram of the RAG Chat with Nepali Construction document ingestion and retrieval pipeline](/media/rag-pipeline.webp "Figure 1 — Document ingestion, table-aware chunking, and semantic retrieval pipeline for Nepali construction records.")

## 2. Table-Aware Chunking with LangChain

Instead of flattening PDFs into raw strings, we extract structural blocks first: narrative clauses stay in semantic paragraphs, while tabular schedules are serialized as self-contained Markdown blocks with their parent section heading prepended to every chunk.

```python
def build_contextual_chunk(section_title: str, table_md: str) -> Document:
    content = f"Section: {section_title}\n\n{table_md}"
    return Document(
        page_content=content,
        metadata={"section": section_title, "kind": "schedule_table"}
    )
```

By keeping the section title in both the embedded text and metadata, hybrid retrieval with Google GenAI embeddings consistently surfaces the exact specification row without pulling unrelated clauses.

## 3. Grounded Synthesis & Evaluation

Before shipping the pipeline, we evaluated retrieval recall across 45 real construction queries—covering concrete mix ratios, rebar grades, and labor norms. Preserving table boundaries improved top-3 answer groundedness substantially while keeping prompt context compact.
