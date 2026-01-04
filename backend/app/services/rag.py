import tiktoken
from openai import OpenAI
import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

EMBEDDING_MODEL = "text-embedding-3-small"

def chunk_text(text: str, max_tokens: int = 1000, overlap: int = 100) -> List[str]:
    """
    Chunks text into smaller pieces based on token count.
    """
    encoding = tiktoken.get_encoding("cl100k_base")
    tokens = encoding.encode(text)
    
    chunks = []
    num_tokens = len(tokens)
    
    start = 0
    while start < num_tokens:
        end = min(start + max_tokens, num_tokens)
        chunk_tokens = tokens[start:end]
        chunk_text = encoding.decode(chunk_tokens)
        chunks.append(chunk_text)
        
        if end == num_tokens:
            break
            
        start += max_tokens - overlap
        
    return chunks

def generate_embedding(text: str) -> List[float]:
    """
    Generates embedding for a single text string.
    """
    text = text.replace("\n", " ")
    return client.embeddings.create(input=[text], model=EMBEDDING_MODEL).data[0].embedding

def generate_embeddings(texts: List[str]) -> List[List[float]]:
    """
    Generates embeddings for a list of text strings.
    """
    # OpenAI batch limit is usually high, but let's be safe
    embeddings = []
    for text in texts:
        embeddings.append(generate_embedding(text))
    return embeddings
