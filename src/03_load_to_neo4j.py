import pandas as pd
from neo4j import GraphDatabase
import os

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "password123")

def load_interactions(tx, char1, char2, weight, movie):
    query = (
        "MERGE (a:Character {name: $char1}) "
        "MERGE (b:Character {name: $char2}) "
        "MERGE (a)-[r:INTERACTS_WITH {movie: $movie}]->(b) "
        "ON CREATE SET r.weight = $weight "
        "ON MATCH SET r.weight = r.weight + $weight"
    )
    tx.run(query, char1=char1, char2=char2, weight=weight, movie=movie)

df = pd.read_parquet("data/silver/interactions.parquet")
print(f"Chargement de {len(df)} interactions dans Neo4j...")

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    with driver.session() as session:
        for _, row in df.iterrows():
            session.execute_write(load_interactions, row['character_1'], row['character_2'], row['weight'], row['movie'])
    print("✅ Données chargées dans Neo4j !")
