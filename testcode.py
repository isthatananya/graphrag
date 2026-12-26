from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

load_dotenv()  # load .env

URI = os.environ["NEO4J_URI"]
AUTH = (os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"])


driver = GraphDatabase.driver(URI, auth=AUTH)

try:
    driver.verify_connectivity()
    print("✅ Connected to Neo4j!")
except Exception as e:
    print("❌ Connection failed:", e)
