#!/usr/bin/env python3
import subprocess
import sys
import threading
import time
import os

DEFAULT_MODEL = "llama3.2:1b"
spinner_running = False

# ANSI color codes
GREEN = "\033[92m"
RESET = "\033[0m"

file_content = ""
file_path = ""
last_response = ""


def spinner():
    """Cool waiting spinner animation."""
    global spinner_running
    symbols = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    i = 0
    while spinner_running:
        sys.stdout.write(f"\rGPT is thinking... {symbols[i % len(symbols)]}")
        sys.stdout.flush()
        i += 1
        time.sleep(0.08)
    sys.stdout.write("\r" + " " * 40 + "\r")  # clear line


def get_local_models():
    """Return a list of installed Ollama models."""
    try:
        output = subprocess.check_output(["ollama", "list"]).decode()
        models = []
        for line in output.splitlines():
            parts = line.split()
            if len(parts) >= 1 and ":" in parts[0]:
                models.append(parts[0])
        return models
    except Exception:
        return []


def choose_model():
    """Ask user which local model to use."""
    models = get_local_models()

    print("\nAvailable Local Models:")
    if models:
        for i, m in enumerate(models, 1):
            print(f"  {i}. {m}")
    else:
        print("  (No models installed — Ollama may still auto-pull.)")

    print(f"\nPress Enter to use default model: {DEFAULT_MODEL}")
    choice = input("Choose a model: ").strip()

    if choice == "":
        return DEFAULT_MODEL

    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(models):
            return models[idx]
        print("Invalid number. Using default model.")
        return DEFAULT_MODEL

    if choice in models:
        return choice

    print("Invalid selection. Using default model.")
    return DEFAULT_MODEL


def read_pdf(path):
    """Convert PDF to text using pdftotext."""
    try:
        txt_path = path + ".txt"
        subprocess.run(["pdftotext", path, txt_path])
        with open(txt_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None


def load_file(path):
    """Loads file content with smart handling."""
    global file_content, file_path

    if not os.path.exists(path):
        return f"❌ File not found: {path}"

    file_path = path

    if path.lower().endswith(".pdf"):
        text = read_pdf(path)
        if not text:
            return "❌ Cannot read PDF. Install `pdftotext` first."
        file_content = text
        return f"📄 PDF converted and loaded: {path}"

    try:
        with open(path, "r", encoding="utf-8") as f:
            file_content = f.read()
        return f"📄 Loaded file: {path}"
    except Exception as e:
        return f"❌ Could not read file: {e}"


def chunk_text(text, chunk_size=4000):
    """Split long text into safe chunks for LLM input."""
    return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]


def ollama_run(model, prompt):
    """Run model through Ollama via `ollama run`."""
    try:
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt,
            text=True,
            capture_output=True
        )
        return result.stdout.strip() or "(No response)"
    except Exception as e:
        return f"(Error: {e})"


def ask_about_file(model, question):
    global file_content
    if not file_content:
        return "❌ No file loaded. Use /read <path> first."

    chunks = chunk_text(file_content)

    answer = ""
    for i, chunk in enumerate(chunks, 1):
        print(f"\n🔍 Analyzing chunk {i}/{len(chunks)}...")
        prompt = f"""
You are analyzing a document. This is CHUNK {i} of {len(chunks)}.
Document chunk content:

\"\"\"\n{chunk}\n\"\"\"

User Question: {question}

If you cannot answer from this chunk alone, say "continue".
"""
        reply = ollama_run(model, prompt)
        if "continue" not in reply.lower():
            answer = reply

    if answer:
        return answer
    else:
        return "I reviewed all chunks, but the answer was not directly present."


def convert_file(input_file, output_file=None):
    """Convert between document formats: docx/pdf/html/txt <-> md"""
    if not os.path.exists(input_file):
        return f"Error: File not found: {input_file}"
    
    input_ext = os.path.splitext(input_file)[1].lower()
    
    # Auto-generate output filename if not provided
    if not output_file:
        base_name = os.path.splitext(input_file)[0]
        # Default conversions to markdown
        if input_ext in ['.docx', '.doc', '.pdf', '.html', '.htm', '.txt']:
            output_file = base_name + '.md'
        else:
            return f"Error: Cannot determine output format. Please specify output file."
    
    output_ext = os.path.splitext(output_file)[1].lower()
    
    try:
        # PDF to text/markdown
        if input_ext == '.pdf':
            try:
                import pdfplumber
                with pdfplumber.open(input_file) as pdf:
                    text = ''
                    for page in pdf.pages:
                        text += page.extract_text() + '\n\n'
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    if output_ext == '.md':
                        f.write(f"# Converted from {os.path.basename(input_file)}\n\n{text}")
                    else:
                        f.write(text)
                return f"✅ Converted: {os.path.abspath(output_file)}"
            except ImportError:
                return "Error: pdfplumber not installed. Run: pip install pdfplumber"
        
        # Word to markdown/other
        elif input_ext in ['.docx', '.doc']:
            try:
                import pypandoc
                pypandoc.convert_file(input_file, output_ext[1:], outputfile=output_file)
                return f"✅ Converted: {os.path.abspath(output_file)}"
            except ImportError:
                return "Error: pypandoc not installed. Run: pip install pypandoc && brew install pandoc"
            except RuntimeError as e:
                return f"Error: Pandoc not found. Run: brew install pandoc\n{e}"
        
        # HTML to markdown
        elif input_ext in ['.html', '.htm']:
            try:
                import pypandoc
                pypandoc.convert_file(input_file, output_ext[1:], outputfile=output_file)
                return f"✅ Converted: {os.path.abspath(output_file)}"
            except ImportError:
                return "Error: pypandoc not installed. Run: pip install pypandoc && brew install pandoc"
        
        # Markdown to other formats
        elif input_ext == '.md':
            try:
                import pypandoc
                pypandoc.convert_file(input_file, output_ext[1:], outputfile=output_file)
                return f"✅ Converted: {os.path.abspath(output_file)}"
            except ImportError:
                return "Error: pypandoc not installed. Run: pip install pypandoc && brew install pandoc"
        
        # Plain text to markdown
        elif input_ext == '.txt':
            with open(input_file, 'r', encoding='utf-8') as f:
                content = f.read()
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"# {os.path.basename(input_file)}\n\n{content}")
            return f"✅ Converted: {os.path.abspath(output_file)}"
        
        else:
            return f"Error: Unsupported input format: {input_ext}"
    
    except Exception as e:
        return f"Error during conversion: {e}"


def main():
    global spinner_running, file_content, file_path, last_response
    print("Local GPT REPL (Ollama) — Ctrl+C to exit")

    model = choose_model()
    print(f"\nUsing model: {model}")

    history = ""

    while True:
        try:
            user_input = input("\nYou: ").strip()
            if not user_input:
                continue

            # -----------------------------------------
            # HELP & EXIT
            # -----------------------------------------
            if user_input == "/?" or user_input == "/help":
                print("\n=== Available Commands ===")
                print("\nFile Operations:")
                print("  /read <filename>       - Load a file into memory")
                print("  /showfile [filename]   - Show loaded file preview (or load & show)")
                print("  /clearfile             - Clear loaded file from memory")
                print("  /askfile <question>    - Ask questions about the loaded file")
                print("  /export <filename>     - Export last LLM response to markdown file")
                print("  /export-append <file>  - Append last LLM response to markdown file")
                print("  /convert <input> [out] - Convert documents (docx/pdf/html/txt ↔ md/pdf/html)")
                print("\nShell Commands:")
                print("  !<command>             - Run shell command (e.g., !ls, !pwd)")
                print("  /shell <command>       - Run shell command (alternative syntax)")
                print("  !cd <path>             - Change directory")
                print("  /goto <location>       - Quick jump (python, projects)")
                print("\nSystem:")
                print("  /? or /help            - Show this help message")
                print("  /exit or /quit         - Exit the program")
                print("\nChat:")
                print("  <message>              - Talk to the AI model")
                print("")
                continue

            if user_input == "/exit" or user_input == "/quit":
                print("Goodbye!")
                sys.exit(0)

            # -----------------------------------------
            # GOTO SHORTCUT (mirrors your zsh goto function)
            # -----------------------------------------
            if user_input.startswith("/goto ") or user_input.startswith("!goto "):
                location = user_input.replace("/goto ", "").replace("!goto ", "").strip()
                goto_paths = {
                    "python": "/Users/kevinkhan/OneDrive/OneDrive - n a/KB/Education/python/",
                    "projects": "/Users/kevinkhan/OneDrive/OneDrive - n a/Projects"
                }
                if location in goto_paths:
                    try:
                        os.chdir(goto_paths[location])
                        print(f"Changed directory to: {os.getcwd()}")
                    except Exception as e:
                        print(f"Error: {e}")
                else:
                    print(f"Usage: /goto [python|projects]")
                continue

            # -----------------------------------------
            # FILE COMMANDS
            # -----------------------------------------
            if user_input.startswith("/read "):
                result = load_file(user_input.replace("/read ", "").strip())
                print(result)
                continue

            if user_input.startswith("/showfile"):
                # Support both "/showfile" and "/showfile <filename>"
                parts = user_input.split(maxsplit=1)
                if len(parts) > 1:
                    # Load the file first
                    filename = parts[1].strip()
                    result = load_file(filename)
                    print(result)
                    if file_content:  # Only show preview if load succeeded
                        print("\n--- File Preview ---")
                        print(file_content[:2000] + ("..." if len(file_content) > 2000 else ""))
                else:
                    # Show currently loaded file
                    if file_content:
                        print("\n--- File Preview ---")
                        print(file_content[:2000] + ("..." if len(file_content) > 2000 else ""))
                    else:
                        print("No file loaded. Use '/read <filename>' or '/showfile <filename>' first.")
                continue

            if user_input == "/clearfile":
                file_content = ""
                print("🗑 File content cleared.")
                continue

            if user_input.startswith("/export-append "):
                filename = user_input.replace("/export-append ", "").strip()
                if not filename:
                    print("Usage: /export-append <filename>")
                    continue
                
                if not last_response:
                    print("No response to append. Chat with the AI first.")
                    continue
                
                # Add .md extension if not present
                if not filename.endswith(".md"):
                    filename += ".md"
                
                try:
                    # Check if file exists to determine header
                    file_exists = os.path.exists(filename)
                    with open(filename, "a", encoding="utf-8") as f:
                        if file_exists:
                            f.write(f"\n\n---\n\n## Response\n\n{last_response}\n")
                        else:
                            f.write(f"# LLM Responses\n\n{last_response}\n")
                    print(f"✅ Appended to: {os.path.abspath(filename)}")
                except Exception as e:
                    print(f"Error appending to file: {e}")
                continue

            if user_input.startswith("/export "):
                filename = user_input.replace("/export ", "").strip()
                if not filename:
                    print("Usage: /export <filename>")
                    continue
                
                if not last_response:
                    print("No response to export. Chat with the AI first.")
                    continue
                
                # Add .md extension if not present
                if not filename.endswith(".md"):
                    filename += ".md"
                
                try:
                    with open(filename, "w", encoding="utf-8") as f:
                        f.write(f"# LLM Response\n\n{last_response}\n")
                    print(f"✅ Exported to: {os.path.abspath(filename)}")
                except Exception as e:
                    print(f"Error exporting file: {e}")
                continue

            if user_input.startswith("/convert "):
                args = user_input.replace("/convert ", "").strip().split(maxsplit=1)
                if not args or not args[0]:
                    print("Usage: /convert <input_file> [output_file]")
                    print("Examples:")
                    print("  /convert document.docx          → document.md")
                    print("  /convert report.pdf report.txt  → extract to text")
                    print("  /convert file.md output.pdf     → markdown to PDF")
                    print("  /convert page.html page.md      → HTML to markdown")
                    continue
                
                input_file = args[0]
                output_file = args[1] if len(args) > 1 else None
                
                result = convert_file(input_file, output_file)
                print(result)
                continue

            if user_input.startswith("/askfile "):
                question = user_input.replace("/askfile ", "").strip()

                # Start spinner
                spinner_running = True
                sp = threading.Thread(target=spinner)
                sp.start()

                answer = ask_about_file(model, question)

                spinner_running = False
                sp.join()

                last_response = answer
                print(f"\n{GREEN}GPT (File Analysis): {answer}{RESET}")
                continue

            # -----------------------------------------
            # SHELL COMMANDS
            # -----------------------------------------
            if user_input.startswith("!") or user_input.startswith("/shell "):
                # Extract command (remove ! or /shell prefix)
                if user_input.startswith("!"):
                    cmd = user_input[1:].strip()
                else:
                    cmd = user_input.replace("/shell ", "").strip()
                
                if not cmd:
                    print("Usage: !<command> or /shell <command>")
                    print("Examples: !ls -la, !pwd, !cd /path, /shell mkdir test")
                    continue
                
                # Handle cd specially to change working directory
                if cmd.startswith("cd ") or cmd == "cd":
                    path = cmd[3:].strip() if len(cmd) > 2 else os.path.expanduser("~")
                    if not path:
                        path = os.path.expanduser("~")
                    try:
                        # Expand ~ and relative paths
                        path = os.path.expanduser(path)
                        os.chdir(path)
                        print(f"Changed directory to: {os.getcwd()}")
                    except FileNotFoundError:
                        print(f"Error: Directory not found: {path}")
                    except PermissionError:
                        print(f"Error: Permission denied: {path}")
                    except Exception as e:
                        print(f"Error changing directory: {e}")
                    continue
                
                try:
                    # Source .zshrc, run command, and print final directory
                    # This captures directory changes from aliases like 'goto'
                    full_cmd = f'source ~/.zshrc 2>/dev/null; {cmd}; echo "::PWD::$(pwd)"'
                    result = subprocess.run(
                        full_cmd,
                        shell=True,
                        executable='/bin/zsh',
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    
                    # Check if command changed directory (look for ::PWD:: marker)
                    output_lines = result.stdout.split('\n')
                    new_dir = None
                    clean_output = []
                    for line in output_lines:
                        if line.startswith('::PWD::'):
                            new_dir = line.replace('::PWD::', '').strip()
                        else:
                            clean_output.append(line)
                    
                    # Update Python's working directory if command changed it
                    if new_dir and new_dir != os.getcwd():
                        try:
                            os.chdir(new_dir)
                            print(f"Changed directory to: {new_dir}")
                        except:
                            pass
                    
                    # Print command output (without the ::PWD:: marker)
                    clean_output_str = '\n'.join(clean_output).strip()
                    if clean_output_str:
                        print(clean_output_str)
                    if result.stderr:
                        print(f"Error: {result.stderr}")
                    if result.returncode != 0:
                        print(f"Exit code: {result.returncode}")
                except subprocess.TimeoutExpired:
                    print("Command timed out after 30 seconds")
                except Exception as e:
                    print(f"Error running command: {e}")
                continue

            # -----------------------------------------

            # Normal REPL conversation
            history += f"\nUser: {user_input}\nAssistant:"

            spinner_running = True
            sp = threading.Thread(target=spinner)
            sp.start()

            reply = ollama_run(model, history)

            spinner_running = False
            sp.join()

            last_response = reply
            print(f"{GREEN}GPT: {reply}{RESET}\n")

            history += f" {reply}"

        except KeyboardInterrupt:
            spinner_running = False
            print("\nExiting.")
            sys.exit(0)


if __name__ == "__main__":
    main()
