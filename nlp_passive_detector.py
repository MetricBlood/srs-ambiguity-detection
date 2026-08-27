import os
import re
import time
import pandas as pd
import spacy
from docx import Document

# Load spaCy model
nlp = spacy.load("en_core_web_sm")

# Folder containing your SRS .docx files
srs_folder = "SRS Docs"
srs_files = [f for f in os.listdir(srs_folder) if f.endswith(".docx")]

# Detect passive voice
def is_passive(sent):
    doc = nlp(sent)
    for token in doc:
        if token.dep_ == "auxpass":
            return True
    return False

# Extract text from Word doc
def extract_sentences(filepath):
    doc = Document(filepath)
    full_text = [para.text for para in doc.paragraphs if para.text.strip()]
    combined_text = " ".join(full_text)
    sentences = re.split(r'(?<=[.!?]) +', combined_text)
    return sentences

# Process files and track time
results = []
timing = []
total_start = time.time()

for file in srs_files:
    full_path = os.path.join(srs_folder, file)
    start = time.time()
    sentences = extract_sentences(full_path)
    count = 0
    for sent in sentences:
        if is_passive(sent):
            results.append({
                "File": file,
                "Sentence": sent.strip(),
                "Ambiguity Type": "Passive Voice"
            })
            count += 1
    elapsed = round(time.time() - start, 2)
    timing.append({"File": file, "Passive Sentences": count, "Time Taken (s)": elapsed})

# Add total row
total_time = round(time.time() - total_start, 2)
total_sentences = sum(t["Passive Sentences"] for t in timing)
timing.append({"File": "TOTAL", "Passive Sentences": total_sentences, "Time Taken (s)": total_time})

# Create dataframes
df_results = pd.DataFrame(results)
df_timing = pd.DataFrame(timing)

# Save to Excel
with pd.ExcelWriter("nlp_ambiguity_report.xlsx", engine="xlsxwriter") as writer:
    df_results.to_excel(writer, sheet_name="Passive Sentences", index=False)
    df_timing.to_excel(writer, sheet_name="Timing Summary", index=False)

print("✅ Report saved as 'nlp_ambiguity_report.xlsx'")
