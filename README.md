# 🌱 Agriculture Assistant Chatbot

## Project Overview

Agriculture Assistant Chatbot is an AI-based web application
designed to provide agricultural information and assist with
plant disease identification.

The application combines intelligent chatbot functionality
with a Convolutional Neural Network (CNN) to provide
agricultural guidance and leaf image classification.

## Features

- Intelligent agricultural chatbot
- Intent detection and dataset-based information retrieval
- Context-aware conversations
- Crop-specific agricultural guidance
- Soil, rainfall and irrigation information
- CNN-based plant disease prediction
- Leaf image analysis with prediction confidence
- Voice interaction interface
- Responsive web design
- Conversation reset functionality

## Technologies Used

| Category | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Backend | Django |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Machine Learning | TensorFlow, Keras |
| Deep Learning | CNN |
| Version Control | Git, GitHub |
| Development Environment | VS Code |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Web Interface]
    B --> C[Django Backend]
    C --> D[Chatbot Engine]
    C --> E[CNN Prediction Engine]
    D --> F[ Agricultural Dataset ]
    E --> G[Trained CNN Model]
    F --> H[Response]
    G --> H
    H --> B
```

## Project Structure

```text
Agriculture-Assistant-Chatbot/
├── ChatBotApp/
├── Chatbot/
├── Messages/
│   ├── chatbot.csv
│   └── diseases.txt
├── model/
│   ├── model.json
│   └── model_weights.h5
├── testImages/
├── .gitignore
├── manage.py
├── requirements.txt
├── SETUP.md
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/harsha0738/Agriculture-Assistant-Chatbot.git
cd Agriculture-Assistant-Chatbot
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure Django secret key

```powershell
$env:DJANGO_SECRET_KEY = python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 6. Apply database migrations

```powershell
python manage.py migrate
```

### 7. Run the application

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Testing

- Five automated Django tests passed during local testing.
- Ten sample leaf images were tested.
- Conversation context and reset functionality were tested.
- Mobile chat layout was verified.
- Empty message validation was verified.

## Limitations

- Agricultural responses depend on the available dataset.
- CNN predictions are limited to supported disease classes.
- Prediction confidence does not represent overall model accuracy.
- Voice functionality and invalid file upload testing are pending.
- Disease predictions should not replace professional agricultural advice.

## Future Enhancements

- Multilingual agricultural assistance
- Real-time weather integration
- Expanded crop and disease datasets
- Improved voice interaction
- Location-based crop recommendations
- Cloud deployment

## Project Objective

To demonstrate the practical application of artificial
intelligence, deep learning and full-stack web development
in the agricultural domain.
