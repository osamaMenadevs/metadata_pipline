import os
import json
from typing import List, Dict
import PyPDF2
from uuid import uuid4
from dotenv import load_dotenv
from aixplain.modules.model.record import Record
from aixplain.factories import IndexFactory, ModelFactory
from aixplain.enums import EmbeddingModel
from document_ondrive_checker import check_document_id_in_csv


load_dotenv()
AIXPLAIN_API_KEY = os.getenv("AIXPLAIN_API_KEY")
# Make sure AIXPLAIN_EMBEDDING_MODEL_ID is also set as an environment variable or defined
AIXPLAIN_EMBEDDING_MODEL_ID = os.getenv("AIXPLAIN_EMBEDDING_MODEL_ID")

embedding_model = None
try:
    os.environ['AIXPLAIN_API_KEY'] = AIXPLAIN_API_KEY
    embedding_model = ModelFactory.get(AIXPLAIN_EMBEDDING_MODEL_ID)
    print(f"Successfully initialized AiXplain embedding model: {AIXPLAIN_EMBEDDING_MODEL_ID}")
except Exception as e:
    print(f"FATAL: Failed to initialize AiXplain embedding model: {e}. Embedding will not be available.")
    embedding_model = None

# Assuming the index is already created and its ID is available
# You might need to retrieve the index by ID if it's not created in this notebook
# index = IndexFactory.create(...) # Or get it by ID
index_id = "68a5cb2316f3c69be42eec9f" # index ID
index = IndexFactory.get(index_id)

def create_text_chunks(text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
    """Splits text into overlapping chunks"""
    tokens = text.split()
    if not tokens:
        return []
    chunks = []
    index = 0
    while index < len(tokens):
        chunk_text = " ".join(tokens[index:index + chunk_size]).strip()
        if chunk_text:
            chunks.append(chunk_text)
        index += chunk_size - overlap
    return chunks

def index_document_with_aixplain_embedding(file_content: str, file_id: str, docs_file_id: str, aixplain_index) -> bool:
    """
    Indexes a document's content into the aiXplain vector database with embedding,
    after chunking and checking for duplicates based on file ID.

    Args:
        file_content (str): The text content of the document.
        file_id (str): A unique ID for the file to prevent duplicate indexing.
        docs_file_id (str): The ID of the file that stores the documents metadata.
        aixplain_index: The initialized aiXplain Index object.

    Returns:
        bool: True if indexing was successful, False otherwise.
    """
    if not file_content:
        print(f"No content provided for file ID {file_id}. Skipping indexing.")
        return False

    if not aixplain_index:
        print("aiXplain index is not initialized. Cannot index document.")
        return False

    # Check if the file ID already exists in the index
    if check_document_id_in_csv(docs_file_id, TARGET_USER, H, file_id):
        print(f"Document with ID {file_id} is already indexed. Skipping.")
        return False

    chunks = create_text_chunks(file_content)
    if not chunks:
        print(f"No chunks created from file ID {file_id}.")
        return False

    # Create records for each chunk
    records = []
    for i, chunk in enumerate(chunks):
        record = Record(
            value=chunk,
            id=f"{file_id}_{i}", # Unique ID for each chunk
            attributes={"file_id": file_id, "chunk_index": i} # Include file_id in metadata
        )
        records.append(record)

    if not records:
        print(f"No records created for file ID {file_id}.")
        return False

    try:
        print(f"Upserting {len(records)} records into aiXplain index '{aixplain_index.id}'...")
        # Use the upsert method of the aiXplain Index object
        aixplain_index.upsert(records)
        print(f"Successfully indexed {len(records)} chunks for file ID {file_id}.")
        return True
    except Exception as e:
        print(f"An error occurred while upserting records into aiXplain index for file ID {file_id}: {e}")
        return False