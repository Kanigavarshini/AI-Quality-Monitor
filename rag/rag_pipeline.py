from rag.chunker import create_chunks
from rag.loader import load_documents
from rag.retriever import Retriever


class RAGPipeline:
    def __init__(self):
        documents = load_documents()
        if not documents:
            raise RuntimeError("No .txt files found in the documents/ folder.")
        self.retriever = Retriever(create_chunks(documents))

    def retrieve(self, question, top_k=3):
        return self.retriever.retrieve(question, top_k)


if __name__ == "__main__":
    rag = RAGPipeline()
    results = rag.retrieve("Can I get a refund after 5 days?")

    print("\nRetrieved Documents")
    print("===================")
    for result in results:
        print(f"\nFile : {result['filename']}")
        print(f"Score: {result['score']:.4f}")
        print(f"Text : {result['text']}")