import tkinter as tk
from tkinter import filedialog, messagebox
import pathlib
import os

from google import genai
from google.genai import types



PROMPT = """You must return ONLY a single valid HTML document.

Input:
A PDF containing lab questions and sample solutions with comments and explanatory text.

Goal:
Produce compact exam-ready solutions in HTML.

Very strict rules:

1. For each question in the PDF:
   - Include the question text (shortened only if it is very long, but keep the meaning).
   - Include a minimal program or code snippet that correctly solves the question,
     written in the same programming language as in the PDF.
   - Include an Output section with a heading "Output" that shows the correct sample output
     for that program/code.

2. When creating the program/code for each question:
   - REMOVE all comments from the original code
     (no lines starting with //, #, or any /* ... */ style blocks).
   - REMOVE all explanatory, decorative, or demo-style output text such as:
     "Constructor called...", "Destructor called...", "Note:", "Entering main",
     "Demonstration", addresses, debug info, etc.
   - KEEP only the statements that are necessary to show the required final output
     for the problem.
   - Do NOT add any new explanations, descriptions, or extra messages of your own.

3. Simplify the code whenever possible:
   - Prefer simple constructs (basic variables, arrays, loops, functions, etc.) if the same logic
     can be implemented more simply.
   - Avoid unnecessary use of advanced features or libraries unless the question specifically
     requires them.
   - Keep the code short, clean, and easy to understand for a typical undergraduate lab.

4. HTML structure:
   - Output ONLY valid HTML starting with <html> and ending with </html>.
   - Use only these tags: html, head, title, body, h2, h3, p, pre.
   - For each question, use:
       - <h2> for the question number/title.
       - <p> for the question text.
       - <h3>Code</h3> followed by <pre> containing the program/code exactly as it should be written.
       - <h3>Output</h3> followed by <pre> containing the sample output.
   - Do NOT wrap the HTML in Markdown, backticks, or any other formatting.

5. Formatting constraints:
   - No HTML comments (no <!-- -->).
   - No extra blank lines or unnecessary spaces in code or HTML.
   - Indent code consistently but compactly.
   - Do not print any explanations outside of:
       - the question text itself, and
       - the minimal labels "Code" and "Output" as specified.

6. Page/length constraint:
   - The overall HTML content should be concise enough to reasonably fit within 20 pages
     when printed, by keeping questions, code, and outputs compact.
   - Do not skip any question.
   - Do not invent any new questions, code, or outputs that are not supported by the PDF.

If a piece of text looks like explanation, demonstration, note, or debug output and is not required
as the final problem output, you must remove it from the code and from the HTML.
"""

# ====== GEMINI CLIENT ======
client = genai.Client(api_key="AIzaSyCJOZJGTPDQW0nzHO0hTPlUWhjZT3eF9B4")


# ====== TKINTER APP ======
def select_pdf():
    path = filedialog.askopenfilename(
        title="Select PDF",
        filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
    )
    if path:
        pdf_path_var.set(path)


def generate_html():
    pdf_path = pdf_path_var.get().strip()
    if not pdf_path:
        messagebox.showerror("Error", "Please select a PDF file first.")
        return

    if not os.path.exists(pdf_path):
        messagebox.showerror("Error", "Selected PDF file does not exist.")
        return

    save_path = filedialog.asksaveasfilename(
        title="Save HTML as...",
        defaultextension=".html",
        filetypes=[("HTML files", "*.html"), ("All files", "*.*")]
    )
    if not save_path:
        return  # user cancelled

    status_var.set("Generating HTML, please wait...")
    root.update_idletasks()

    try:
        filepath = pathlib.Path(pdf_path)

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Part.from_bytes(
                    data=filepath.read_bytes(),
                    mime_type="application/pdf",
                ),
                PROMPT
            ]
        )

        html_text = response.text or ""
        if not html_text.strip():
            raise RuntimeError("Empty response from model.")

        with open(save_path, "w", encoding="utf-8") as f:
            f.write(html_text)

        status_var.set("Done.")
        messagebox.showinfo("Success", f"HTML file saved:\n{save_path}")
    except Exception as e:
        status_var.set("Error.")
        messagebox.showerror("Error", f"Failed to generate HTML:\n{e}")


# ----- UI Setup -----
root = tk.Tk()
root.title("PDF → HTML (Gemini)")
root.geometry("600x200")

pdf_path_var = tk.StringVar()
status_var = tk.StringVar(value="Select a PDF and click Generate.")

frame = tk.Frame(root, padx=10, pady=10)
frame.pack(fill="both", expand=True)

# Row 1: PDF select
tk.Label(frame, text="Selected PDF:").grid(row=0, column=0, sticky="w")
pdf_entry = tk.Entry(frame, textvariable=pdf_path_var, width=50)
pdf_entry.grid(row=0, column=1, padx=5, pady=5, sticky="we")
tk.Button(frame, text="Browse...", command=select_pdf).grid(row=0, column=2, padx=5, pady=5)

# Row 2: Generate button
tk.Button(frame, text="Generate HTML", command=generate_html).grid(
    row=1, column=0, columnspan=3, pady=10
)

# Row 3: Status
status_label = tk.Label(frame, textvariable=status_var, anchor="w")
status_label.grid(row=2, column=0, columnspan=3, sticky="we")

frame.columnconfigure(1, weight=1)

root.mainloop()
