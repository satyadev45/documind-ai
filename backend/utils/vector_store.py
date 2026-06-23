import logging
import os
from typing import List, Dict, Tuple
from datetime import datetime
import uuid
import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain.embeddings import HuggingFaceEmbeddings
from config import Settings

logger = logging.getLogger(__name__)

class VectorStore:
    """Vector DB wrapper for semantic search on PDF chunks."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = None
        self.collection = None
        self.embeddings = None
        self.document_store = {}  # In-memory store for document metadata
    
    def initialize(self):
        """Set up ChromaDB and load the embeddings model."""
        try:
            logger.info(f"Starting ChromaDB at {self.settings.CHROMA_DB_PATH}")
            
            # Using DuckDB for persistence - tried SQLite first but DuckDB is faster
            chroma_settings = ChromaSettings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=self.settings.CHROMA_DB_PATH,
                anonymized_telemetry=False
            )
            self.client = chromadb.Client(chroma_settings)
            
            # Create collection for documents (reuses if exists)
            self.collection = self.client.get_or_create_collection(
                name="documents",
                metadata={"hnsw:space": "cosine"}  # cosine similarity
            )
            
            # Load the embedding model - this takes a sec on first run
            logger.info(f"Loading embeddings: {self.settings.EMBEDDING_MODEL}")
            self.embeddings = HuggingFaceEmbeddings(
                model_name=self.settings.EMBEDDING_MODEL
            )
            
            logger.info("ChromaDB initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing ChromaDB: {str(e)}")
            raise
    
    def add_documents(self, chunks: List[Dict], document_name: str) -> str:
        """Index text chunks into ChromaDB with embeddings."""
        try:
            doc_id = str(uuid.uuid4())
            
            if not chunks:
                logger.warning("Got empty chunk list")
                return doc_id
            
            # Prepare data for ChromaDB
            # (it needs separate lists for IDs, metadata, and content)
            ids = []
            metadatas = []
            documents = []
            
            for idx, chunk in enumerate(chunks):
                chunk_id = f"{doc_id}_{idx}"
                ids.append(chunk_id)
                documents.append(chunk['content'])
                
                # Keep metadata for later attribution
                metadata = chunk.get('metadata', {})
                metadata['doc_id'] = doc_id
                metadata['timestamp'] = datetime.now().isoformat()
                metadatas.append(metadata)
            
            # Batch insert into ChromaDB (embeddings generated automatically)
            self.collection.add(
                ids=ids,
                metadatas=metadatas,
                documents=documents
            )
            
            # Keep local index of documents for listing
            self.document_store[doc_id] = {
                'document_name': document_name,
                'upload_date': datetime.now(),
                'chunks_count': len(chunks),
                'chunk_ids': ids
            }
            
            logger.info(f"Indexed {document_name}: {len(chunks)} chunks")
            return doc_id
        
        except Exception as e:
            logger.error(f"Indexing failed: {str(e)}")
            raise
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search for relevant chunks using vector similarity."""
        try:
            if not self.collection:
                logger.warning("Vector DB not initialized")
                return []
            
            # Query using embeddings (ChromaDB handles the semantic search)
            results = self.collection.query(
                query_texts=[query],
                n_results=min(top_k, 10),  # Safety limit
                include=["documents", "metadatas", "distances"]
            )
            
            if not results or not results['documents'] or not results['documents'][0]:
                logger.info(f"No matches for: '{query[:40]}'")
                return []
            
            # Convert ChromaDB results to our format
            retrieved_chunks = []
            documents = results['documents'][0]
            metadatas = results['metadatas'][0]
            distances = results['distances'][0]  # Cosine distance (lower = better)
            
            for doc, metadata, distance in zip(documents, metadatas, distances):
                # Convert distance to similarity (0-1, higher = better match)
                similarity_score = 1 - distance
                
                retrieved_chunks.append({
                    'content': doc,
                    'metadata': metadata,
                    'similarity_score': max(0, similarity_score)
                })
            
            logger.info(f"Retrieved {len(retrieved_chunks)} chunks for query")
            return retrieved_chunks
        
        except Exception as e:
            logger.error(f"Error retrieving chunks: {str(e)}")
            return []
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document from the vector store"""
        try:
            if doc_id not in self.document_store:
                logger.warning(f"Document not found: {doc_id}")
                return False
            
            # Get chunk IDs for this document
            chunk_ids = self.document_store[doc_id].get('chunk_ids', [])
            
            # Delete chunks from collection
            if chunk_ids:
                self.collection.delete(ids=chunk_ids)
                logger.info(f"Deleted {len(chunk_ids)} chunks for document: {doc_id}")
            
            # Delete from metadata store
            del self.document_store[doc_id]
            
            return True
        except Exception as e:
            logger.error(f"Error deleting document: {str(e)}")
            return False
    
    def list_documents(self) -> List[Dict]:
        """List all documents in the store"""
        return [
            {
                'document_id': doc_id,
                'document_name': info['document_name'],
                'upload_date': info['upload_date'].isoformat(),
                'chunks_count': info['chunks_count']
            }
            for doc_id, info in self.document_store.items()
        ]
    
    def hybrid_search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Hybrid search combining vector and keyword search
        
        Args:
            query: The search query
            top_k: Number of results
            
        Returns:
            Combined search results
        """
        try:
            # Vector search
            vector_results = self.retrieve(query, top_k * 2)
            
            # Keyword search (simple string matching)
            keyword_results = self._keyword_search(query, top_k * 2)
            
            # Combine and deduplicate results
            combined = {}
            for result in vector_results:
                key = result['content']
                if key not in combined:
                    combined[key] = result
                else:
                    combined[key]['similarity_score'] = max(
                        combined[key]['similarity_score'],
                        result['similarity_score']
                    )
            
            for result in keyword_results:
                key = result['content']
                if key not in combined:
                    combined[key] = result
                else:
                    combined[key]['similarity_score'] += 0.5  # Boost keyword matches
            
            # Sort by similarity score and return top_k
            sorted_results = sorted(
                combined.values(),
                key=lambda x: x['similarity_score'],
                reverse=True
            )[:top_k]
            
            return sorted_results
        
        except Exception as e:
            logger.error(f"Error in hybrid search: {str(e)}")
            return self.retrieve(query, top_k)
    
    def _keyword_search(self, query: str, limit: int = 10) -> List[Dict]:
        """Simple keyword search in documents"""
        try:
            # Get all documents from collection
            all_results = self.collection.get(include=["documents", "metadatas"])
            
            if not all_results or not all_results['documents']:
                return []
            
            # Score documents based on keyword matches
            scored_results = []
            query_terms = query.lower().split()
            
            for doc, metadata in zip(all_results['documents'], all_results['metadatas']):
                score = 0
                for term in query_terms:
                    score += doc.lower().count(term)
                
                if score > 0:
                    scored_results.append({
                        'content': doc,
                        'metadata': metadata,
                        'similarity_score': min(score / len(query_terms), 1.0)
                    })
            
            # Sort by score and return top results
            return sorted(scored_results, key=lambda x: x['similarity_score'], reverse=True)[:limit]
        
        except Exception as e:
            logger.error(f"Error in keyword search: {str(e)}")
            return []
