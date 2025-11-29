"""
Embedding Service - generates embeddings and stores them in Pinecone
"""
import os
import logging
from typing import List, Dict, Optional
from openai import OpenAI
from pinecone import Pinecone, ServerlessSpec

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings and storing them in Pinecone"""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        self.pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
        self.index_name = os.environ.get("PINECONE_INDEX_NAME", "hackaton-rag")
        self.namespace = "emails"
        
        # Initialize Pinecone index
        self._init_index()
        self.index = self.pc.Index(self.index_name)
        
        logger.info(f"[EMBEDDING] Initialized with index: {self.index_name}")
    
    def _init_index(self):
        """Initialize Pinecone index if it doesn't exist"""
        try:
            existing_indexes = self.pc.list_indexes().names()
            
            if self.index_name not in existing_indexes:
                logger.info(f"[EMBEDDING] Creating new Pinecone index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=1536,  # text-embedding-3-small
                    metric='cosine',
                    spec=ServerlessSpec(cloud='aws', region='us-east-1')
                )
                logger.info(f"[EMBEDDING] Index {self.index_name} created successfully")
            else:
                logger.info(f"[EMBEDDING] Using existing index: {self.index_name}")
        except Exception as e:
            logger.error(f"[EMBEDDING] Error initializing index: {e}")
            raise
    
    def serialize_thread_to_text(
        self,
        thread_metadata: Dict,
        messages: List[Dict]
    ) -> str:
        """
        Converts thread metadata + messages to searchable text.
        
        Uses:
        - LLM metadata (summary, project, category, etc.)
        - Anonymized message content
        - Does NOT include anonymization mappings (placeholders -> originals)
        
        Args:
            thread_metadata: Dict with LLM metadata and anonymization mappings
            messages: List of EmailMessage dicts with anonymized content
            
        Returns:
            Serialized text for embedding generation
        """
        # Extract only LLM metadata (fields starting with _llm_)
        llm_summary = thread_metadata.get('_llm_summary', '')
        llm_project = thread_metadata.get('_llm_project', '')
        llm_client = thread_metadata.get('_llm_client', '')
        llm_category = thread_metadata.get('_llm_category', '')
        llm_participants = thread_metadata.get('_llm_participants', [])
        
        # Build participants string
        if isinstance(llm_participants, list):
            participants_str = ", ".join(llm_participants)
        else:
            participants_str = str(llm_participants)
        
        # Get first message subject
        subject = messages[0]['subject'] if messages else ''
        
        # Build conversation text from anonymized messages
        conversation_parts = []
        for msg in messages:
            from_addr = msg.get('from', 'Unknown')
            content = msg.get('content', '')
            date = msg.get('date', '')
            
            msg_text = f"[{date}] Od: {from_addr}\n{content}\n"
            conversation_parts.append(msg_text)
        
        conversation = "\n---\n".join(conversation_parts)
        
        # Build rich text representation
        text_block = f"""
--- METADANE ---
Projekt: {llm_project}
Klient: {llm_client}
Kategoria: {llm_category}
Uczestnicy: {participants_str}
Streszczenie: {llm_summary}

--- TREŚĆ WĄTKU ---
Temat: {subject}
Konwersacja:
{conversation}
"""
        
        return text_block.strip()
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for text using OpenAI API.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector (1536 dimensions)
        """
        # Clean text
        text = text.replace("\n", " ")
        
        # Safety: text-embedding-3-small accepts max 8191 tokens
        # ~4 chars per token = ~32k chars max
        # We limit to 30k for safety
        safe_text = text[:30000]
        
        try:
            response = self.openai_client.embeddings.create(
                input=[safe_text],
                model="text-embedding-3-small"
            )
            
            embedding = response.data[0].embedding
            logger.info(f"[EMBEDDING] Generated embedding ({len(embedding)} dimensions)")
            return embedding
            
        except Exception as e:
            logger.error(f"[EMBEDDING] Error generating embedding: {e}")
            raise
    
    def upsert_thread_to_pinecone(
        self,
        thread_id: int,
        embedding: List[float],
        metadata: Dict
    ) -> bool:
        """
        Upload thread embedding to Pinecone.
        
        Args:
            thread_id: Database thread ID
            embedding: Vector embedding
            metadata: Metadata for filtering (project, client, category)
            
        Returns:
            True if successful
        """
        try:
            # Prepare metadata for Pinecone (only filterable fields)
            pinecone_metadata = {
                "thread_id": str(thread_id),
                "project_name": metadata.get('_llm_project', ''),
                "client_name": metadata.get('_llm_client', ''),
                "category": metadata.get('_llm_category', ''),
                "summary": metadata.get('_llm_summary', '')[:500]  # Limit length
            }
            
            # Upsert to Pinecone
            self.index.upsert(
                vectors=[{
                    "id": f"thread_{thread_id}",
                    "values": embedding,
                    "metadata": pinecone_metadata
                }],
                namespace=self.namespace
            )
            
            logger.info(f"[EMBEDDING] Thread {thread_id} uploaded to Pinecone successfully")
            return True
            
        except Exception as e:
            logger.error(f"[EMBEDDING] Error uploading to Pinecone: {e}")
            return False
    
    def process_thread(
        self,
        thread_id: int,
        thread_metadata: Dict,
        messages: List[Dict]
    ) -> bool:
        """
        Complete pipeline: serialize -> embed -> upload to Pinecone.
        
        Args:
            thread_id: Database thread ID
            thread_metadata: Thread metadata dict (with LLM data)
            messages: List of message dicts (anonymized)
            
        Returns:
            True if successful
        """
        try:
            logger.info(f"[EMBEDDING] Processing thread {thread_id} for Pinecone...")
            
            # 1. Serialize to text
            text = self.serialize_thread_to_text(thread_metadata, messages)
            logger.info(f"[EMBEDDING] Serialized to {len(text)} chars")
            
            # 2. Generate embedding
            embedding = self.generate_embedding(text)
            
            # 3. Upload to Pinecone
            success = self.upsert_thread_to_pinecone(thread_id, embedding, thread_metadata)
            
            if success:
                logger.info(f"[EMBEDDING] ✅ Thread {thread_id} successfully indexed in Pinecone")
            else:
                logger.error(f"[EMBEDDING] ❌ Failed to index thread {thread_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"[EMBEDDING] Error processing thread {thread_id}: {e}")
            return False
