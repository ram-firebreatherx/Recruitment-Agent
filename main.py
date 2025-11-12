import os
import json
import subprocess
from docx import Document
import textract
import math
from statistics import mean
from PyPDF2 import PdfReader
from docxtpl import DocxTemplate
import time

# ---------- File reading ----------
def read_file(filepath):
    ext = os.path.splitext(filepath)[-1].lower()
    try:
        if ext == ".txt":
            return open(filepath, "r", encoding="utf-8").read()
        elif ext == ".docx":
            doc = Document(filepath)
            return "\n".join([p.text for p in doc.paragraphs])
        elif ext == ".doc":
            return textract.process(filepath).decode("utf-8")
        elif ext == ".pdf":
            reader = PdfReader(filepath)
            return "\n".join([p.extract_text() for p in reader.pages if p.extract_text()])
        else:
            return None
    except Exception:
        return None


# ---------- Call Ollama ----------
def run_ollama(prompt: str, model_name: str) -> str:
    """
    Calls a chosen Ollama model (llama3, qwen2.5:0.5b, deepseek-r1:1.5b)
    and extracts the text response.
    """
    try:
        result = subprocess.run(
            ["ollama", "run", model_name],
            input=prompt.encode("utf-8"),
            capture_output=True,
            timeout=180
        )

        output = result.stdout.decode("utf-8", errors="ignore").strip()

        if not output:
            return "No response from model."

        # Try to isolate JSON if present
        json_start = output.find("{")
        json_end = output.rfind("}") + 1
        if json_start != -1 and json_end > json_start:
            possible_json = output[json_start:json_end]
            return possible_json.strip()
        else:
            return output.strip()

    except subprocess.TimeoutExpired:
        return "Error: model took too long to respond."
    except Exception as e:
        return f"Error calling model: {e}"


# ---------- Extract Resume Fields ----------
def extract_resume_fields(cv_text: str, model_name: str) -> dict:
    prompt = f"""
Extract structured resume information from the following CV text.
Return JSON with these fields: name, contact, education, experience, skills, achievements, projects.
CV TEXT:
\"\"\"{cv_text}\"\"\"
"""
    response = run_ollama(prompt, model_name)
    try:
        return json.loads(response)
    except:
        return {"raw_text": cv_text}


# ---------- Evaluate Resume Match ----------
def evaluate_resume_match(resume_data: dict, job_desc: str, model_name: str) -> dict:
    """
    Split the resume text into 5 chunks and evaluate each chunk against the JD.
    Average the match scores and summarize the reasons.
    """
    resume_text = json.dumps(resume_data, ensure_ascii=False)
    chunk_size = math.ceil(len(resume_text) / 5)
    chunks = [resume_text[i:i + chunk_size] for i in range(0, len(resume_text), chunk_size)]

    all_scores = []
    all_reasons = []

    for idx, chunk in enumerate(chunks, 1):
        prompt = f"""
You are an HR analyst comparing resumes to job descriptions.

Job Description:
\"\"\"{job_desc}\"\"\"

Resume Chunk {idx}/5:
\"\"\"{chunk}\"\"\"

Return a JSON with:
- "reason": one line describing why this part of the resume suits or doesn’t suit the JD
- "match_score": number between 0 and 100
Ensure output is valid JSON.
"""
        response = run_ollama(prompt, model_name)

        try:
            data = json.loads(response)
            score = float(data.get("match_score", 0))
            reason = data.get("reason", "").strip()
        except:
            score = 0
            reason = "Could not analyze this section."

        all_scores.append(score)
        all_reasons.append(reason)

    avg_score = round(mean(all_scores), 2)
    merged_reason = " ".join(all_reasons)

    summary_prompt = f"""
Summarize the following analysis into two concise lines explaining why the candidate suits (or not) the job.

Full Analysis:
\"\"\"{merged_reason}\"\"\"

Return only 2 short sentences.
"""
    final_reason = run_ollama(summary_prompt, model_name).strip()

    return {
        "reason": final_reason,
        "match_score": avg_score
    }



