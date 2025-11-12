import streamlit as st
import os
import json
import pandas as pd
import time
from main import read_file, extract_resume_fields, evaluate_resume_match

st.set_page_config(page_title="JD–CV Batch Evaluator", page_icon="🧠", layout="centered")

st.title("🧠 JD–CV Batch Evaluator (Powered by Ollama)")
st.markdown("Upload **1 Job Description** and **multiple CVs** to evaluate contextual fit scores automatically.")

# ---------- Model Selection ----------
model_choice = st.selectbox(
    "🤖 Choose a Model for Evaluation:",
    options=[
        "llama3",
        "qwen2.5:0.5b",
        "deepseek-r1:1.5b"
    ],
    index=0
)

# ---------- Upload section ----------
jd_file = st.file_uploader("📄 Upload Job Description (TXT, DOCX, DOC, PDF)", type=["txt", "docx", "doc", "pdf"])
cv_files = st.file_uploader("🧑‍💼 Upload Multiple CVs (TXT, DOCX, DOC, PDF)", type=["txt", "docx", "doc", "pdf"], accept_multiple_files=True)

# ---------- Process Button ----------
if st.button("🚀 Evaluate All CVs"):
    if not jd_file or not cv_files:
        st.error("Please upload both a Job Description and at least one CV.")
    else:
        os.makedirs("uploads", exist_ok=True)
        jd_path = os.path.join("uploads", jd_file.name)

        with open(jd_path, "wb") as f:
            f.write(jd_file.getbuffer())

        job_desc = read_file(jd_path)
        if not job_desc:
            st.error("❌ Unable to read the job description file.")
        else:
            total_cvs = len(cv_files)
            progress = st.progress(0)
            status_text = st.empty()
            results = []

            st.info(f"🔍 Using model: **{model_choice}**")

            start_time = time.time()

            for i, cv_file in enumerate(cv_files, start=1):
                status_text.text(f"Processing CV {i}/{total_cvs}: {cv_file.name}")

                cv_path = os.path.join("uploads", cv_file.name)
                with open(cv_path, "wb") as f:
                    f.write(cv_file.getbuffer())

                cv_text = read_file(cv_path)
                if not cv_text:
                    results.append({
                        "File Name": cv_file.name,
                        "Match Score": 0,
                        "Reason": "Unable to read file."
                    })
                    continue

                resume_data = extract_resume_fields(cv_text, model_choice)
                result = evaluate_resume_match(resume_data, job_desc, model_choice)

                results.append({
                    "File Name": cv_file.name,
                    "Match Score": result.get("match_score", 0),
                    "Reason": result.get("reason", "N/A")
                })

                # Update progress
                elapsed = time.time() - start_time
                avg_time = elapsed / i
                est_remaining = avg_time * (total_cvs - i)
                progress.progress(i / total_cvs)
                status_text.text(
                    f"⏱️ Processed {i}/{total_cvs} CVs | "
                    f"Elapsed: {elapsed:.1f}s | "
                    f"ETA: {est_remaining:.1f}s remaining"
                )

            total_time = time.time() - start_time
            status_text.text(f"✅ All CVs processed successfully in {total_time:.1f} seconds!")

            # ---------- Ranking ----------
            def rank_resumes(data):
                df = pd.DataFrame(data)
                df = df.sort_values(by="Match Score", ascending=False).reset_index(drop=True)
                df["Rank"] = df.index + 1
                return df

            ranked_df = rank_resumes(results)

            st.subheader("🏆 Ranked Results")
            st.dataframe(ranked_df[["Rank", "File Name", "Match Score", "Reason"]], use_container_width=True)

            st.success(f"✅ Ranking complete in {total_time:.1f} seconds!")

            # ---------- Download option ----------
            csv_path = "uploads/results.csv"
            ranked_df.to_csv(csv_path, index=False)
            with open(csv_path, "rb") as f:
                st.download_button(
                    label="📥 Download Results as CSV",
                    data=f,
                    file_name="jd_cv_ranking_results.csv",
                    mime="text/csv"
                )

# ---------- Footer ----------
st.markdown("---")
st.caption("Built with 💙 Streamlit + Ollama + LLaMA/Qwen/DeepSeek")

