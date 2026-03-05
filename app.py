import streamlit as st
import PyPDF2
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain.chains.question_answering import load_qa_chain

# --- CONFIGURATION & API KEY ---
# In a real enterprise app, this is hidden in a secure .env file!
OPENAI_API_KEY = "sk-YOUR_API_KEY_HERE"  # Replace with your actual key later

# --- 1. UI SETUP ---
st.set_page_config(page_title="Regu-Mate: Compliance AI", layout="centered")
st.title("⚖️ Regu-Mate: Enterprise Compliance AI")
st.subheader("RAG-Powered Regulatory PDF Analyzer")

# --- 2. THE FILE UPLOADER ---
uploaded_file = st.file_uploader("Upload a PDF Document", type="pdf")

if uploaded_file is not None:
    st.success(f"Document Indexed: {uploaded_file.name}")
    
    # --- 3. DATA EXTRACTION (Milestone 2) ---
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    raw_text = ""
    for page in pdf_reader.pages:
        extracted = page.extract_text()
        if extracted:
            raw_text += extracted
            
    # --- 4. DATA CHUNKING (Milestone 3) ---
    # We break the massive text into 1000-character chunks so the AI can digest it
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200, # Overlap prevents cutting a sentence in half
        length_function=len
    )
    chunks = text_splitter.split_text(raw_text)
    
    # --- 5. VECTOR DATABASE (FAISS) ---
    # Convert chunks to embeddings and store them in a local FAISS database
    # NOTE: This requires a valid OpenAI API key to work!
    try:
        embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
        vector_database = FAISS.from_texts(chunks, embeddings)
        st.info("Vector Database built successfully. Ready for queries.")
        
        # --- 6. THE USER QUERY INTERFACE ---
        user_query = st.text_input("Ask a compliance question about this document:")
        
        if user_query:
            # Search the database for the chunks most similar to the user's question
            relevant_chunks = vector_database.similarity_search(user_query)
            
            # Load the AI Brain (GPT model)
            llm = ChatOpenAI(temperature=0, openai_api_key=OPENAI_API_KEY)
            chain = load_qa_chain(llm, chain_type="stuff")
            
            # Feed the relevant chunks and the question to the AI
            with st.spinner("Analyzing legal frameworks..."):
                response = chain.run(input_documents=relevant_chunks, question=user_query)
            
            # Display the final answer!
            st.write("### AI Compliance Decision:")
            st.write(response)
            
    except Exception as e:
        st.error(f"System Error: Check your OpenAI API Key. Details: {e}")

else:
    st.warning("Please upload a PDF to begin.")