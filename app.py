from flask import Flask, request, jsonify
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import pickle
from utils.preprocess import clean_text
from flask import render_template, send_from_directory



import imaplib, email
from email.header import decode_header
from flask import Flask, request, jsonify
import re

app = Flask(__name__)

def clean_text(text):
    """Remove special characters and whitespace"""
    return re.sub(r'\s+', ' ', text.strip()) if text else ""

import imaplib
import email
from email.header import decode_header
import re

def clean_text(text):
    return re.sub(r'\s+', ' ', text or '').strip()

# def fetch_recent_emails(user, password, n=50):
#     try:
#         imap = imaplib.IMAP4_SSL("imap.gmail.com")
#         imap.login(user, password)
#         imap.select("inbox")

#         # ✅ Fetch message UIDs for latest n emails
#         status, data = imap.uid('search', None, "ALL")
#         mail_uids = data[0].split()
#         latest_uids = mail_uids[-n:] if len(mail_uids) > n else mail_uids

#         emails = []

#         for uid in reversed(latest_uids):
#             # ✅ Fetch Gmail-specific thread and message IDs
#             result, msg_data = imap.uid('fetch', uid, '(X-GM-THRID X-GM-MSGID BODY.PEEK[])')

#             raw_email = None
#             thread_id = None
#             msg_id_gmail = None

#             for part in msg_data:
#                 if isinstance(part, tuple):
#                     header_bytes = part[0]
#                     raw_email = part[1]

#                     # Extract Gmail IDs
#                     thrid_match = re.search(rb'X-GM-THRID (\d+)', header_bytes)
#                     msgid_match = re.search(rb'X-GM-MSGID (\d+)', header_bytes)
#                     if thrid_match:
#                         thread_id = thrid_match.group(1).decode()
#                     if msgid_match:
#                         msg_id_gmail = msgid_match.group(1).decode()

#             if not raw_email:
#                 continue

#             msg = email.message_from_bytes(raw_email)

#             # Decode subject safely
#             subject, encoding = decode_header(msg.get("Subject"))[0]
#             if isinstance(subject, bytes):
#                 subject = subject.decode(encoding or "utf-8", errors="ignore")

#             from_ = msg.get("From", "")
#             date_ = msg.get("Date", "")
#             message_id = msg.get("Message-ID", "").strip("<>") or f"msg_{uid.decode()}"

#             # ✅ Extract plain text body
#             body = ""
#             if msg.is_multipart():
#                 for part in msg.walk():
#                     if part.get_content_type() == "text/plain" and not part.get("Content-Disposition"):
#                         try:
#                             body += part.get_payload(decode=True).decode(errors="ignore")
#                         except:
#                             continue
#             else:
#                 try:
#                     body = msg.get_payload(decode=True).decode(errors="ignore")
#                 except:
#                     body = ""

#             emails.append({
#                 "thread_id": thread_id or f"local_thread_{uid.decode()}",
#                 "message_id": msg_id_gmail or message_id,
#                 "from": clean_text(from_),
#                 "subject": clean_text(subject),
#                 "body": clean_text(body),
#                 "date": clean_text(date_)
#             })

#         imap.close()
#         imap.logout()
#         return emails

#     except imaplib.IMAP4.error as e:
#         raise Exception(f"Login failed: {e}")
#     except Exception as e:
#         raise Exception(f"Error fetching emails: {e}")

@app.route('/fetch_emails', methods=['POST'])
def fetch_emails():
    import imaplib, email, pandas as pd, json, os, re
    from email.header import decode_header

    def clean_text(text):
        return re.sub(r'\s+', ' ', text or '').strip()

    try:
        data = request.get_json()
        email_user = data.get("email")
        email_pass = data.get("password")

        if not email_user or not email_pass:
            return jsonify({"error": "Email and password required"}), 400

        # ✅ Connect to Gmail IMAP
        imap_server = "imap.gmail.com"
        mail = imaplib.IMAP4_SSL(imap_server)
        mail.login(email_user, email_pass)
        mail.select("inbox")

        # ✅ Fetch recent 50 emails using Gmail-specific extensions
        _, data_ids = mail.uid('search', None, "ALL")
        email_uids = data_ids[0].split()[-50:]

        emails = []

        for uid in reversed(email_uids):
            _, msg_data = mail.uid('fetch', uid, '(X-GM-THRID X-GM-MSGID BODY.PEEK[])')

            raw_email = None
            thread_id = None
            msg_id_gmail = None

            for part in msg_data:
                if isinstance(part, tuple):
                    header_bytes = part[0]
                    raw_email = part[1]
                    thrid_match = re.search(rb'X-GM-THRID (\d+)', header_bytes)
                    msgid_match = re.search(rb'X-GM-MSGID (\d+)', header_bytes)
                    if thrid_match:
                        thread_id = thrid_match.group(1).decode()
                    if msgid_match:
                        msg_id_gmail = msgid_match.group(1).decode()

            if not raw_email:
                continue

            msg = email.message_from_bytes(raw_email)

            # ✅ Decode subject safely
            subject, encoding = decode_header(msg.get("Subject"))[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding or "utf-8", errors="ignore")

            from_ = msg.get("From", "")
            date_ = msg.get("Date", "")
            message_id = msg.get("Message-ID", "").strip("<>") or f"msg_{uid.decode()}"

            # ✅ Extract plain text body
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain" and not part.get("Content-Disposition"):
                        try:
                            body += part.get_payload(decode=True).decode(errors="ignore")
                        except:
                            continue
            else:
                try:
                    body = msg.get_payload(decode=True).decode(errors="ignore")
                except:
                    body = ""

            emails.append({
                "thread_id": thread_id or f"local_thread_{uid.decode()}",
                "message_id": msg_id_gmail or message_id,
                "from": clean_text(from_),
                "subject": clean_text(subject),
                "body": clean_text(body),
                "date": clean_text(date_)
            })

        mail.close()
        mail.logout()

        # ✅ Save to JSON and CSV
        os.makedirs("model", exist_ok=True)
        json_path = "model/fetched_emails.json"
        csv_path = "model/fetched_emails.csv"

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(emails, f, ensure_ascii=False, indent=2)

        pd.DataFrame(emails).to_csv(csv_path, index=False)

        return jsonify({
            "message": "✅ Emails fetched successfully with thread IDs!",
            "total_emails": len(emails),
            "json_file": json_path,
            "csv_file": csv_path
        })

    except imaplib.IMAP4.error as e:
        return jsonify({"error": f"Login failed: {str(e)}"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500

from flask import request, jsonify

@app.route('/login_fetch_and_process', methods=['POST'])
def login_fetch_and_process():
    import os, json, pandas as pd

    try:
        # -------------------------------
        # STEP 1️⃣: Get Email Credentials
        # -------------------------------
        data = request.get_json()
        email_user = data.get("email")
        email_pass = data.get("password")

        if not email_user or not email_pass:
            return jsonify({"error": "Email and password required"}), 400

        # -------------------------------
        # STEP 2️⃣: Fetch Emails (CSV + JSON)
        # -------------------------------
        fetch_response = fetch_emails()
        if isinstance(fetch_response, tuple):
            fetch_response = fetch_response[0]
        fetch_json = fetch_response.get_json()

        csv_file = fetch_json.get("csv_file")
        json_file = fetch_json.get("json_file")

        if not csv_file or not json_file:
            return jsonify({"error": "Fetch emails did not produce both CSV and JSON files"}), 500

        # -------------------------------
        # STEP 3️⃣: Return only fetched results
        # -------------------------------
        return jsonify({
            "message": "✅ Emails fetched successfully!",
            "fetch_results": {
                "csv_file": csv_file,
                "json_file": json_file,
                "total_emails": fetch_json.get("total_emails", "unknown")
            }
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500



import re
import spacy
from textblob import TextBlob
import numpy as np

# Load spaCy English model once
nlp = spacy.load("en_core_web_sm")

import joblib  # add this if not already imported

# Load importance model for use (only if already trained)
try:
    importance_model = joblib.load("importance_model.pkl")
    importance_vectorizer = joblib.load("importance_vectorizer.pkl")
except:
    importance_model = None
    importance_vectorizer = None

def preprocess_text(text):
    # 1️⃣ Lowercase
    text = text.lower()
    
    # 2️⃣ Remove URLs, HTML, special characters
    text = re.sub(r"http\S+|www\S+|<.*?>|[^a-zA-Z\s]", " ", text)
    
    # 3️⃣ Tokenize and lemmatize using spaCy
    doc = nlp(text)
    tokens = [token.lemma_ for token in doc if not token.is_stop]
    
    # 4️⃣ Join cleaned tokens
    cleaned_text = " ".join(tokens)
    
    # 5️⃣ Sentiment analysis using TextBlob
    sentiment = TextBlob(text).sentiment.polarity  # -1 = neg, +1 = pos
    
    return cleaned_text, sentiment


import re
from datetime import datetime, timedelta

def rule_score_and_reasons(text, sender=None):
    """
    Return (rule_score: 0–1 float, reasons: list[str], parsed_date: datetime|None, time_str: str|None)
    """
    t = text.lower()
    reasons = []
    score = 0.0

    # --- Keyword groups (weights) ---
    urgency_words = ["urgent", "asap", "immediately", "critical", "now", "action required"]
    deadline_words = ["deadline", "due", "submit", "by", "end of day", "eod", "today", "tomorrow"]
    meeting_words = ["meeting", "call", "zoom", "conference", "invite", "schedule"]
    action_verbs = ["please", "review", "prepare", "finalize", "confirm", "complete", "send", "submit"]

    # --- Keyword checks ---
    if any(w in t for w in urgency_words):
        score += 0.35
        reasons.append("contains urgency keywords")

    if any(w in t for w in deadline_words):
        score += 0.30
        reasons.append("mentions deadline/date words")

    if any(w in t for w in meeting_words):
        score += 0.20
        reasons.append("mentions meeting/call")

    if any(w in t for w in action_verbs):
        score += 0.10
        reasons.append("contains action verbs")

    # --- Sender heuristic ---
    if sender and ("boss@domain.com" in sender or "manager" in sender.lower()):
        score += 0.15
        reasons.append("from important sender")

    # --- Simple date/time detection (no dateparser) ---
    parsed_date = None
    time_str = None

    # Detect time like 5 PM, 17:00, etc.
    m_time = re.search(r'\b(\d{1,2}(:\d{2})?\s?(am|pm)?)\b', text, re.I)
    if m_time:
        time_str = m_time.group(0)
        reasons.append("mentions specific time")
        score += 0.1

    # Detect keywords for near-future references
    if "today" in t:
        parsed_date = datetime.now()
        reasons.append("mentions today")
        score += 0.15
    elif "tomorrow" in t:
        parsed_date = datetime.now() + timedelta(days=1)
        reasons.append("mentions tomorrow")
        score += 0.1
    elif re.search(r"(monday|tuesday|wednesday|thursday|friday|saturday|sunday)", t):
        parsed_date = datetime.now() + timedelta(days=3)  # approx upcoming weekday
        reasons.append("mentions specific weekday")
        score += 0.1

    # --- Cap score ---
    score = min(score, 1.0)
    return score, reasons, parsed_date, time_str


# @app.route('/')
# def home():
#     return "🚀 Email Classifier Backend is running!"
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from scipy.sparse import hstack

@app.route('/train', methods=['POST'])
def train_model():
    try:
        file = request.files.get('file')
        if not file:
            return jsonify({"error": "No file uploaded. Please upload a CSV file."}), 400

        df = pd.read_csv(file)
        df.columns = [c.strip() for c in df.columns]

        cleaned_texts, sentiments = [], []
        for _, row in df.iterrows():
            text = str(row['Subject']) + " " + str(row['Body'])
            clean_text, sentiment = preprocess_text(text)
            cleaned_texts.append(clean_text)
            sentiments.append(sentiment)

        df['CleanedText'] = cleaned_texts
        df['Sentiment'] = sentiments

        X_text = df['CleanedText']
        X_sentiment = df['Sentiment']
        y = df['Label']

        vectorizer = TfidfVectorizer()
        X_text_vec = vectorizer.fit_transform(X_text)

        from scipy.sparse import hstack
        X_final = hstack([X_text_vec, np.array(X_sentiment).reshape(-1, 1)])

        X_train, X_test, y_train, y_test = train_test_split(X_final, y, test_size=0.3, random_state=42)

        model = LogisticRegression(max_iter=1000)
        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)

        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        cm = confusion_matrix(y_test, y_pred).tolist()

        import os, pickle
        os.makedirs("model", exist_ok=True)
        with open("model/trained_model.pkl", "wb") as f:
            pickle.dump(model, f)

        # ✅ Save num_features along with vectorizer
        with open("model/metadata.pkl", "wb") as f:
            pickle.dump({
                "vectorizer": vectorizer,
                "num_features": X_text_vec.shape[1]  # ← Save this
            }, f)

        return jsonify({
            "message": "✅ Model trained successfully with evaluation!",
            "accuracy": round(accuracy, 3),
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1_score": round(f1, 3),
            "confusion_matrix": cm
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500




@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Load model + metadata
        with open("model/trained_model.pkl", "rb") as f:
            model = pickle.load(f)
        with open("model/metadata.pkl", "rb") as f:
            metadata = pickle.load(f)
        
        vectorizer = metadata["vectorizer"]
        expected_features = metadata["num_features"]

        # Get input
        data = request.get_json()
        subject = data.get("subject", "")
        body = data.get("body", "")
        text = subject + " " + body

        # Preprocess and vectorize
        clean_text, sentiment = preprocess_text(text)
        X_text = vectorizer.transform([clean_text])

        from scipy.sparse import hstack, csr_matrix
        X_final = hstack([X_text, np.array([sentiment]).reshape(-1, 1)])

        # --- Adjust shape to match model expectation ---
        if X_final.shape[1] < expected_features + 1:
            # pad with zeros
            padding = csr_matrix((1, expected_features + 1 - X_final.shape[1]))
            X_final = hstack([X_final, padding])
        elif X_final.shape[1] > expected_features + 1:
            # trim extra features
            X_final = X_final[:, :expected_features + 1]

        # Predict
        prediction = model.predict(X_final)[0]
        return jsonify({"prediction": prediction, "sentiment": sentiment})

    except Exception as e:
        return jsonify({"error": str(e)})

@app.route('/label_dataset', methods=['POST'])
def label_dataset():
    try:
        # Load trained model and vectorizer
        with open("model/trained_model.pkl", "rb") as f:
            model = pickle.load(f)
        with open("model/vectorizer.pkl", "rb") as f:
            vectorizer = pickle.load(f)

        # Get uploaded file
        file = request.files['file']
        df = pd.read_csv(file)

        # Clean column names
        df.columns = [c.strip() for c in df.columns]

        # Ensure required columns exist
        if not {'Subject', 'Body'}.issubset(df.columns):
            return jsonify({"error": "CSV must contain 'Subject' and 'Body' columns."})

        # Process each email
        predictions = []
        sentiments = []

        for _, row in df.iterrows():
            text = str(row['Subject']) + " " + str(row['Body'])
            clean_text, sentiment = preprocess_text(text)

            X_text = vectorizer.transform([clean_text])
            from scipy.sparse import hstack
            X_final = hstack([X_text, np.array([sentiment]).reshape(-1, 1)])

            pred = model.predict(X_final)[0]
            predictions.append(pred)
            sentiments.append(sentiment)

        # Add results to DataFrame
        df['Predicted_Label'] = predictions
        df['Sentiment'] = sentiments

        # Save labeled dataset
        output_path = "model/labeled_emails.csv"
        df.to_csv(output_path, index=False)

        return jsonify({
            "message": "✅ Dataset labeled successfully!",
            "output_file": output_path,
            "total_records": len(df)
        })

    except Exception as e:
        return jsonify({"error": str(e)})



@app.route('/label_from_path', methods=['POST'])
def label_from_path():
    try:
        import os
        import pandas as pd
        import numpy as np
        from scipy.sparse import hstack
        import pickle
        import json

        print("✅ /label_from_path endpoint hit")

        # Default folder
        data = request.get_json() or {}
        folder_path = data.get("folder_path", "model/fetched_emails")

        if not os.path.exists(folder_path):
            return jsonify({"error": f"Folder not found: {folder_path}"}), 400

        # Load model + vectorizer
        with open("model/trained_model.pkl", "rb") as f:
            model = pickle.load(f)
        with open("model/metadata.pkl", "rb") as f:
            metadata = pickle.load(f)

        vectorizer = metadata["vectorizer"]
        labeled_files = []
        total_records = 0

        print(f"📂 Scanning folder: {folder_path}")

        for filename in os.listdir(folder_path):
            if not (filename.endswith(".csv") or filename.endswith(".json")):
                continue

            file_path = os.path.join(folder_path, filename)
            print(f"🔍 Found {file_path}")

            # --- STEP 1: Load or convert to DataFrame ---
            if filename.endswith(".csv"):
                df = pd.read_csv(file_path)
            elif filename.endswith(".json"):
                with open(file_path, "r", encoding="utf-8") as f:
                    data_json = json.load(f)
                df = pd.DataFrame(data_json)

                # If JSON lacks 'subject'/'body', skip
                if not ("subject" in df.columns or "Subject" in df.columns):
                    print(f"⚠️ Skipped {filename} (invalid structure)")
                    continue

                # Save converted version for consistency
                csv_equiv = os.path.splitext(file_path)[0] + "_converted.csv"
                df.to_csv(csv_equiv, index=False)
                print(f"📄 Converted JSON -> {csv_equiv}")
                file_path = csv_equiv

            # --- STEP 2: Normalize columns ---
            df.columns = [c.strip().lower() for c in df.columns]
            if not ("subject" in df.columns and "body" in df.columns):
                print(f"⚠️ Skipped {filename}: Missing 'subject' or 'body'")
                continue

            # --- STEP 3: Preprocess ---
            cleaned_texts, sentiments = [], []
            for _, row in df.iterrows():
                text = str(row["subject"]) + " " + str(row["body"])
                clean_text, sentiment = preprocess_text(text)
                cleaned_texts.append(clean_text)
                sentiments.append(sentiment)

            # --- STEP 4: Vectorize + Predict ---
            X_text = vectorizer.transform(cleaned_texts)
            X_final = hstack([X_text, np.array(sentiments).reshape(-1, 1)])
            preds = model.predict(X_final)

            df["Predicted_Label"] = preds
            df["Sentiment"] = sentiments
            total_records += len(df)

            # --- STEP 5: Save output ---
            output_path = os.path.splitext(file_path)[0] + "_labeled.csv"
            df.to_csv(output_path, index=False)
            labeled_files.append(output_path)

            print(f"✅ Labeled file saved: {output_path}")

        if not labeled_files:
            return jsonify({"error": "No valid email files found."}), 400

        return jsonify({
            "message": "✅ All email datasets labeled successfully!",
            "labeled_files": labeled_files,
            "total_records": total_records
        })

    except Exception as e:
        print("❌ Error:", str(e))
        return jsonify({"error": str(e)}), 500


from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report
import pickle, os




@app.route('/classify_importance', methods=['POST'])
def classify_importance():
    import os, pandas as pd, joblib

    try:
        data = request.get_json()
        file_path = data.get('file_path')

        if not os.path.exists(file_path):
            return jsonify({"error": "File not found"}), 400

        # Load trained model and vectorizer
        model_imp = joblib.load("importance_model.pkl")
        vectorizer_imp = joblib.load("importance_vectorizer.pkl")

        # Read dataset
        df = pd.read_csv(file_path)
        if not {'Subject', 'Body'}.issubset(df.columns):
            return jsonify({"error": "CSV must contain Subject, Body, and Label columns"}), 400

        # Combine subject and body
        df["text"] = df["Subject"].fillna('') + " " + df["Body"].fillna('')

        # Predict importance
        X_vec = vectorizer_imp.transform(df["text"])
        df["Predicted_Importance"] = model_imp.predict(X_vec)

        # Save labeled file
        output_path = os.path.join(os.path.dirname(file_path), "emails_with_importance.csv")
        df.to_csv(output_path, index=False)

        return jsonify({
            "message": "✅ Emails classified by importance successfully!",
            "output_file": output_path,
            "total_records": len(df)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    

@app.route('/predict_importance', methods=['POST'])
def predict_importance():
    try:
        data = request.get_json()
        text = data.get("text", "")

        if not text:
            return jsonify({"error": "Missing 'text' field"}), 400

        # --- 1️⃣ Rule-based score ---
        rule_score, reasons, _, _ = rule_score_and_reasons(text)

        # --- 2️⃣ ML-based probability ---
        import joblib
        model_imp = joblib.load("importance_model.pkl")
        vectorizer_imp = joblib.load("importance_vectorizer.pkl")

        X_vec = vectorizer_imp.transform([text])
        ml_prob = model_imp.predict_proba(X_vec)[0][1]

        # --- 3️⃣ Combine (fusion logic) ---
        final_score = (rule_score + ml_prob) / 2
        label = "important" if final_score >= 0.5 else "not_important"

        return jsonify({
            "text": text,
            "rule_score": rule_score,
            "rule_reasons": reasons,
            "ml_probability": float(ml_prob),
            "final_score": final_score,
            "final_label": label
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    

@app.route('/classify_importance_batch', methods=['POST'])
def classify_importance_batch():
    import os, pandas as pd, joblib, numpy as np
    from datetime import datetime
    from scipy.sparse import csr_matrix

    try:
        data = request.get_json()
        file_path = data.get("file_path")

        if not file_path or not os.path.exists(file_path):
            return jsonify({"error": f"File not found: {file_path}"}), 400

        # Load model + vectorizer
        model_imp = joblib.load("importance_model.pkl")
        vectorizer_imp = joblib.load("importance_vectorizer.pkl")

        df = pd.read_csv(file_path)
        df.columns = [c.strip().lower() for c in df.columns]

        if not {"subject", "body"}.issubset(df.columns):
            return jsonify({"error": "CSV must contain 'subject' and 'body' columns"}), 400

        results = []
        for _, row in df.iterrows():
            text = str(row["subject"]) + " " + str(row["body"])
            rule_score, reasons, parsed_date, time_str = rule_score_and_reasons(text)

            # ML prediction
            X_vec = vectorizer_imp.transform([text])
            ml_prob = model_imp.predict_proba(X_vec)[0][1]

            final_score = (rule_score + ml_prob) / 2
            label = "important" if final_score >= 0.5 else "not_important"

            results.append({
                "rule_score": round(rule_score, 3),
                "ml_probability": round(float(ml_prob), 3),
                "final_score": round(final_score, 3),
                "final_label": label,
                "rule_reasons": ", ".join(set(reasons)),
                "parsed_date": parsed_date.strftime("%Y-%m-%d %H:%M:%S") if parsed_date else None,
                "time_str": time_str
            })



        result_df = pd.concat([df, pd.DataFrame(results)], axis=1)

        # Save new CSV
        output_path = os.path.splitext(file_path)[0] + "_final.csv"
        result_df.columns = [c.lower() for c in result_df.columns]
        result_df.to_csv(output_path, index=False)


        return jsonify({
            "message": "✅ Emails batch-classified by importance!",
            "output_file": output_path,
            "total_records": len(df)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

from datetime import datetime, timedelta
import pandas as pd


@app.route('/upcoming_events', methods=['GET'])
def upcoming_events():
    import os, pandas as pd
    from datetime import datetime, timedelta
    import dateparser
    from flask import jsonify

    csv_path = os.path.join("model", "fetched_emails_labeled_final.csv")

    if not os.path.exists(csv_path):
        return jsonify({"error": f"File not found: {csv_path}. Please run classify_importance_batch first."}), 400

    df = pd.read_csv(csv_path)
    df.columns = [c.strip().lower() for c in df.columns]

    # Combine subject + body into a single text field
    df['text'] = df.get('subject', '').fillna('') + ' ' + df.get('body', '').fillna('')

    # --- Step 1: Detect or extract date column ---
    if 'parsed_date' in df.columns:
        df['parsed_date'] = pd.to_datetime(df['parsed_date'], errors='coerce')
    else:
        df['parsed_date'] = None

    # --- Step 2: Fill missing dates from text using dateparser ---
    def extract_relative_date(text):
        if not isinstance(text, str):
            return None
        dt = dateparser.parse(text, settings={'PREFER_DATES_FROM': 'future'})
        return dt

    df['parsed_date'] = df['parsed_date'].fillna(df['text'].apply(extract_relative_date))

    # --- Step 3: Filter future events ---
    df = df.dropna(subset=['parsed_date'])
    now = datetime.now()
    df['days_remaining'] = (df['parsed_date'] - now).dt.days
    df = df[df['days_remaining'] >= 0]

    # --- Step 4: Sort & limit ---
    df = df.sort_values('parsed_date').head(100)

    events = []
    for _, row in df.iterrows():
        text_content = str(row.get('subject', '')).strip() or str(row.get('body', '')).strip()
        events.append({
            "datetime": row['parsed_date'].strftime('%Y-%m-%d %H:%M:%S'),
            "days_remaining": int(row['days_remaining']),
            "importance": str(row.get('importance', row.get('final_label', ''))),
            "text": text_content[:140]
        })

    return jsonify({
        "count": len(events),
        "file_used": csv_path,
        "events": events
    })




@app.route('/')
def dashboard():
    return render_template('dashboard.html')
@app.route('/get_classified', methods=['GET'])
def get_classified():
    import os, pandas as pd
    csv_path = r"C:\Users\GEETHANJALI\Downloads\emails_with_importance_final.csv"  # set your path
    if not os.path.exists(csv_path):
        return jsonify({"error": f"File not found: {csv_path}"}), 400
    df = pd.read_csv(csv_path)
    # normalize columns to lowercase
    df.columns = [c.strip().lower() for c in df.columns]
    # ensure text present
    if 'text' not in df.columns:
        if 'subject' in df.columns:
            df['text'] = df['subject'].fillna('') + ' ' + df.get('body','').fillna('')
        else:
            df['text'] = df.get('body','').fillna('')

    # return first 200 rows for UI
    out = df[['parsed_date','final_label','subject','text']].head(200).to_dict(orient='records')
    return jsonify({"rows": out})

if __name__ == "__main__":
    app.run(debug=True)
