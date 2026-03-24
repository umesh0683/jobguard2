import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.environ.get('GEMINI_API_KEY', ''))

# Try models in order of preference until one responds
candidates = ['gemini-2.0-flash-lite', 'gemini-2.0-flash', 'gemini-flash-latest']
for model_name in candidates:
    try:
        model = genai.GenerativeModel(model_name)
        r = model.generate_content('Reply with exactly: JOBGUARD_OK')
        print('Model: ' + model_name)
        print('Gemini test response: ' + r.text.strip())
        print('Gemini API connection: OK')
        print('Use this model in config.py: GEMINI_MODEL = "' + model_name + '"')
        break
    except Exception as e:
        print('Model ' + model_name + ' failed: ' + str(e)[:120])

