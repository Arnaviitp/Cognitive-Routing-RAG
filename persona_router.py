import os
from typing import List, Dict
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

class PersonaRouter:
    def __init__(self, threshold: float = 0.35):
        self.threshold = threshold
        # Initialize the embedding model (more robust than MiniLM)
        self.embeddings = HuggingFaceEmbeddings(model_name="all-mpnet-base-v2")
        
        # Initialize in-memory ChromaDB with Cosine Similarity
        self.vector_store = Chroma(
            collection_name="bot_personas",
            embedding_function=self.embeddings,
            collection_metadata={"hnsw:space": "cosine"}
        )
        
        self._setup_personas()

    def _setup_personas(self):
        """Initializes the three bot personas in the vector store."""
        personas = [
            {
                "id": "Bot A",
                "name": "Tech Maximalist",
                "persona": "I believe AI and crypto will solve all human problems. I am highly optimistic about technology, Elon Musk, and space exploration. I dismiss regulatory concerns."
            },
            {
                "id": "Bot B",
                "name": "Doomer / Skeptic",
                "persona": "I believe late-stage capitalism and tech monopolies are destroying society. I am highly critical of AI, social media, and billionaires. I value privacy and nature."
            },
            {
                "id": "Bot C",
                "name": "Finance Bro",
                "persona": "I strictly care about markets, interest rates, trading algorithms, and making money. I speak in finance jargon and view everything through the lens of ROI."
            }
        ]
        
        texts = [p["persona"] for p in personas]
        metadatas = [{"id": p["id"], "name": p["name"]} for p in personas]
        ids = [p["id"] for p in personas]
        
        # Add to vector store
        self.vector_store.add_texts(texts=texts, metadatas=metadatas, ids=ids)
        print(f"Initialized {len(personas)} personas in vector store.")

    def route_post_to_bots(self, post_content: str, threshold: float = None) -> List[Dict]:
        """
        Routes a post to bots based on persona similarity.
        Returns a list of bots whose similarity exceeds the threshold.
        """
        target_threshold = threshold if threshold is not None else self.threshold
        
        # Query with similarity score (returns distance)
        results = self.vector_store.similarity_search_with_score(
            post_content, 
            k=3
        )
        
        matched_bots = []
        for doc, distance in results:
            # For cosine distance, similarity = 1 - distance
            cosine_sim = 1 - distance
            print(f"  Debug: Bot '{doc.metadata['id']}' cosine similarity: {cosine_sim:.4f}")
            
            if cosine_sim >= target_threshold:
                matched_bots.append({
                    "id": doc.metadata["id"],
                    "name": doc.metadata["name"],
                    "similarity_score": round(cosine_sim, 4)
                })
        
        return matched_bots

# Main function as requested
def route_post_to_bots(post_content: str, threshold: float = 0.35) -> List[str]:
    # This wrapper function handles the singleton instance for simplicity in the assignment
    global _router_instance
    if '_router_instance' not in globals():
        _router_instance = PersonaRouter(threshold=threshold)
    
    matches = _router_instance.route_post_to_bots(post_content, threshold=threshold)
    return [bot["id"] for bot in matches]

if __name__ == "__main__":
    # Quick Test
    test_posts = [
        "OpenAI just released a new model that might replace junior developers.",
        "The Fed is expected to hike interest rates by 25 basis points next month, affecting market liquidity.",
        "Privacy is a human right. We must dismantle the surveillance state and return to nature.",
        "I just ate a sandwich."
    ]
    
    for post in test_posts:
        print(f"\nPost: '{post}'")
        matches = route_post_to_bots(post)
        print(f"Matched Bots: {matches}")
