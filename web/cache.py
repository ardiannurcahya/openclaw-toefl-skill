import redis, json

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
TTS_CACHE_TTL = 3600  # 1 jam
SESSION_CACHE_TTL = 7200  # 2 jam

def cache_tts(text, audio_b64):
    """Cache TTS audio agar tidak perlu generate ulang"""
    key = f'tts:{hash(text)}'
    r.setex(key, TTS_CACHE_TTL, audio_b64)
    return audio_b64

def get_cached_tts(text):
    key = f'tts:{hash(text)}'
    return r.get(key)

def cache_questions(section, data):
    """Cache soal agar tidak perlu generate ulang di session sama"""
    key = f'questions:{section}'
    r.setex(key, SESSION_CACHE_TTL, json.dumps(data))
    return data

def get_cached_questions(section):
    key = f'questions:{section}'
    val = r.get(key)
    return json.loads(val) if val else None
