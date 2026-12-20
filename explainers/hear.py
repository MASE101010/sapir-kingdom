"""Hearing for a dub (Claude cannot hear): what was actually said, sound by sound, against what the script says.
   python3 explainers/hear.py <audio.wav 16k mono> <vocalised text file> [plain text file]
1. words and times: Whisper fine-tuned for Hebrew (ivrit-ai), as stt.yml.
2. heard sounds: a phoneme recogniser (wav2vec2 with espeak phones), with the time of every sound.
3. expected sounds: phonikud turns our vocalised script into IPA; its own model vocalises the plain script and marks
   the stress, so a wrong nikud of ours shows up as a disagreement before anything is said (nikud_lint).
4. word by word: how many vowels were heard against the script (suspects), and on which vowel the loudness and the
   pitch peaked against the expected stress (stress_hints: hints, not verdicts; the stress model errs on some words).
Prints HEAR>{json}: transcript, notes (words Whisper wrote differently), suspects, nikud_lint, stress_hints, words."""
import json, re, sys, wave, numpy as np
wav, nik_f = sys.argv[1], sys.argv[2]; plain_f = sys.argv[3] if len(sys.argv) > 3 else None
w = wave.open(wav); SR = w.getframerate(); audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
strip = lambda s: re.sub('[\u0591-\u05C7]', '', s)
said = [x for x in re.sub(r'\[[a-z]+\]', ' ', open(nik_f).read()).split()]
plain = [x for x in re.sub(r'\[[a-z]+\]', ' ', open(plain_f).read()).split()] if plain_f else [strip(x) for x in said]
out = {'notes': []}

def lev(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, cb in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (ca != cb))
    return d[-1]
def align(A, B, key=lambda x: x):          # words of A against words of B: for each A the B it matches (or None)
    n, m = len(A), len(B); C = np.zeros((n + 1, m + 1)); C[:, 0] = np.arange(n + 1); C[0, :] = np.arange(m + 1)
    cost = lambda a, b: lev(key(a), key(b)) / max(1, len(key(a)), len(key(b)))
    for i in range(1, n + 1):
        for j in range(1, m + 1): C[i, j] = min(C[i - 1, j] + 1, C[i, j - 1] + 1, C[i - 1, j - 1] + cost(A[i - 1], B[j - 1]) * 1.6)
    res, i, j = [None] * n, n, m
    while i > 0 and j > 0:
        if C[i, j] == C[i - 1, j - 1] + cost(A[i - 1], B[j - 1]) * 1.6: res[i - 1] = j - 1; i -= 1; j -= 1
        elif C[i, j] == C[i - 1, j] + 1: i -= 1
        else: j -= 1
    return res

# ---- 1. words and times
times = [None] * len(said)
try:
    from faster_whisper import WhisperModel
    m = WhisperModel('ivrit-ai/whisper-large-v3-turbo-ct2', device='cpu', compute_type='int8')
    segs, _ = m.transcribe(audio if SR == 16000 else wav, language='he', word_timestamps=True, beam_size=5)
    stt = [[x.word.strip(), round(x.start, 2), round(x.end, 2)] for s in segs for x in (s.words or [])]
    out['transcript'] = ' '.join(x[0] for x in stt); out['stt'] = stt
    norm = lambda s: re.sub(r'[^\w]', '', strip(s)).replace('ו', '').replace('י', '')
    for i, j in enumerate(align(plain, stt, key=lambda x: norm(x if isinstance(x, str) else x[0]))):
        if j is not None: times[i] = (stt[j][1], stt[j][2]); 
        if j is not None and norm(plain[i]) != norm(stt[j][0]): out['notes'].append(f'transcript: "{plain[i]}" was heard as "{stt[j][0]}" at {stt[j][1]}')
except Exception as e: out['notes'].append('words failed: ' + repr(e)[:300])

# ---- phrases, cut at the real pauses
hop = int(.01 * SR); rms = np.array([20 * np.log10(np.sqrt((audio[i:i + 2 * hop] ** 2).mean()) + 1e-7) for i in range(0, len(audio) - 2 * hop, hop)])
loud = rms > -45; phrases, s = [], None
for i, v in enumerate(np.append(loud, False)):
    if v and s is None: s = i
    if not v and s is not None and not loud[i:i + 18].any(): phrases.append((max(0, s * .01 - .08), i * .01 + .1)); s = None

# ---- 2. heard sounds: a phoneme recogniser (wav2vec2, espeak phones) with the time of every sound
ph = []
try:
    import torch
    from transformers import AutoProcessor, AutoModelForCTC
    name = 'facebook/wav2vec2-xlsr-53-espeak-cv-ft'; proc = AutoProcessor.from_pretrained(name); model = AutoModelForCTC.from_pretrained(name).eval()
    for a, b in phrases:
        chunk = audio[int(a * SR):int(b * SR)]
        with torch.no_grad(): ids = model(proc(chunk, sampling_rate=SR, return_tensors='pt').input_values).logits[0].argmax(-1).tolist()
        prev = None
        for k, tok in enumerate(ids):
            if tok != prev and tok != proc.tokenizer.pad_token_id:
                t = proc.tokenizer.convert_ids_to_tokens(tok)
                if t not in ('<s>', '</s>', '|', '<unk>'): ph.append((t, round(a + k * .02, 2)))
            prev = tok
    out['heard'] = ''.join(p for p, _ in ph)
except Exception as e: out['notes'].append('heard failed: ' + repr(e)[:300])

# ---- 3. expected sounds
exp_ours, exp_model = [None] * len(said), [None] * len(said)
try:
    from phonikud import phonemize
    exp_ours = [phonemize(x).strip() for x in said]
    try:
        from phonikud_onnx import Phonikud
        pk = Phonikud('phonikud.onnx'); voc = pk.add_diacritics(' '.join(plain)).split(); out['model_nikud'] = ' '.join(voc)
        if len(voc) == len(plain): exp_model = [phonemize(x).strip() for x in voc]
    except Exception as e: out['notes'].append('stress model failed: ' + repr(e)[:300])
except Exception as e: out['notes'].append('expected failed: ' + repr(e)[:300])

# ---- 4. word by word: the vowels that were heard against the vowels the script asks for, and where the stress fell
VOW = set('aeiouɔɛəɪʊæɑʌɐɜ')
isv = lambda p: p[0] in VOW
def f0(x):
    x = x - x.mean()
    if len(x) < SR // 60: return 0
    ac = np.correlate(x, x, 'full')[len(x) - 1:]; lo, hi = SR // 350, SR // 70
    return float(SR / (lo + np.argmax(ac[lo:hi]))) if ac[0] > 0 else 0
def at(t):
    seg = audio[int(max(0, t - .03) * SR):int((t + .05) * SR)]; return 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-7), f0(seg)
def nv(ipa): return sum(c in 'aeiou' for c in (ipa or ''))
def stress_pos(ipa):                                  # the stressed vowel, counted from the end (1 = last)
    if not ipa or 'ˈ' not in ipa: return None
    return max(1, sum(c in 'aeiou' for c in ipa.split('ˈ', 1)[1]))
words, suspects, lint, hints = [], [], [], []
for i, sw in enumerate(said):
    e1, e2 = exp_ours[i], exp_model[i]; row = {'script': plain[i], 'ours': e1, 'model': e2}
    sk = lambda x: re.sub('[^aiou]', '', x or '')          # the vowels without e: a shva said or not said is not a mistake
    differ = bool(e1 and e2 and sk(e1) != sk(e2))
    if times[i] and ph:
        a, b = times[i]; nxt = times[i + 1][0] if i + 1 < len(times) and times[i + 1] else b + .15
        mine = [(p, t) for p, t in ph if a - .01 <= t < b + .02]; row['heard'] = ''.join(p for p, _ in mine); row['t'] = [a, b]
        vs = [(p, t) for p, t in mine if isv(p)]; lo = len(vs); hi = lo + sum(len(p) > 1 and p[1] in 'ɪʊ' for p, _ in vs)
        want = {nv(e1), nv(e2)} - {0}
        if want and min(abs(w - x) for w in want for x in range(lo, hi + 1)) >= 2:
            row['why'] = f'{lo} vowels heard, the script has {sorted(want)}'; suspects.append(row)
        if len(vs) >= 2 and stress_pos(e2) and nv(e2) == len(vs):
            sc = []
            for p, t in vs: db, hz = at(t); sc.append(db + (8 * np.log2(hz / 160) if 70 < hz < 340 else 0))
            pos = len(vs) - int(np.argmax(sc)); margin = float(sorted(sc)[-1] - sorted(sc)[-2]); row['stress'] = [pos, round(margin, 1)]
            if pos != stress_pos(e2) and margin > 3: hints.append({'script': plain[i], 'heard': row['heard'], 't': [a, b], 'stress_heard_from_end': pos, 'expected_from_end': stress_pos(e2), 'margin_db': round(margin, 1)})
    if differ: lint.append({'script': plain[i], 'ours': e1, 'model': e2, 'heard': row.get('heard'), 't': row.get('t')})
    words.append(row)
out['words'] = words; out['suspects'] = suspects; out['nikud_lint'] = lint; out['stress_hints'] = hints
print('HEAR>' + json.dumps(out, ensure_ascii=False))
