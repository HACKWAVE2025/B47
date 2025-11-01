# Digital Memory Vault — Backend

The *Digital Memory Vault* backend is a Flask-based API that processes and analyzes emails or text data to identify *important events*, deadlines, and contextual reminders.  
It uses *Machine Learning + NLP (spaCy)* to extract and classify events, helping users retain essential information automatically.

---

##  Features

-  Train model using CSV dataset  
-  Detect important emails or messages  
-  Extract event datetime and remaining days  
-  API endpoint to fetch upcoming events  
-  JSON structured response for integration with frontend  

---

## ⚙ Project Structure

project_root/
│
├── app.py # Main Flask application
├── model_training.py # Script to train model with CSV data
├── requirements.txt # Dependencies list
├── sample_data.csv # Example training dataset
└── README.md # Documentation (you are here)

yaml
Copy code

---

## 🧩 Requirements

Python version: >=3.10

Install all dependencies using the requirements file:

```bash
pip install -r requirements.txt
Example requirements.txt (already included in project):

nginx
Copy code
flask
pandas
scikit-learn
spacy
numpy
🧠 Model Training
Train your model using your dataset before running the app.

bash
Copy code
python model_training.py
This will:

Load raw CSV data

Preprocess and vectorize text

Train a classification model

Save the trained model (e.g., model.pkl)

🔧 Running the Flask Backend
Start the backend server:

bash
Copy code
python app.py
Once running, the API will be available at:

cpp
Copy code
http://127.0.0.1:5000/
🧾 API Endpoints
1️⃣ /upcoming_events
Method: GET

Description:
Fetches upcoming important events detected by the model.

Example Response:

json
Copy code
{
  "count": 3,
  "events": [
    {
      "datetime": "2025-11-02 10:00:00",
      "days_remaining": 1,
      "importance": "important",
      "text": "Meeting Reminder: Quarterly Performance Review"
    }
  ]
}
🧰 Useful Commands
Initialize spaCy model (run once):

bash
Copy code
python -m spacy download en_core_web_sm
Run app with auto-reload (development mode):

bash
Copy code
flask run --debug
🧑‍💻 Future Integration
Frontend: React or Next.js UI for visualizing events and memory insights

Real-world email connection: Integrate Gmail/Outlook API to fetch real emails automatically

🛠 Troubleshooting
Error: No module named spacy
➡ Run:

bash
Copy code
pip install spacy
python -m spacy download en_core_web_sm
Error: Flask not found
➡ Run:

bash
Copy code
pip install flask
👨‍💻 Author
CodeZenith
Project: Digital Memory Vault — A Context-Aware Personal Knowledge Retention System
Hackathon Submission, 2025

📜 License
This project is open-source and available for educational and research use.

yaml
Copy code

---

Would you like me to include *frontend setup steps* (React + API integration) in the same README.md next?  
That way, you’ll have one unified full-stack guide.
