"""Inspect text-only DiffusionDB examples for manual product-shot selection."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "data-deps"))
import duckdb

connection = duckdb.connect()
for product in ("bottle", "shoe", "watch", "ring", "mug", "headphones", "bag"):
    rows = connection.execute(
        """
        SELECT DISTINCT text, image_name
        FROM (
            SELECT lower(trim(prompt)) AS text, image_name
            FROM read_parquet(?)
            WHERE regexp_matches(lower(prompt), '(product photo|studio photo|product shot|studio lighting)')
        )
        WHERE regexp_matches(text, ?) AND length(text) BETWEEN 55 AND 230
          AND NOT regexp_matches(text, '(portrait|woman|girl|person|nsfw|nude|weapon|gun|fashion model|artstation|by greg)')
        ORDER BY length(text), text
        LIMIT 7
        """,
        [str(HERE / "diffusiondb-metadata.parquet"), rf"\b{product}\b"],
    ).fetchall()
    for text, image_name in rows:
        print(product, image_name, text, sep=" | ")
