from flask import Flask, render_template, request, jsonify, session
import os
import uuid
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
load_dotenv()

from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_mistralai import ChatMistralAI, MistralAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough


app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('faiss_indexes', exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_document(file_path):
    """Load document based on file extension"""
    ext = file_path.rsplit('.', 1)[1].lower()
    if ext == 'pdf':
        loader = PyPDFLoader(file_path)
    elif ext == 'txt':
        loader = TextLoader(file_path)
    elif ext == 'docx':
        loader = Docx2txtLoader(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
    return loader.load()

def create_vectorstore(documents, session_id):
    """Create and save FAISS vectorstore"""
    # Split text
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    docs = splitter.split_documents(documents)
    
    # Create embeddings
    embeddings = MistralAIEmbeddings(model="mistral-embed")
    
    # Create FAISS index
    vectorstore = FAISS.from_documents(docs, embedding=embeddings)
    
    # Save with session ID
    index_path = f"faiss_indexes/{session_id}"
    vectorstore.save_local(index_path)
    
    return index_path

def get_qa_chain(session_id):
    """Get QA chain for a specific session"""
    embeddings = MistralAIEmbeddings(model="mistral-embed")
    
    # Load FAISS index for this session
    index_path = f"faiss_indexes/{session_id}"
    vectorstore = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
    
    # LLM Model for final answer
    llm = ChatMistralAI(
        model=os.getenv("MODEL_NAME", "mistral-small-latest"),
        temperature=0
    )
    
    # For now, use a simple retriever since SelfQueryRetriever requires metadata
    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
    # Prompt
    prompt = ChatPromptTemplate.from_template("""
    You are a helpful assistant.
    Answer ONLY from the context below.
    If the answer is not present, say "I don't know".

    Context:
    {context}

    Question:
    {question}
    """)
    
    # Create chain
    chain = (
        {
            "context": retriever,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
    )
    
    return chain

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not supported. Please upload PDF, TXT, or DOCX files.'}), 400
    
    # Generate session ID
    session_id = str(uuid.uuid4())
    session['session_id'] = session_id
    
    # Save file
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    try:
        # Load and process document
        documents = load_document(file_path)
        create_vectorstore(documents, session_id)
        
        # Clean up uploaded file
        os.remove(file_path)
        
        return jsonify({
            'success': True,
            'message': f'Successfully uploaded and processed {filename}',
            'session_id': session_id
        })
    
    except Exception as e:
        # Clean up on error
        if os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/ask', methods=['POST'])
def ask_question():
    data = request.get_json()
    question = data.get('question', '').strip()
    
    if not question:
        return jsonify({'error': 'Question is required'}), 400
    
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'error': 'No document uploaded. Please upload a document first.'}), 400
    
    try:
        chain = get_qa_chain(session_id)
        result = chain.invoke(question)
        
        return jsonify({
            'answer': result.content,
            'question': question
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing question: {str(e)}'}), 500

@app.route('/reset', methods=['POST'])
def reset_session():
    session_id = session.get('session_id')
    if session_id:
        # Clean up FAISS index
        index_path = f"faiss_indexes/{session_id}"
        if os.path.exists(index_path):
            import shutil
            shutil.rmtree(index_path)
    
    session.clear()
    return jsonify({'success': True, 'message': 'Session reset successfully'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
