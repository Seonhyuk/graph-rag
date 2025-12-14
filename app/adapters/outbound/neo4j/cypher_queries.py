class CypherQueries:
    CREATE_NODE = """
    CREATE (n:{label} $properties)
    RETURN n
    """
    GET_NODE = """
    MATCH (n)
    WHERE n.id = $node_id
    RETURN n
    """
    UPDATE_NODE = """
    MATCH (n)
    WHERE n.id = $node_id
    SET n += $properties
    RETURN n
    """
    DELETE_NODE = """
    MATCH (n)
    WHERE n.id = $node_id
    DETACH DELETE n
    """

    CREATE_RELATIONSHIP = """
    MATCH (source), (target)
    WHERE source.id = $source_id AND target.id = $target_id
    CREATE (source)-[r:{rel_type} $properties]->(target)
    RETURN r
    """
    DELETE_RELATIONSHIP = """
    MATCH (source)-[r:{rel_type}]->(target)
    WHERE source.id = $source_id AND target.id = $target_id
    DELETE r
    """

    GET_GRAPH_SCHEMA = """
    CALL db.schema.visualization()
    """
    GET_NODE_WITH_CHUNK = """
    MATCH (doc:Document {id: $doc_id})
    OPTIONAL MATCH (doc)-[:HAS_CHUNK]->(chunk:Content)
    RETURN doc, collect(chunk) as chunks
    """
    GET_DOCUMENT_WITH_RELATIONSHIPS = """
    MATCH (doc:Document {id: $doc_id})
    OPTIONAL MATCH (doc)-[:HAS_CHUNK]->(chunk:Content)
    OPTIONAL MATCH (doc)-[:BELONGS_TO]->(category:Category)
    OPTIONAL MATCH (doc)-[:RELATED_TO]->(tag:Tag)
    RETURN doc, 
           collect(DISTINCT chunk) as chunks,
           collect(DISTINCT category) as categories,
           collect(DISTINCT tag) as tags
    """

    CREATE_VECTOR_INDEX = """
    CREATE VECTOR INDEX {index_name} IF NOT EXISTS
    FOR (n:Content)
    ON n.embedding
    OPTIONS {{
        indexConfig: {{
            `vector.dimensions`: $dimension,
            `vector.similarity_function`: 'cosine'
        }}
    }}
    """
    ADD_EMBEDDING_TO_NODE = """
    MATCH (n:Content)
    WHERE n.id = $node_id
    CALL db.create.setNodeVectorProperty(n, 'embedding', $embedding)
    RETURN n
    """

    CREATE_CONSTRAINTS = [
        """
        CREATE CONSTRAINT document_id IF NOT EXISTS
        FOR (d:Document) REQUIRE d.id IS UNIQUE
        """,
        """
        CREATE CONSTRAINT content_id IF NOT EXISTS
        FOR (c:Content) REQUIRE c.id IS UNIQUE
        """,
        """
        CREATE CONSTRAINT category_id IF NOT EXISTS
        FOR (cat:Category) REQUIRE cat.id IS UNIQUE
        """,
        """
        CREATE CONSTRAINT tag_id IF NOT EXISTS
        FOR (t:Tag) REQUIRE t.id IS UNIQUE
        """,
    ]

    DELETE_ALL = """
    MATCH (n)
    DETACH DELETE n
    """
