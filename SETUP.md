# Windows setup (local development)
Use Python 3.11 or 3.12 (64-bit). In PowerShell inside this folder:

    py -3.11 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe manage.py migrate
    .\.venv\Scripts\python.exe manage.py runserver

Open http://127.0.0.1:8000/ . Voice requires FFmpeg on PATH, microphone permission and internet access to Google speech recognition (audio is sent to Google). Text and image inference work offline after installation. Original Keras architecture and weights retained, using Keras 3 with PyTorch backend. No model retraining. Predictions are not verified diagnoses. Local development only, not production-ready.

Validation: text queries rice, empty, unknown and inference on all ten supplied sample images passed in the available Python 3.13 environment. Django and SpeechRecognition could not be installed in that environment, so HTTP routes and voice are untested. Sample labels were not provided; model accuracy is not established.
