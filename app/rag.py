
from pathlib import Path
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from supabase import create_client
from dotenv import  load_dotenv
import os
import pymupdf

# Getting the url, key, and bucket name of the supabase
load_dotenv()
SUPABASE_URL=os.getenv("SUPABASE_URL")
SUPABASE_KEY=os.getenv("SUPABASE_KEY")
SUPABASE_BUCKET=os.getenv("SUPABASE_BUCKET")
vector_database_name = "umkm_business_knowledge"
chrome_db_dir = "vector_database"


# To connect python with supabase
supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)
# Getting the list of files
files_list = supabase.storage.from_(SUPABASE_BUCKET).list("documents")

# Step 1: Initialize the embedding model.
# SentenceTransformerEmbeddingFunction is used to convert text into numerical vectors (embeddings).
# These vectors represent the semantic meaning of the text.
embedding_func = SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# Step 2: Initialize the ChromaDB persistent client.
# PersistentClient allows ChromaDB to store its data locally.
# chrome_db_dir specifies the directory where the vector database will be saved.
# This means the database can still be accessed after restarting the application.
client = chromadb.PersistentClient(path=str(chrome_db_dir))

#  To get the vector database
def get_vector_database():
    return client.get_or_create_collection(
        name =vector_database_name,
        embedding_function=embedding_func,
        metadata={"hnsw:space": "cosine"}
    )

def chunking(text, chunk_size=700, overlap=200):
    text = " ".join(text.split())
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap
    return chunks

# Function to do the Retrival function
def build_vector_database():
    # Step 1: Delete the existing collection.
    # This ensures that old chunks from previously uploaded or deleted files
    # will not remain in the knowledge base.

    try:
        client.delete_collection(vector_database_name)
    except Exception:
        # If the collection does not exist, ignore the error and continue.
        pass 

    # Step 2: Create a new empty collection.
    # This collection will store the document chunks and their embeddings.
    collection = get_vector_database()

    # Step 3: Prepare three empty lists to store the data.
    # ids       = Unique ID for each document chunk.
    # documents = The actual text content of each chunk.
    # metadatas = Additional information about each chunk, such as its source file.
    ids, documents, metadatas = [], [], []

    # Step 4: Getting the file inside the supabase
    for a in files_list:

        # deleat the .pdf
        pdf_bytes = supabase.storage.from_(SUPABASE_BUCKET).download(
            f"documents/{a["name"]}"
        )
        # open file the by using the PyMuPDF library 
        doc = pymupdf.open(
            stream = pdf_bytes,
            filetype= "pdf"
            )

        # Read the entire text content from the current file.
        text = ""
        for page in range(0, len(doc)):
            text += doc[page].get_text()
        
        # STEP 6: Split the document into smaller chunks.
        # enumerate() gives each chunk an index (0, 1, 2, ...).
        for i, c in enumerate(chunking(text)):

            # Generate a unique ID for each chunk.
            # Example: business_profile-0, business_profile-1, etc.
            ids.append(f"{a["name"]}-{i}")

            # Store the actual text content of the chunk.
            documents.append(c)

            # Store metadata to identify where each chunk came from.
            # source = Original filename.
            # chunk  = Chunk position within that file.
            metadatas.append({
                "source": a["name"],
                "chunk": i
            })
        
        # Step 7: We will put the chunks inside the vector database
        if documents:
            collection.add(ids=ids, documents=documents, metadatas=metadatas)
        
        # Step 8: 
        return {
            "message": "Vector database has been made or re-made",
            "num of files": len(files_list)

        }


# Function to do the Retrival function
def get_business_context(prompt, top_chunks=10):
    
    # Step 1: Get the vector datbase, which is the ChromaDB collection 
    collection = get_vector_database()

    # Step 2: If we have not prepare the vector database(ChromaDB collection)
    if collection.count() == 0:

        # We will build it inside:
        build_vector_database()
        
        # After we have made the vector_database now we can get the data from it
        collection = get_vector_database()
    
    # Step 3: We wil check again
    if collection.count() == 0:
        return  {"context": "", "sources": []}

    # Step 4: Search for chunks that are semantically similar
    # to the user's question.
    # ChromaDB automatically converts the question into an embedding
    # using the collection's embedding function.
    # Retrieve up to 'top_k' most relevant chunks.
    results = collection.query(
        query_texts=[prompt],
        n_results=min(top_chunks, collection.count())
     )

    # Step 5: Extract the retrieved text chunks from the search results.
    # [0] selects the results belonging to our single question.
    docs = results.get("documents", [[]])[0]

    # Step 6: Extract metadata associated with each retrieved chunk.
    # Metadata contains information such as the original source filename.
    metas = results.get("metadatas", [[]])[0]

    # Step 6: Combine all retrieved chunks into one context string.
    # Each chunk is paired with its source filename.
    context = "\n\n".join(
        f"[Source: {meta.get('source', 'unknown')}]\n{doc}"
        for doc, meta in zip(docs, metas)
    )

    # Step 7: Collect the source filenames of the retrieved chunks.
    # dict.fromkeys() removes duplicate filenames while preserving their order.
    sources = list(dict.fromkeys(meta.get("source", "unknown") for meta in metas))

    # Step 8: Return the retrieved context and its source filenames.
    # The context will be passed to the LLM to help generate an answer.
    return {"context": context, "sources": sources}


