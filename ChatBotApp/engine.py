import os
import re
from pathlib import Path
from functools import lru_cache
import cv2
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE = Path(__file__).resolve().parents[1]
UNKNOWN = "I don't have enough information in my dataset to answer that question."

def normalize(text):
    return ' '.join(re.findall(r'[a-z0-9]+', str(text).lower()))

def contains(text, phrase):
    return bool(re.search(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', text))

INTENTS = {
    'seed_name': ('variety', 'varieties', 'seed name', 'seed variety', 'cultivar'),
    'rainfall': ('rainfall', 'rain', 'precipitation'),
    'soil': ('soil', 'soil type'),
    'irrigation': ('irrigation', 'water', 'watering'),
    'sowing_time': ('sowing', 'sow', 'planting', 'planting season', 'when to plant'),
    'maturity_time': ('maturity', 'mature', 'duration', 'days to harvest', 'how long', 'harvest time'),
    'seed_rate': ('seed rate', 'seed requirement', 'seed quantity', 'how much seed', 'seeds per hectare'),
    'avg_yeild': ('yield', 'production', 'productivity'),
    'fertilizer': ('fertilizer', 'fertiliser', 'nutrients', 'manure'),
    'pesticide': ('pesticide', 'insecticide', 'pest control'),
    'location': ('location', 'region', 'zone', 'where to grow', 'where can'),
    'special_feature': ('features', 'feature', 'resistance', 'tolerance', 'special', 'characteristics'),
}
ALIASES = {'paddy':'rice', 'corn':'maize', 'soybean':'soyabean', 'soybeans':'soyabean', 'chilli':'chillies', 'chili':'chillies', 'arecanut':'arecanuts', 'pulse':'pulses', 'sorghum':'jowar', 'finger millet':'ragi'}

@lru_cache(maxsize=1)
def corpus():
    crops = pd.read_csv(BASE/'Messages/chatbot.csv', encoding='iso-8859-1', dtype=str).fillna('')
    diseases = pd.read_csv(BASE/'Messages/diseases.txt', encoding='iso-8859-1', header=None).fillna('').values
    labels = [normalize(r[0]) for r in diseases]
    v = TfidfVectorizer(ngram_range=(1,2))
    return crops, diseases, labels, v, v.fit_transform(labels)

# General educational descriptions, separate from the original remedy dataset.
DISEASES = [
 ('apple','cedar apple rust',('cedar rust',),'A fungal disease that can cause orange spots on leaves.'),
 ('apple','black rot',(),'A fungal disease associated with fruit rot and leaf spots.'),
 ('apple','apple scab',('scab',),'A fungal disease that can cause dark, olive-colored lesions.'),
 ('maize','northern leaf blight',('northern corn leaf blight',),'A fungal disease associated with elongated gray-green or tan leaf lesions.'),
 ('maize','common rust',(),'A fungal disease that can cause reddish-brown pustules.'),
 ('maize','gray leaf spot',('cercospora leaf spot','grey leaf spot'),'A fungal disease associated with rectangular leaf lesions.'),
 ('tomato','bacterial spot',(),'A bacterial disease that can cause small dark spots on leaves and fruit.'),
 ('tomato','early blight',(),'A fungal disease often associated with concentric rings in leaf spots.'),
 ('tomato','late blight',(),'A disease caused by an oomycete that can produce water-soaked dark lesions.'),
 ('tomato','leaf mold',('leaf mould',),'A fungal disease associated with yellow patches and mold on leaf undersides.'),
 ('tomato','septoria leaf spot',('septoria',),'A fungal disease associated with small spots with pale centers.'),
 ('tomato','spider mites',('spider mite','two spotted spider mite'),'A pest infestation that can cause stippling and fine webbing.'),
 ('tomato','target spot',(),'A fungal disease that can cause brown leaf lesions.'),
 ('tomato','mosaic virus',('tomato mosaic virus',),'A viral disease associated with mottled leaves.'),
 ('tomato','yellow leaf curl virus',('leaf curl virus','tomato yellow leaf curl virus'),'A viral disease associated with yellowing and curled leaves.'),
 ('potato','early blight',(),'A fungal disease often associated with concentric rings in leaf spots.'),
 ('potato','late blight',(),'A disease caused by an oomycete that can produce dark leaf lesions.'),
 ('grape','black rot',(),'A fungal disease associated with leaf spots and shriveled fruit.'),
 ('grape','esca',('black measles',),'A grapevine disease complex associated with leaf discoloration and wood decay.'),
 ('grape','leaf blight',('isariopsis leaf spot',),'A fungal disease associated with discolored leaf spots.'),
]

def match_disease(q, diseases):
    q = re.sub(r'\bcorn\b', 'maize', q)
    q = re.sub(r'\b(tomatoes|potatoes|apples|grapes)\b', lambda m: {'tomatoes':'tomato','potatoes':'potato','apples':'apple','grapes':'grape'}[m.group()], q)
    crops = {c for c, *_ in DISEASES if contains(q,c)}
    if contains(q,'healthy') and crops and (q.endswith('healthy') or q.startswith('healthy')):
        return 'A healthy leaf is a supported model category. A prediction is not a definitive diagnosis.'
    if any(contains(q,w) for w in ('which plant diseases','what diseases','list diseases','diseases can you detect','diseases can you identify')):
        return 'Supported model categories (20 disease or pest classes and 5 healthy classes): ' + ' | '.join(c.capitalize()+': '+', '.join(n for crop,n,*_ in DISEASES if crop==c) for c in sorted({r[0] for r in DISEASES}))
    matches = [r for r in DISEASES if any(contains(q,n) for n in (r[1],)+r[2]) and (not crops or r[0] in crops)]
    if len(matches)>1:
        return 'Please specify one disease and crop: '+ '; '.join(c+' '+n for c,n,*_ in matches)+'.'
    if matches:
        c,n,_,description = matches[0]
        return c.capitalize()+' - '+n.title()+': '+description+' (General background information.) Symptoms can overlap; consult an agricultural expert for diagnosis and treatment.'
    if any(contains(q,w) for w in ('disease','diseases','symptoms','yellow','yellowing','spots','wilting','blight','rot','rust','virus','mold','mites')):
        if crops and not any(contains(q,w) for w in ('yellow','yellowing','spots','wilting','symptoms','blight','rot','rust','virus','mold','mites')):
            return 'Supported conditions for '+', '.join(sorted(crops))+': '+', '.join(n for c,n,*_ in DISEASES if c in crops)+'. Ask about a specific condition or upload a leaf image.'
        return 'I cannot identify a disease from this description alone. Please specify the crop and symptoms or upload a leaf image. Consult an agricultural expert to confirm the diagnosis.'
    return None

def getChat(query):
    q = normalize(query)
    if not q:
        return 'Please enter an agricultural question.'
    if q in {'hi','hello','hey','good morning','good afternoon','good evening','hi there','hello there','namaste'}:
        return 'Hello! Welcome to AgricultureChatbot. Ask me about crops, soil, rainfall, irrigation or plant diseases.'
    if q in {'thanks','thank you','thank you very much','thanks a lot'}:
        return "You're welcome!"
    if q in {'bye','goodbye','see you'}:
        return 'Goodbye! Have a great day.'
    if q in {'what is agriculture assistant chatbot','what is agriculturechatbot','what is agriculture chatbot','who are you','what can you do','help'}:
        return 'I am AgricultureChatbot, a dataset-based agricultural assistant. I provide crop information and help identify plant diseases using uploaded images.'
    crops, diseases, labels, v, matrix = corpus()
    disease_answer = match_disease(q, diseases)
    if disease_answer is not None:
        return disease_answer
    if q in {'what are the different types of irrigation','types of irrigation','what are the types of irrigation'}:
        return 'Common irrigation methods include surface, drip, sprinkler and subsurface irrigation. (General background information.)'
    for alias, canonical in ALIASES.items():
        q = re.sub(r'(?<!\w)'+re.escape(alias)+r'(?!\w)', canonical, q)
    names = [n for n in crops.crop_name.unique() if contains(q,normalize(n))]
    if len(names)>1:
        return 'Please ask about one crop at a time: '+', '.join(names)+'.'
    if not names:
        return UNKNOWN + ' Available crops: '+', '.join(crops.crop_name.unique())+'.'
    name=names[0]
    rows=crops[crops.crop_name==name]
    varieties=[n for n in rows.seed_name.unique() if n and contains(q,normalize(n))]
    if varieties:
        rows=rows[rows.seed_name.isin(varieties)]
    fields=[f for f,words in INTENTS.items() if any(contains(q,w) for w in words)]
    if not fields:
        if q in {normalize(name), 'tell me about '+normalize(name), 'information about '+normalize(name)}:
            return 'Available information for '+name+': '+', '.join(f.replace('_',' ') for f in INTENTS)+'. Ask about a specific topic.'
        return UNKNOWN + ' Try asking about '+name+' soil, rainfall or yield.'
    output=[]
    for field in fields:
        if field=='pesticide':
            output.append('Pesticide: consult an agricultural expert for safe, locally approved recommendations.')
            continue
        if field=='fertilizer':
            output.append('Fertilizer: consult an agricultural expert for soil-test-based recommendations.')
            continue
        groups={}
        for _,row in rows.iterrows():
            value=' '.join(row[field].split())
            if value:
                groups.setdefault(value,[]).append(row.seed_name)
        title={'avg_yeild':'Average yield'}.get(field,field.replace('_',' ').capitalize())
        if not groups:
            output.append(title+': not available in the dataset.')
        else:
            output.append(title+' for '+name+': '+'; '.join(', '.join(seeds)+': '+value for value,seeds in groups.items()))
    return 'According to the project dataset, '+ ' | '.join(output)

@lru_cache(maxsize=1)
def classifier():
    os.environ.setdefault('KERAS_BACKEND', 'torch')
    import keras
    import h5py
    # Reconstruct the exact architecture in the supplied legacy JSON.
    model = keras.Sequential([
        keras.Input(shape=(64,64,3)),
        keras.layers.Conv2D(32,3,activation='relu',name='conv2d_1'),
        keras.layers.MaxPooling2D(2),
        keras.layers.Conv2D(32,3,activation='relu',name='conv2d_2'),
        keras.layers.MaxPooling2D(2), keras.layers.Flatten(),
        keras.layers.Dense(256,activation='relu',name='dense_1'),
        keras.layers.Dense(25,activation='softmax',name='dense_2')])
    with h5py.File(BASE/'model/model_weights.h5','r') as f:
        for name in ('conv2d_1','conv2d_2','dense_1','dense_2'):
            g = f[name][name]
            model.get_layer(name).set_weights([g['kernel:0'][:],g['bias:0'][:]])
    return model

def predict_image(raw):
    img = cv2.imdecode(np.frombuffer(raw,dtype=np.uint8),cv2.IMREAD_COLOR)
    if img is None: raise ValueError('Please upload a valid image.')
    x = cv2.resize(img,(64,64)).astype('float32')[None,...]/255
    scores = classifier().predict(x,verbose=0)[0]
    return int(scores.argmax()), float(scores.max())

# Session context is supplied by Django, never stored globally.
def contextual_chat(query, context):
    q = normalize(query)
    canonical = q
    for alias, name in ALIASES.items():
        canonical = re.sub(r'\b'+re.escape(alias)+r'\b', name, canonical)
    names = set(corpus()[0].crop_name.unique()) | {r[0] for r in DISEASES}
    found = [n for n in names if contains(canonical, normalize(n))]
    if len(found) == 1:
        context['crop'] = found[0]
    elif len(found) > 1:
        context.pop('crop', None)
    elif context.get('crop') and (any(contains(q,w) for words in INTENTS.values() for w in words) or any(contains(q,n) for _,n,*_ in DISEASES)):
        query = str(query) + ' ' + context['crop']
    return getChat(query).replace('\x96','–').replace('\x97','—')
