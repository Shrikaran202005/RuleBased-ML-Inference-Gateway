🔐 Model2 API with Rule-Based Syntax Validator
A secure ML inference system with backend–frontend integration and syntax validation

📌 Overview


This project implements a two-tier ML inference system consisting of:

Python Backend (app.py) → Performs model loading & prediction

Static Frontend (HTML/JS) → Simple UI served via local HTTP server

Rule-Based Syntax Validator → Ensures correct input structure before sending requests to the model

The syntax validator acts as a safety layer, rejecting malformed or incomplete input before processing. This prevents incorrect predictions and enforces clean data flow.

🏗 Features

✅ 1. Python Backend

Handles ML model loading

Receives API requests (JSON/XML)

Applies rule-based validation

Returns predictions in real time

✅ 2. Frontend (Local Web Interface)

Sends user input to backend

Displays prediction results

Lightweight and easy to use

✅ 3. Rule-Based Syntax Validation

Ensures correct request format

Rejects malformed or missing fields

Adds security and robustness

Prevents type errors and malformed JSON/XML

🧩 Architecture

           ┌─────────────────────────────┐
           │         Frontend UI         │
           │   (HTML / JS on Port 8000)  │
           └───────────────┬─────────────┘
                           │
                           ▼
              ┌──────────────────────────┐
              │   Backend API (Python)   │
              │       Port 5000          │
              ├─────────────┬────────────┤
              │             │             │
              ▼             ▼             ▼
     ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
     │ Syntax Rules │  │ ML Model    │  │ Prediction  │
     │ Checker      │  │ Loader      │  │ Generator   │
     └─────────────┘  └─────────────┘  └─────────────┘

📥 Installation

1️⃣ Clone the Repository
git clone https://github.com/Shrikaran202005/RuleBased-ML-Inference-Gateway.git
cd RuleBased-ML-Inference-Gateway

2️⃣ Create a Virtual Environment
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows

3️⃣ Install Dependencies
pip install -r requirements.txt

🚀 Running the Project
1️⃣ Start the Backend API
cd model2\backend
python app.py


Backend runs at:

👉 http://localhost:5000/

2️⃣ Start the Frontend
cd mode2\frontend
python -m http.server 8000


Frontend available at:

👉 http://localhost:8000/

📡 API Usage
Sample Valid JSON Request
{
  "message": "predict",
  "data": {
    "input": [1.2, 3.5, 4.1]
  }
}

Sample Response
{
  "status": "success",
  "prediction": "Class A"
}

❌ Invalid Requests (Blocked by Rule-Based Validator)

❌ Missing data field
❌ Wrong field types
❌ Undefined keys
❌ Incorrect JSON formatting

Example rejected payload:

{ "msg": 123 }


Response:

{
  "status": "error",
  "message": "Request does not match required syntax rules."
}

🔍 Rule-Based Syntax Validation

The validator ensures:

Required fields exist

Data types match expected rules

JSON/XML structure follows predefined grammar

No extra unexpected fields

Example Rules (JSON)
REQUEST → "message" ":" STRING "," "data" ":" OBJECT
OBJECT → "input" ":" ARRAY
ARRAY → "[" NUMBER ("," NUMBER)* "]"

🧪 Testing
pytest

🛠 Technologies Used
Component	Technology
Backend API	Python
Frontend	HTML, CSS, JS
Syntax Validation	Rule-based / CFG
Server	Python HTTP Server
Model	Machine Learning (custom model2)
📌 Future Enhancements

Add CFG parser

Add JWT authentication

Add database support

Add preprocessing pipeline

