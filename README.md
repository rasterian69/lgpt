# LGPT - Local GPT REPL

A powerful command-line interface for interacting with local LLMs via Ollama, featuring file operations, document conversion, and shell integration.

## Features

### 🤖 AI Chat
- Interactive conversation with local LLM models (via Ollama)
- Conversation history maintained throughout session
- Green colored responses for easy reading
- Support for multiple Ollama models

### 📄 File Operations
- **Load files**: Read any text file into memory
- **Analyze files**: Ask questions about loaded files with chunked processing
- **Preview files**: Show first 2000 characters of loaded files
- **Export responses**: Save LLM responses to markdown files
- **Append responses**: Add multiple LLM responses to same file

### 🔄 Document Conversion
Convert between multiple document formats:
- **PDF → Markdown/Text**: Extract text from PDFs
- **Word → Markdown**: .docx/.doc to markdown
- **HTML → Markdown**: Web pages to markdown  
- **Markdown → PDF/HTML/DOCX**: Convert markdown to other formats
- **Text → Markdown**: Plain text with formatting

### 🐚 Shell Integration
- Execute any shell command with `!` prefix
- Full zsh alias support (loads from `~/.zshrc`)
- Persistent directory changes with `!cd` or `/goto`
- Quick navigation shortcuts

## Installation

### Prerequisites
```bash
# Install Ollama
brew install ollama

# Pull a model
ollama pull llama3.2:1b

# Start Ollama server (if not already running)
ollama serve
```

### Optional Dependencies
For document conversion features:
```bash
# PDF support
pip install pdfplumber

# Word/HTML/Markdown conversion
pip install pypandoc
brew install pandoc
```

## Usage

### Start the REPL
```bash
python3 lgpt.py
# Or make it executable and add to PATH
chmod +x lgpt.py
./lgpt.py
```

### Quick Reference

#### File Commands
```bash
/read <filename>          # Load file into memory
/showfile [filename]      # Show loaded file preview (or load & show)
/clearfile                # Clear loaded file from memory
/askfile <question>       # Ask questions about loaded file
/export <filename>        # Export last response to markdown (overwrite)
/export-append <filename> # Append last response to markdown
/convert <input> [output] # Convert document formats
```

#### Shell Commands
```bash
!<command>                # Run any shell command
!ls -la                   # List files
!pwd                      # Print working directory
!cd /path/to/dir          # Change directory (persists in session)
!grep "text" file.txt     # Search files
/shell <command>          # Alternative syntax for shell commands
/goto <location>          # Quick jump (python, projects)
```

#### System Commands
```bash
/?                        # Show help menu
/help                     # Show help menu
/exit                     # Exit the program
/quit                     # Exit the program
```

#### Chat
Simply type your message and press Enter to chat with the AI.

## Examples

### Document Conversion
```bash
# Convert Word document to markdown
You: /convert report.docx

# Extract PDF to text
You: /convert document.pdf output.txt

# Convert markdown to PDF
You: /convert notes.md presentation.pdf

# HTML to markdown
You: /convert webpage.html article.md
```

### File Analysis
```bash
# Load and analyze a file
You: /read large_document.txt
You: /askfile What are the main topics discussed?

# Show file preview
You: /showfile

# Load and show in one command
You: /showfile another_file.py
```

### Export Workflow
```bash
# Chat and export
You: Summarize the key points of machine learning
GPT: [Response about ML...]
You: /export ml_summary.md

# Build a document with multiple responses
You: What is Python?
GPT: [Response about Python...]
You: /export-append languages.md

You: What is JavaScript?
GPT: [Response about JavaScript...]
You: /export-append languages.md
```

### Shell Integration
```bash
# Navigate and work with files
You: /goto projects
You: !ls -la
You: !cd myproject
You: !git status
You: !code .

# Use your custom zsh aliases
You: !goto python
You: !myalias
```

## Configuration

### Custom Goto Locations
Edit the `goto_paths` dictionary in the script (around line 290):
```python
goto_paths = {
    "python": "/path/to/your/python/directory",
    "projects": "/path/to/your/projects",
    "docs": "/path/to/your/docs",  # Add your own
}
```

### Default Model
Change the `DEFAULT_MODEL` constant at the top of the script:
```python
DEFAULT_MODEL = "llama3.2:1b"  # or mistral:latest, etc.
```

## Tips

1. **Large files**: The `/askfile` command automatically chunks large files for processing
2. **Directory persistence**: Use `!cd` or `/goto` for directory changes that persist across commands
3. **Aliases**: All your zsh aliases and functions are available with `!` commands
4. **Export workflow**: Use `/export-append` to build documentation from multiple AI responses
5. **File preview**: Use `/showfile filename` to quickly load and preview without separate commands

## Requirements

- Python 3.7+
- Ollama (installed and running)
- Optional: pdfplumber, pypandoc, pandoc (for document conversion)

## License

Free to use and modify.

## Author

Built for efficient local LLM interaction and document processing workflows.
