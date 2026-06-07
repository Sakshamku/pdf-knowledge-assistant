# Document Q&A System

A web-based application that allows users to upload documents (PDF, TXT, DOCX) and ask questions about their content using LangChain and Mistral AI.

## Features

- **Document Upload**: Support for PDF, TXT, and DOCX files
- **Drag & Drop Interface**: Easy file upload with drag-and-drop functionality
- **Real-time Q&A**: Ask questions and get answers based on document content
- **Session Management**: Each upload creates a unique session for Q&A
- **Modern UI**: Clean, responsive interface using Tailwind CSS
- **Error Handling**: Comprehensive error messages and validation

## Technology Stack

- **Backend**: Flask (Python)
- **AI/ML**: LangChain, Mistral AI, FAISS vector store
- **Frontend**: HTML, CSS, JavaScript, Tailwind CSS
- **Document Processing**: PyPDF, python-docx

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Create a `.env` file with your API keys:

```env
MISTRAL_API_KEY=your_mistral_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here  # Optional, not used in current implementation
```

### 3. Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

## Usage

1. **Upload a Document**:
   - Click "Browse Files" or drag and drop a PDF, TXT, or DOCX file
   - Maximum file size: 16MB

2. **Ask Questions**:
   - Once the document is processed, you can ask questions about its content
   - Type your question in the input field and press Enter or click "Ask"

3. **Reset Session**:
   - Click the "Reset" button to upload a new document

## File Structure

```
langchain-pdf-qa/
├── app.py                 # Flask web application
├── config.py             # Configuration and API keys
├── ingest.py             # Document ingestion script
├── qa.py                 # Command-line Q&A interface
├── requirements.txt      # Python dependencies
├── templates/
│   └── index.html        # Web interface
├── uploads/              # Temporary file uploads
├── faiss_indexes/        # Vector store indexes
├── data/                 # Sample documents
└── venv/                 # Virtual environment
```

## API Endpoints

- `GET /` - Main web interface
- `POST /upload` - Upload and process documents
- `POST /ask` - Ask questions about uploaded documents
- `POST /reset` - Reset the current session

## How It Works

1. **Document Processing**:
   - Uploaded documents are loaded using appropriate loaders
   - Text is split into chunks using RecursiveCharacterTextSplitter
   - Chunks are embedded using Mistral AI embeddings
   - Vector store is created using FAISS for efficient similarity search

2. **Question Answering**:
   - Questions are embedded and searched against the document chunks
   - Relevant context is retrieved and passed to Mistral AI
   - AI generates answers based only on the provided context

## Security Notes

- Files are temporarily stored and deleted after processing
- Each session gets a unique ID for isolation
- File uploads are validated for type and size
- API keys should be kept secure and not committed to version control

## Troubleshooting

- **File upload fails**: Check file format and size (must be PDF, TXT, or DOCX, under 16MB)
- **No answers returned**: Ensure the document contains relevant information for your question
- **API errors**: Verify your Mistral API key is correctly set in the `.env` file

## Future Enhancements

- Support for more file formats (CSV, JSON, etc.)
- Document history and saved sessions
- Export chat conversations
- Batch document processing
- Advanced search filters
- Integration with more AI models
