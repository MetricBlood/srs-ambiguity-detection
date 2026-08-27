import os
import re
import time
import pandas as pd
from docx import Document

# List of vague/ambiguous terms to detect
ambiguous_terms = [
    "fast", "efficient", "secure", "easy", "user-friendly", "as soon as possible",
    "normal", "standard", "adequate", "immediately", "support", "sufficient",
    "quick", "robust", "flexible", "improve", "optimize", "minimal", "high performance"
]

def load_srs_docx(filepath):
    doc = Document(filepath)
    full_text = [para.text for para in doc.paragraphs if para.text.strip()]
    combined_text = " ".join(full_text)
    return re.split(r'(?<=[.!?]) +', combined_text)

def detect_ambiguity(sentences, filename):
    results = []
    for sentence in sentences:
        found = [word for word in ambiguous_terms if word.lower() in sentence.lower()]
        results.append({
            "File": filename,
            "Sentence": sentence.strip(),
            "Ambiguous Terms Detected": ", ".join(found) if found else "None"
        })
    return results

def save_results(df, df_summary, output_filename="ambiguity_results.xlsx"):
    output_path = os.path.join(os.path.dirname(__file__), output_filename)
    with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
        df.to_excel(writer, sheet_name="All Sentences", index=False)
        df_summary.to_excel(writer, sheet_name="Timing Summary", index=False)
    print(f"✅ Full report saved to: {output_path}")

def main():
    base_dir = os.path.dirname(__file__)
    folder_path = os.path.join(base_dir, "SRS Docs")
    all_results = []
    timing_data = []
    total_start = time.time()

    for filename in os.listdir(folder_path):
        if filename.endswith(".docx"):
            filepath = os.path.join(folder_path, filename)
            start = time.time()
            sentences = load_srs_docx(filepath)
            file_results = detect_ambiguity(sentences, filename)
            all_results.extend(file_results)
            elapsed = round(time.time() - start, 2)
            ambiguous_count = sum(1 for r in file_results if r["Ambiguous Terms Detected"] != "None")
            timing_data.append({
                "File": filename,
                "Ambiguous Sentences": ambiguous_count,
                "Time Taken (s)": elapsed
            })

    total_time = round(time.time() - total_start, 2)
    total_ambiguous = sum(row["Ambiguous Sentences"] for row in timing_data)
    timing_data.append({
        "File": "TOTAL",
        "Ambiguous Sentences": total_ambiguous,
        "Time Taken (s)": total_time
    })

    df = pd.DataFrame(all_results)
    df_timing = pd.DataFrame(timing_data)
    save_results(df, df_timing)

if __name__ == "__main__":
    main()
