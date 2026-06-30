"""Seed Neo4j from api/seed.cypher without requiring cypher-shell on the host."""

import os
from pathlib import Path

from neo4j import GraphDatabase


def _statements(cypher: str) -> list[str]:
    lines = []
    for line in cypher.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue
        lines.append(line)
    return [stmt.strip() for stmt in "\n".join(lines).split(";") if stmt.strip()]


def main() -> None:
    uri = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
    user = os.environ.get("NEO4J_USER", "neo4j")
    password = os.environ.get("NEO4J_PASSWORD", "devpassword")
    seed_path = Path(__file__).with_name("seed.cypher")

    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        with driver.session() as session:
            for statement in _statements(seed_path.read_text()):
                session.run(statement).consume()
    finally:
        driver.close()


if __name__ == "__main__":
    main()
