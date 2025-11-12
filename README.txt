JD–CV Batch Evaluator

A Streamlit-based tool to evaluate multiple CVs against a job description using Ollama LLM models (LLaMA3, Qwen2.5, DeepSeek). Automatically calculates match scores, ranks resumes, and provides CSV download of results.

######Note: Refer Demo Video in Main Folder for Easier Understanding#######

#Features#

Upload 1 Job Description (TXT, DOCX, DOC, PDF)

Upload multiple CVs (TXT, DOCX, DOC, PDF)

Evaluate CVs using LLaMA3, Qwen2.5:0.5b, DeepSeek-r1:1.5b

Automatic ranking based on match score

Download results as CSV

Real-time progress bar with ETA

#Requirements#

Python 3.10+

Streamlit

Ollama CLI (see installation below)

Python packages:

pip install streamlit pandas python-docx textract PyPDF2 docxtpl

Ollama Installation

Install Ollama CLI from the official site:
https://ollama.com/download

Verify installation:

ollama --version


Pull required models (choose any/all of these):

ollama pull llama3
ollama pull qwen2.5:0.5b
ollama pull deepseek-r1:1.5b

Setup

Place project files in a folder:

main.py
app.py


Ensure all required Python packages are installed (see Requirements section)

Ensure Ollama is installed and models are pulled

Running the App

Run the Streamlit app with:

streamlit run app.py


Open the browser window

Upload 1 JD file and multiple CV files

Select the LLM model to use for evaluation

Click "Evaluate All CVs"

Download results as CSV

Folder Structure
project/
│
├─ app.py           # Streamlit frontend
├─ main.py          # Backend: file reading, resume extraction, scoring
├─ uploads/         # Temporary folder for uploaded files
└─ README.txt

Notes

Ensure Ollama is running and models are installed locally

Supported file types: TXT, DOCX, DOC, PDF

Match scores are between 0–100

Large CVs may take some time; progress bar and ETA are shown