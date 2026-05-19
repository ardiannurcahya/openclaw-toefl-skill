import os
import json
import uuid
import base64
import time
import requests
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session
from database import init_db, save_result, get_history, save_session, load_session, clear_session
from cache import *

app = Flask(__name__)
app.secret_key = os.urandom(32)

TOKEN = os.environ.get('TOEFL_ACCESS_TOKEN', 'toefl-ardian-2026')
DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY') or os.environ.get('OPENCLAUDE_API_KEY', '')
MIMO_API_KEY = os.environ.get('MIMO_API_KEY', '')
DEEPSEEK_URL = 'https://api.deepseek.com/v1/chat/completions'
MIMO_URL = 'https://token-plan-sgp.xiaomimimo.com/v1/chat/completions'

def call_deepseek(system_prompt, user_prompt, max_tokens=4096):
    headers = {
        'Authorization': f'Bearer {DEEPSEEK_API_KEY}',
        'Content-Type': 'application/json'
    }
    payload = {
        'model': 'deepseek-chat',
        'messages': [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt}
        ],
        'max_tokens': max_tokens,
        'temperature': 0.7
    }
    try:
        r = requests.post(DEEPSEEK_URL, headers=headers, json=payload, timeout=60)
        r.raise_for_status()
        return r.json()['choices'][0]['message']['content']
    except Exception as e:
        return json.dumps({'error': str(e)})

def call_mimo_tts(text):
    if not MIMO_API_KEY:
        return None
    headers = {
        'api-key': MIMO_API_KEY,
        'Content-Type': 'application/json'
    }
    payload = {
        'model': 'mimo-v2.5-tts',
        'messages': [{'role': 'assistant', 'content': text}],
        'audio': {'format': 'mp3', 'voice': 'mimo_default'}
    }
    try:
        r = requests.post(MIMO_URL, headers=headers, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        audio_b64 = data['choices'][0]['message']['audio']['data']
        return base64.b64decode(audio_b64)
    except Exception as e:
        return None

def check_auth():
    auth = request.headers.get('Authorization', '')
    token = request.args.get('token', '')
    ls_token = request.headers.get('X-Token', '')
    if auth.startswith('Bearer '):
        return auth[7:] == TOKEN
    if token == TOKEN:
        return True
    if ls_token == TOKEN:
        return True
    return False

# ─── Routes ────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/reading')
def reading():
    return render_template('reading.html')

@app.route('/listening')
def listening():
    return render_template('listening.html')

@app.route('/speaking')
def speaking():
    return render_template('speaking.html')

@app.route('/writing')
def writing():
    return render_template('writing.html')

@app.route('/results')
def results():
    return render_template('results.html')

@app.route('/history')
def history():
    return render_template('history.html')

# ─── API Routes ────────────────────────────────────────────────────────

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json() or {}
    token = data.get('token', '')
    if token == TOKEN:
        return jsonify({'success': True, 'message': 'Login successful'})
    return jsonify({'success': False, 'message': 'Invalid token'}), 401

@app.route('/api/sections/reading', methods=['GET'])
def api_reading_get():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    system = 'You are an expert TOEFL test maker with 20 years experience creating real TOEFL exam questions. Create high-quality, academically rigorous content that closely mirrors actual TOEFL iBT tests.'
    user = '''Create a TOEFL iBT Reading passage with questions. Follow REAL TOEFL format exactly.

PASSAGE REQUIREMENTS:
- ~300 words academic text (biology, history, geology, astronomy, psychology, or economics topic)
- Write in formal academic English, similar to university textbooks
- Include specific facts, dates, names, or data
- Must have a clear main idea and supporting details

QUESTIONS (5 questions, mix of types):
- 1 Main Idea question ("What is the main purpose of the passage?")
- 1 Detail question (factual information from the text)
- 1 Inference question ("What can be inferred from paragraph X?")
- 1 Vocabulary question ("The word 'X' in line Y is closest in meaning to...")
- 1 Negative fact question ("All of the following are mentioned EXCEPT...")

Return valid JSON only (no markdown, no backticks):
{
  "passage": "full passage text here...",
  "questions": [
    {
      "id": 1,
      "question": "What is the main purpose of the passage?",
      "options": ["Full text of option A", "Full text of option B", "Full text of option C", "Full text of option D"],
      "answer": "B",
      "explanation": "The correct answer is B because... (explain in detail with reference to the passage)"
    }
  ]
}

RULES:
- options must contain FULL descriptive text like 'The coral reefs are found in warm shallow waters' NOT just letters like 'A'
- CRITICAL: Do NOT include letter prefixes (A. B. C. D.) in the option text. The UI adds labels automatically. Each option should be plain answer text only.
- answer must be the LETTER of the correct option ("A", "B", "C", or "D")
- Make wrong options plausible but clearly incorrect if you read carefully
- Each question should test actual comprehension, not trick knowledge
- Use TOEFL-appropriate vocabulary (academic, formal)
- explanation must reference specific parts of the passage
- Do NOT include markdown code blocks around the JSON'''
    result = call_deepseek(system, user, 4096)
    try:
        data = json.loads(result)
        return jsonify(data)
    except:
        return jsonify({'passage': result, 'questions': []})

@app.route('/api/sections/reading/submit', methods=['POST'])
def api_reading_submit():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    questions = data.get('questions', [])
    answers = data.get('answers', {})
    passage = data.get('passage', '')
    score = 0
    total = len(questions)
    results_list = []
    for q in questions:
        qid = str(q['id'])
        user_ans = answers.get(qid, '')
        correct = user_ans == q['answer']
        if correct:
            score += 1
        results_list.append({
            'id': q['id'],
            'question': q['question'],
            'options': q['options'],
            'correct': q['answer'],
            'user_answer': user_ans,
            'is_correct': correct,
            'explanation': q.get('explanation', '')
        })
    pct = round((score / total) * 100) if total > 0 else 0
    return jsonify({
        'score': round((score / total) * 30),
        'correct': score,
        'total': total,
        'percentage': pct,
        'details': results_list,
        'passage': passage
    })

@app.route('/api/sections/listening', methods=['GET'])
def api_listening_get():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    system = 'You are an expert TOEFL test maker with 20 years experience creating real TOEFL listening exams. Create authentic lecture and conversation transcripts with comprehension questions.'
    user = '''Create a TOEFL iBT Listening transcript with questions. Follow REAL TOEFL format exactly.

TRANSCRIPT REQUIREMENTS:
- ~180-200 words (either a short academic lecture OR a student-professor conversation)
- For lectures: professor explaining a concept with examples, students may ask questions
- For conversations: student discussing an assignment, registration, or research with professor/staff
- Include natural speech patterns (hesitations, clarifications, questions from students)
- Must contain specific details, main points, and speaker attitude

QUESTIONS (5 questions):
- 1 Main idea/gist question ("What is the lecture mainly about?")
- 2 Detail questions (specific information from the talk)
- 1 Inference/purpose question ("Why does the professor mention X?")
- 1 Speaker attitude question ("What is the professor's attitude toward...?")

Return valid JSON only (no markdown, no backticks):
{
  "transcript": "Full lecture/conversation transcript here...",
  "questions": [
    {
      "id": 1,
      "question": "What is the lecture mainly about?",
      "options": ["Full text of option A", "Full text of option B", "Full text of option C", "Full text of option D"],
      "answer": "B",
      "explanation": "The correct answer is B because the professor states..."
    }
  ]
}

RULES:
- options must be FULL descriptive text like 'The coral reefs are found in warm shallow waters' NOT just letters like 'A'
- CRITICAL: Do NOT include letter prefixes (A. B. C. D.) in the option text. The UI adds labels automatically. Each option should be plain answer text only.
- answer must be LETTER ("A", "B", "C", or "D")
- Wrong options should be related to the topic but factually wrong
- Questions should test listening comprehension, not memory trickery
- Include natural academic conversation elements
- Do NOT use markdown code blocks'''
    result = call_deepseek(system, user, 4096)
    try:
        data = json.loads(result)
        return jsonify(data)
    except:
        return jsonify({'transcript': result, 'questions': []})

@app.route('/api/sections/listening/audio', methods=['POST'])
def api_listening_audio():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    text = data.get('text', '')
    audio_data = call_mimo_tts(text)
    if audio_data:
        return jsonify({'audio': base64.b64encode(audio_data).decode(), 'format': 'mp3'})
    return jsonify({'error': 'TTS failed'}), 500

@app.route('/api/sections/listening/submit', methods=['POST'])
def api_listening_submit():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    questions = data.get('questions', [])
    answers = data.get('answers', {})
    transcript = data.get('transcript', '')
    score = 0
    total = len(questions)
    results_list = []
    for q in questions:
        qid = str(q['id'])
        user_ans = answers.get(qid, '')
        correct = user_ans == q['answer']
        if correct:
            score += 1
        results_list.append({
            'id': q['id'],
            'question': q['question'],
            'options': q['options'],
            'correct': q['answer'],
            'user_answer': user_ans,
            'is_correct': correct,
            'explanation': q.get('explanation', '')
        })
    return jsonify({
        'score': round((score / total) * 30),
        'correct': score,
        'total': total,
        'percentage': round((score / total) * 100) if total > 0 else 0,
        'details': results_list,
        'transcript': transcript
    })

@app.route('/api/sections/speaking', methods=['GET'])
def api_speaking_get():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    system = 'You are an expert TOEFL test maker creating authentic TOEFL iBT Speaking prompts.'
    user = 'Generate a TOEFL iBT Speaking independent task prompt (Question 1 style - personal opinion/experience). The prompt should ask about a familiar topic like education, technology, family, travel, or daily life. Example format: "Some people prefer to study alone. Others prefer to study in groups. Which do you prefer and why?" Return only the prompt text, nothing else. Make it sound exactly like a real TOEFL prompt.'
    prompt = call_deepseek(system, user, 256)
    return jsonify({'prompt': prompt})

@app.route('/api/sections/speaking/submit', methods=['POST'])
def api_speaking_submit():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    transcript = data.get('transcript', '')
    prompt = data.get('prompt', '')
    system = 'You are a strict ETS TOEFL iBT Speaking rater. Use official TOEFL rubrics. Be CRITICAL - do not inflate scores.'
    user = f'''TOEFL Speaking Prompt: {prompt}

Student Response: {transcript}

Evaluate this response STRICTLY using official TOEFL Speaking rubrics. Return valid JSON ONLY (no markdown):
{{
  "clarity": {{"score": 0-5, "feedback": "Specific feedback on pronunciation, intonation, and clarity. Point out exact issues."}},
  "grammar": {{"score": 0-5, "feedback": "Specific grammar errors from the response. Quote exact mistakes."}},
  "vocabulary": {{"score": 0-5, "feedback": "Evaluate word choice and range. Suggest better alternatives."}},
  "structure": {{"score": 0-5, "feedback": "Organization of ideas. Does it have clear beginning, middle, end?"}},
  "fluency": {{"score": 0-5, "feedback": "Pacing, hesitations, natural flow of speech."}},
  "relevance": {{"score": 0-5, "feedback": "How well the response addresses the specific prompt."}},
  "overall": {{"score": 0-30, "feedback": "Concise overall evaluation with estimated TOEFL score"}},
  "improved_version": "A FULLY rewritten natural high-scoring version. Sound like TOEFL score 26+.",
  "what_was_good": ["specific strength 1", "specific strength 2"],
  "needs_improvement": ["specific weakness 1 with example from response", "specific weakness 2"],
  "vocabulary_to_review": ["word 1", "word 2"]
}}'''
    evaluation = call_deepseek(system, user, 2048)
    try:
        ev = json.loads(evaluation)
    except:
        ev = {'overall': {'score': 0, 'feedback': evaluation}}
    return jsonify(ev)

@app.route('/api/sections/writing', methods=['GET'])
def api_writing_get():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    system = 'You are an expert TOEFL test maker creating authentic TOEFL iBT Writing prompts.'
    user = 'Generate a TOEFL iBT Writing independent task prompt (similar to actual TOEFL prompts). The prompt should ask for an opinion on a general topic like education, technology, environment, society, or work. Format: "Do you agree or disagree with the following statement? ... Use specific reasons and examples to support your answer." Return only the prompt text, nothing else. Make it sound exactly like a real TOEFL independent writing prompt.'
    prompt = call_deepseek(system, user, 256)
    return jsonify({'prompt': prompt})

@app.route('/api/sections/writing/submit', methods=['POST'])
def api_writing_submit():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    essay = data.get('essay', '')
    prompt = data.get('prompt', '')
    system = 'You are a strict ETS TOEFL iBT Writing rater. Use official TOEFL rubrics. Be CRITICAL - do not inflate scores. Provide specific, actionable feedback.'
    user = f'''TOEFL Writing Prompt: {prompt}

Student Essay: {essay}

Evaluate this essay STRICTLY using official TOEFL independent writing rubrics. Return valid JSON ONLY (no markdown):
{{
  "grammar": {{"score": 0-5, "feedback": "Point out specific grammar errors with exact quotes from the essay. E.g.: 'In paragraph 2, \"people should to study\" should be \"people should study\".'"}},
  "coherence": {{"score": 0-5, "feedback": "Evaluate logical flow between paragraphs and ideas. Does each paragraph have a clear main point?"}},
  "cohesion": {{"score": 0-5, "feedback": "Evaluate use of transition words (first, moreover, however, consequently, etc.). Are they used correctly?"}},
  "vocabulary": {{"score": 0-5, "feedback": "Evaluate word choice and range. Point out repetitive or simple words and suggest academic alternatives."}},
  "argument_strength": {{"score": 0-5, "feedback": "Is there a clear thesis? Are reasons supported with specific examples and details?"}},
  "academic_tone": {{"score": 0-5, "feedback": "Is the language appropriately formal for TOEFL? Avoidance of slang, contractions, informal expressions."}},
  "task_response": {{"score": 0-5, "feedback": "Does the essay directly address the question? Is the position clear throughout?"}},
  "estimated_toefl_score": {{"score": 0-30, "feedback": "Estimated TOEFL Writing score based on rubric analysis"}},
  "revised_version": "A COMPLETE rewritten essay that would score 28-30 on TOEFL. Keep the same main ideas but improve EVERYTHING: add a strong thesis, topic sentences, specific examples, academic vocabulary, complex sentence structures, and smooth transitions. This revised essay must be significantly better than the original.",
  "what_was_good": ["specific strength 1", "specific strength 2"],
  "needs_improvement": ["specific weakness 1 with example", "specific weakness 2"],
  "vocabulary_to_review": ["overused word → better alternative", "word 2"]
}}

RULES:
- Be CRITICAL and REALISTIC. Score 3/5 = average TOEFL (~20/30). Score 5/5 = near-perfect (~28-30/30).
- Feedback MUST reference SPECIFIC sentences or phrases from the student's essay
- The revised version must be fully rewritten, not just lightly edited'''
    evaluation = call_deepseek(system, user, 2048)
    try:
        ev = json.loads(evaluation)
    except:
        ev = {'estimated_toefl_score': {'score': 0, 'feedback': evaluation}}
    return jsonify(ev)

@app.route('/api/history', methods=['GET'])
def api_history_get():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    rows = get_history()
    return jsonify(rows)

@app.route('/api/history', methods=['DELETE'])
def api_history_delete():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    from database import get_db
    conn = get_db()
    conn.execute('DELETE FROM results')
    conn.execute('DELETE FROM results_full')
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/results/latest', methods=['GET'])
def api_results_latest():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    from database import get_db
    conn = get_db()
    row = conn.execute('SELECT * FROM results ORDER BY created_at DESC LIMIT 1').fetchone()
    conn.close()
    if row:
        return jsonify(dict(row))
    return jsonify(None)

@app.route('/api/results/save', methods=['POST'])
def api_results_save():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    date = datetime.now().isoformat()
    section = data.get('section', 'unknown')
    score = data.get('score', 0)
    total = data.get('total', 0)
    percentage = data.get('percentage', 0)
    details = data.get('details', {})
    save_result(date, section, score, total, percentage, details)
    return jsonify({'success': True, 'id': str(uuid.uuid4())})

# ─── Session Resume Routes ────────────────────────────────────────────

@app.route('/api/session/save', methods=['POST'])
def api_session_save():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    section = data.get('section', '')
    state = data.get('state', {})
    save_session(section, state)
    return jsonify({'success': True})

@app.route('/api/session/resume', methods=['GET'])
def api_session_resume():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    sess = load_session()
    if sess:
        return jsonify({
            'has_active': True,
            'section': sess['section'],
            'state': sess['state'],
            'timestamp': sess['timestamp']
        })
    return jsonify({'has_active': False})

@app.route('/api/session/clear', methods=['POST'])
def api_session_clear():
    if not check_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    clear_session()
    return jsonify({'success': True})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=8765, debug=True)
