from django.shortcuts import render
from django.http import HttpResponse
from django.views.decorators.http import require_GET, require_POST, require_http_methods
from pathlib import Path
import tempfile
import subprocess
import shutil
from .engine import getChat, predict_image, UNKNOWN, contextual_chat

plants = ['Apple___Apple_scab', 'Apple___Black_rot', 'Apple___Cedar_apple_rust', 'Apple___healthy', 'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot',
          'Corn_(maize)___Common_rust_', 'Corn_(maize)___healthy', 'Corn_(maize)___Northern_Leaf_Blight', 'Grape___Black_rot', 'Grape___Esca_(Black_Measles)',
          'Grape___healthy', 'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)', 'Potato___Early_blight', 'Potato___healthy', 'Potato___Late_blight',
          'Tomato___Bacterial_spot', 'Tomato___Early_blight', 'Tomato___healthy', 'Tomato___Late_blight', 'Tomato___Leaf_Mold', 'Tomato___Septoria_leaf_spot',
          'Tomato___Spider_mites Two-spotted_spider_mite', 'Tomato___Target_Spot', 'Tomato___Tomato_mosaic_virus', 'Tomato___Tomato_Yellow_Leaf_Curl_Virus']


@require_GET
def index(request): return render(request, 'Chat.html')
@require_GET
def Upload(request): return render(request, 'Upload.html')
@require_GET
def Record(request): return render(request, 'Record.html')
def reply(request, text):
    context = dict(request.session.get('chat_context', {}))
    answer = contextual_chat(text, context)
    request.session['chat_context'] = context
    return answer

@require_POST
def ChatData(request):
    text = request.POST.get('mytext', '').strip()
    if len(text) > 1000:
        return HttpResponse('Question is too long.', status=400)
    return HttpResponse(reply(request, text), content_type='text/plain')

@require_POST
def reset(request):
    request.session.pop('chat_context', None)
    return HttpResponse('Conversation cleared.')
@require_POST
def UploadAction(request):
    upload = request.FILES.get('t1')
    if not upload or upload.size > 10*1024*1024:
        return render(request,'Upload.html',{'data':'Choose an image under 10 MB.'},status=400)
    try:
        i, confidence = predict_image(upload.read())
    except ValueError as e:
        return render(request,'Upload.html',{'data':str(e)},status=400)
    except Exception:
        return render(request,'Upload.html',{'data':'Image prediction unavailable. Check server dependencies.'},status=503)
    label = plants[i]
    return render(request,'Chat.html',{'data':f'Crop disease predicted as {label} (model score {confidence:.1%}). Condition information: {getChat(label)}. Verify with an agricultural expert.'})
@require_POST
def record(request):
    import speech_recognition as sr
    upload = request.FILES.get('data')
    if not upload or upload.size > 10*1024*1024:
        return HttpResponse('Choose audio under 10 MB.',status=400)
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        return HttpResponse('FFmpeg is not installed or not on PATH.',status=503)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp)/'audio', Path(tmp)/'audio.wav'
            src.write_bytes(upload.read())
            subprocess.run([ffmpeg,'-y','-i',str(src),'-ac','1','-ar','16000',str(dst)],check=True,capture_output=True,timeout=30)
            recognizer = sr.Recognizer()
            with sr.AudioFile(str(dst)) as source:
                audio = recognizer.record(source)
            recognizer.operation_timeout = 15
            text = recognizer.recognize_google(audio)
    except (sr.UnknownValueError,sr.RequestError,subprocess.SubprocessError,ValueError):
        return HttpResponse('Unable to transcribe audio. Check recording and internet connection.',status=400)
    return HttpResponse(f'You: {text}\nChatbot: {reply(request, text)}\n',content_type='text/plain')
