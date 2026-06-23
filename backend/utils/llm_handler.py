import logging
from typing import List, Dict, Tuple
from langchain.chat_models import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage, AIMessage
from config import Settings
from models.schemas import Source

logger = logging.getLogger(__name__)

class LLMHandler:
    """LLM integration for answer generation from PDF context"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        # GPT-3.5-turbo is faster and cheaper than GPT-4, decent quality for our use case
        self.llm = ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model_name=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE
        )
        
        # Had to be pretty strict with the prompt to prevent hallucinations
        # Initially the model was making stuff up, so we added those extra guardrails
        self.system_prompt = """You are DocuMind AI, an assistant for answering questions about PDF documents.

Guidelines:
- ONLY use information from the provided document excerpts
- Don't try to infer or add context from outside knowledge
- If something isn't in the docs, just say so
- Include the source document and page number when you answer
- Keep answers short and relevant
- If you're not sure, say 'This isn't covered in the documents'

The user is relying on you for accuracy, so don't guess."""
    
    def generate_answer(
        self,
        question: str,
        retrieved_chunks: List[Dict],
        chat_history: List[Dict] = None
    ) -> Tuple[str, List[Source]]:
        """Generate an answer from retrieved document chunks using the LLM.
        
        Returns both the answer and the sources it came from so the UI can display them.
        """
        try:
            # Format retrieved chunks for the LLM prompt
            context = self._build_context(retrieved_chunks)
            
            # Start with system instructions
            messages = [SystemMessage(content=self.system_prompt)]
            
            # Add chat history if available (helps with context)
            if chat_history:
                for msg in chat_history:
                    if msg['role'].lower() == 'user':
                        messages.append(HumanMessage(content=msg['content']))
                    else:
                        messages.append(AIMessage(content=msg['content']))
            
            # Craft the actual question with context
            user_message = f"""Based on the following document excerpts, answer:

EXCERPTS:
{context}

QUESTION: {question}

Use ONLY the information above."""
            
            messages.append(HumanMessage(content=user_message))
            
            # Hit the OpenAI API
            logger.debug(f"Querying LLM: {question[:30]}...")
            response = self.llm(messages)
            answer = response.content
            
            # Extract and format sources
            sources = self._extract_sources(retrieved_chunks)
            
            return answer, sources
        
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}")
            raise
    
    def _build_context(self, retrieved_chunks: List[Dict]) -> str:
        """Format chunks for LLM prompt."""
        context_parts = []
        
        for idx, chunk in enumerate(retrieved_chunks, 1):
            metadata = chunk.get('metadata', {})
            doc_name = metadata.get('document_name', 'Unknown')
            page_num = metadata.get('page_number', '?')
            content = chunk.get('content', '')
            
            # Show source clearly so LLM knows where info comes from
            context_part = f"""
[Source {idx}: {doc_name}, Page {page_num}]
{content}
"""
            context_parts.append(context_part)
        
        return "\n".join(context_parts)
    
    def _extract_sources(self, retrieved_chunks: List[Dict]) -> List[Source]:
        """Pull unique document+page sources from chunks."""
        sources_dict = {}
        
        for chunk in retrieved_chunks:
            metadata = chunk.get('metadata', {})
            doc_name = metadata.get('document_name', 'Unknown')
            page_num = metadata.get('page_number', 0)
            content = chunk.get('content', '')
            excerpt = content[:300]  # First 300 chars as excerpt
            
            key = f"{doc_name}_{page_num}"
            
            if key not in sources_dict:
                sources_dict[key] = {
                    'document_name': doc_name,
                    'page_numbers': set([page_num]),
                    'excerpt': excerpt
                }
            else:
                sources_dict[key]['page_numbers'].add(page_num)
        
        # Convert to Source objects
        sources = [
            Source(
                document_name=info['document_name'],
                page_numbers=sorted(list(info['page_numbers'])),
                excerpt=info['excerpt']
            )
            for info in sources_dict.values()
        ]
        
        return sources
    
    def stream_answer(
        self,
        question: str,
        retrieved_chunks: List[Dict],
        chat_history: List[Dict] = None
    ):
        """
        Stream answer generation (for real-time responses)
        Yields chunks of the response as they are generated
        """
        try:
            context = self._build_context(retrieved_chunks)
            
            messages = [SystemMessage(content=self.system_prompt)]
            
            if chat_history:
                for msg in chat_history:
                    if msg['role'].lower() == 'user':
                        messages.append(HumanMessage(content=msg['content']))
                    else:
                        messages.append(AIMessage(content=msg['content']))
            
            user_message = f"""Based on the following document excerpts, please answer the question:

DOCUMENT EXCERPTS:
{context}

QUESTION: {question}

Please provide a detailed answer based only on the information in the excerpts above."""
            
            messages.append(HumanMessage(content=user_message))
            
            # Stream response
            logger.info(f"Streaming answer for question: {question[:50]}...")
            
            # Note: This is a placeholder for streaming functionality
            # In production, you would use the streaming capabilities of the LLM
            response = self.llm(messages)
            yield response.content
            
        except Exception as e:
            logger.error(f"Error streaming answer: {str(e)}")
            raise
