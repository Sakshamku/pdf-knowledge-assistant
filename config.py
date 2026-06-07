# config.py
from dotenv import load_dotenv
import os

load_dotenv()

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")

assert MISTRAL_API_KEY, "MISTRAL_API_KEY not found"
assert PINECONE_API_KEY, "PINECONE_API_KEY not found"
