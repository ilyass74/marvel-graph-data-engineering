# Marvel Character Graph — Data Engineering and Visualization

A Python pipeline that collects screenplay text, estimates character interactions,
loads a graph into Neo4j and displays it in Streamlit. The project explores how
unstructured text can become relational graph data.

**Stack:** Python, Requests, Beautiful Soup, Pandas, PyArrow, Neo4j, Docker Compose,
Streamlit, NetworkX and Plotly.

## Processing stages

| Stage | Implementation | Output |
| --- | --- | --- |
| Bronze | Download configured screenplay pages and extract their `pre` text | `data/bronze/raw_scripts/*.txt` |
| Silver | Parse speaker labels and count co-occurrences within a five-entry dialogue window | `data/silver/interactions.parquet` |
| Graph | Merge character nodes and movie-specific relationships | Neo4j `Character` nodes and `INTERACTS_WITH` edges |
| Dashboard | Query relationships and render a network, metrics and a CSV download | Streamlit UI |

An edge represents a text-window co-occurrence heuristic, not a verified conversation
or a canonical relationship between characters.

## Run locally

Requirements: Python, Docker Desktop with Linux containers, and internet access
for dependencies, the Neo4j image and optional screenplay retrieval.
Run all commands from the repository root:

```shell
git clone https://github.com/ilyass74/marvel-graph-data-engineering.git
cd marvel-graph-data-engineering
python -m pip install requests beautifulsoup4 pandas pyarrow neo4j streamlit networkx plotly
docker compose up -d
python src/01_scrape_scripts.py
python src/02_extract_interactions.py
python src/03_load_to_neo4j.py
python -m streamlit run dashboard.py
```

Wait for Neo4j to be ready before loading. Its browser is at
[localhost:7474](http://localhost:7474), and Python connects over Bolt on port 7687.
The local demo login is configured in `docker-compose.yml`; matching credentials
are in the loader and dashboard. If you change them, update all three locations.
The Compose image uses `neo4j:latest`, so the environment is not version-locked.

## Offline demonstration

If retrieval fails, the scraper generates a small fallback CSV. To deliberately
create that fixture without requesting external pages:

```shell
python -c "import runpy; runpy.run_path('src/01_scrape_scripts.py')['generate_fallback_data']()"
python src/02_extract_interactions.py
```

With no parsed interactions, the extractor connects every pair of unique fallback
characters with weight 1. This is synthetic demonstration data, not an extraction
result from a real film. If raw scripts exist but parsing produces no interactions,
create the fallback file before rerunning the extractor.

## Inspect the graph

In Neo4j Browser:

```cypher
MATCH (a:Character)-[r:INTERACTS_WITH]->(b:Character)
RETURN a.name, b.name, r.movie, r.weight
ORDER BY r.weight DESC;
```

The dashboard displays relationship count, unique characters, total weight and a
network plot. Its simple NetworkX graph combines repeated character pairs into one
visual edge, even when the database has separate movie relationships.

## Limitations

- Speaker parsing expects uppercase labels followed by a colon; other screenplay formats may not parse.
- Alias normalization is case-sensitive and may miss uppercase variants.
- Reloading the same file increases existing edge weights; the loader is not idempotent.
- The fallback builds a complete pairwise graph and ignores film boundaries.
- Source page availability and HTML structure are external dependencies.
- No automated accuracy or performance benchmark is included.

Stop Neo4j with `docker compose down`; its bind-mounted data remains in `data/neo4j/`.

## Implementation references

[Collection](src/01_scrape_scripts.py) · [Extraction](src/02_extract_interactions.py) ·
[Neo4j loading](src/03_load_to_neo4j.py) · [Dashboard](dashboard.py).
