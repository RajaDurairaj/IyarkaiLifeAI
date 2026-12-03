import os
import time
from pathlib import Path
from threading import Lock
from collections import deque

import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title='Iyarkai Life AI', page_icon='🌿', layout='centered')
ROOT = Path(__file__).parent
PROMPT = (ROOT / 'system_prompt.txt').read_text(encoding='utf-8')

def setting(name, default=''):
    try:
        return str(st.secrets.get(name, os.getenv(name, default)))
    except FileNotFoundError:
        return os.getenv(name, default)

@st.cache_resource
def limiter():
    return Lock(), deque()

def reserve_call():
    lock, calls = limiter()
    with lock:
        now = time.monotonic()
        while calls and now - calls[0] >= 86400:
            calls.popleft()
        if len(calls) >= max(1, int(setting('DAILY_LIMIT', '50'))):
            return False
        calls.append(now)
        return True

class LimitReached(Exception):
    pass

@st.cache_data(ttl=86400, max_entries=200, show_spinner=False)
def research(food, language, model, prompt, grounded):
    if not reserve_call():
        raise LimitReached()
    client = genai.Client(api_key=setting('GEMINI_API_KEY'))
    try:
        config = types.GenerateContentConfig(
            system_instruction=prompt,
            temperature=0.2,
            max_output_tokens=8192,
            tools=[types.Tool(google_search=types.GoogleSearch())] if grounded else None,
        )
        response = client.models.generate_content(
            model=model,
            contents=f'Food or plant name: {food}\nResponse language: {language}',
            config=config,
        )
        report = response.text
        if not report:
            raise ValueError('Empty model response')
        sources = []
        for candidate in response.candidates or []:
            metadata = candidate.grounding_metadata
            if metadata:
                for chunk in metadata.grounding_chunks or []:
                    if chunk.web and chunk.web.uri:
                        item = (chunk.web.title or 'Source', chunk.web.uri)
                        if item not in sources:
                            sources.append(item)
        return report, sources
    finally:
        client.close()

st.title('🌿 Iyarkai Life AI')
st.subheader('இயற்கை நல்வாழ்வு')
st.caption('Know your food. Live naturally. | உணவை அறிவோம். இயற்கையோடு வாழ்வோம்.')
st.info('Free community educational initiative. Traditional classifications are not scientific measurements. / மரபு சார்ந்த வகைப்பாடுகள் அறிவியல் அளவீடுகள் அல்ல.')
lang = st.radio('Language / மொழி', ['English', 'தமிழ்'], horizontal=True)
ta = lang == 'தமிழ்'
if 'food' not in st.session_state:
    st.session_state.food = ''
for col, food in zip(st.columns(3), ['Curry leaves', 'Moringa leaves', 'Ash gourd']):
    col.button(food, on_click=lambda f=food: setattr(st.session_state, 'food', f), use_container_width=True)
with st.form('search'):
    food = st.text_input('உணவு அல்லது தாவரத்தின் பெயர்' if ta else 'Plant, vegetable or food name', key='food', max_chars=100)
    submitted = st.form_submit_button('உணவை அறிய' if ta else 'Explore food', use_container_width=True)
if submitted:
    st.session_state.pop('result', None)
    food = ' '.join(food.split())
    if not food:
        st.warning('Please enter a food name. / உணவின் பெயரை உள்ளிடவும்.')
    elif not setting('GEMINI_API_KEY'):
        st.error('Server configuration missing: GEMINI_API_KEY. Contact the administrator.')
    elif time.monotonic() - st.session_state.get('last_request', -1000) < 10:
        st.warning('Please wait 10 seconds between requests.')
    else:
        st.session_state.last_request = time.monotonic()
        try:
            with st.spinner('Preparing food profile... / தகவல் தயாராகிறது...'):
                grounded = setting('ENABLE_SEARCH', 'false').lower() == 'true'
                report, sources = research(food.casefold(), 'Tamil' if ta else 'English', setting('GEMINI_MODEL', 'gemini-2.5-flash'), PROMPT, grounded)
                st.session_state.result = (food, report, sources, grounded)
        except LimitReached:
            st.warning('Community daily AI limit reached. Please try again later.')
        except Exception as ex:
            st.error("Unable to retrieve a report.")
            st.write("Error type:", type(ex).__name__)
            st.exception(ex)
if 'result' in st.session_state:
    name, report, sources, grounded = st.session_state.result
    st.markdown(report)
    if sources:
        st.subheader('Retrieved sources / ஆதாரங்கள்')
        for title, url in sources:
            if url.startswith('https://'):
                st.link_button(title, url)
    else:
        st.warning('No live source metadata returned. Verify nutritional values and claims independently.')
    export = report + '\n\nSources:\n' + '\n'.join(f'{t}: {u}' for t,u in sources)
    st.download_button('Download report / பதிவிறக்கம்', export, file_name='food-profile.md', mime='text/markdown')
st.divider()
st.caption('Educational information only. Not medical advice. Do not consume unidentified plants. Food names are sent to the AI provider; do not enter personal or medical information. AI responses may contain errors.')
