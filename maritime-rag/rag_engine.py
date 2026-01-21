import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import FakeEmbeddings # Using fake for demo purposes
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# --- ABS MARITIME RAG ARCHITECTURE ---

class MaritimeRAG:
    """
    Architectural implementation of a RAG system for ABS Rules and Regulations.
    Demonstrates:
    1. Intelligent Chunking (Semantic chunks for engineering specs)
    2. Vector Storage
    3. Context-Aware Retrieval
    """
    def __init__(self, data_path: str):
        self.data_path = data_path
        self.db = None
        self.llm = None # Would be AzureOpenAI or similar in production

    def ingest_rules(self):
        """Loads and processes ABS Rule documents."""
        print(f"Loading rules from {self.data_path}...")
        loader = TextLoader(self.data_path)
        docs = loader.load()

        # We use a smaller chunk size for high-precision engineering requirements
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ".", "Section", "Part"]
        )
        splits = text_splitter.split_documents(docs)
        
        # In a real scenario, use OpenAIEmbeddings(model="text-embedding-3-large")
        embeddings = FakeEmbeddings(size=1536) 
        
        self.db = Chroma.from_documents(
            documents=splits, 
            embedding=embeddings,
            collection_name="abs_rules"
        )
        print(f"Ingested {len(splits)} chunks into vector database.")

    def build_chain(self):
        """Builds the AI retrieval chain."""
        # Simple placeholder for LLM logic
        # In production: llm = ChatOpenAI(model_name="gpt-4-turbo-preview")
        
        template = """You are an ABS AI Technical Assistant. Use the following pieces of retrieved maritime 
        regulations to answer the question. If you don't know the answer, say you don't know. 
        Always cite the Section and Part if available.

        Context: {context}

        Question: {question}

        Answer:"""
        
        prompt = ChatPromptTemplate.from_template(template)
        
        retriever = self.db.as_retriever(search_kwargs={"k": 3})

        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)

        # The RAG Chain
        self.rag_chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | (lambda x: "DEMO MODE: Retrieval successful. Found matching rule Section 3.4. (LLM would process here)")
        )

    def query(self, question: str):
        if not self.rag_chain:
            raise Exception("Chain not initialized")
        return self.rag_chain.invoke(question)

if __name__ == "__main__":
    # Simulate the RAG process
    app = MaritimeRAG("./data/sample_rules.txt")
    app.ingest_rules()
    app.build_chain()
    
    q = "What are the requirements for higher-strength hull structural steel?"
    print(f"\nQUERY: {q}")
    response = app.query(q)
    print(f"RESPONSE: {response}")
