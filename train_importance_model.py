import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
import joblib

# Load your dataset (update filename if needed)
df = pd.read_csv("email_dataset_no_labels_labeled.csv")

# Combine subject + body
df["text"] = df["Subject"].fillna('') + " " + df["Body"].fillna('')

# Rule-based temporary labeling
def get_importance(text):
    urgency_words = ["urgent", "asap", "immediately", "important", "attention", "critical", "action required"]
    deadline_words = ["deadline", "due", "submit", "report", "final", "complete", "finish"]
    modal_words = ["must", "should", "need to", "required", "have to"]
    
    text_lower = str(text).lower()
    score = sum(word in text_lower for word in urgency_words + deadline_words + modal_words)
    return "important" if score > 0 else "not_important"

df["Importance"] = df["text"].apply(get_importance)

# Split and train
X_train, X_test, y_train, y_test = train_test_split(df["text"], df["Importance"], test_size=0.2, random_state=42)

vectorizer_imp = TfidfVectorizer(max_features=5000, stop_words='english')
X_train_vec = vectorizer_imp.fit_transform(X_train)
X_test_vec = vectorizer_imp.transform(X_test)

model_imp = LogisticRegression()
model_imp.fit(X_train_vec, y_train)

# Evaluate
y_pred = model_imp.predict(X_test_vec)
print(classification_report(y_test, y_pred))

# Save model
joblib.dump(model_imp, "importance_model.pkl")
joblib.dump(vectorizer_imp, "importance_vectorizer.pkl")
print("✅ Importance model and vectorizer saved successfully!")

# ---- NEW CODE: Save important emails to CSV ----
important_emails = df[df["Importance"] == "important"]
important_emails.to_csv("important.csv", index=False)
print(f"📁 Saved {len(important_emails)} important emails to 'important.csv'")
