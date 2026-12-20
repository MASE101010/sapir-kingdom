"""Hearing for a dub (Claude cannot hear): what was actually said, sound by sound, against what the script says.
   python3 explainers/hear.py <audio.wav 16k mono> <vocalised text file> [plain text file]
1. words and times: Whisper fine-tuned for Hebrew (ivrit-ai), as stt.yml.
2. heard sounds: a Whisper fine-tuned to write Hebrew speech as IPA (aunikud/whisper-heb-ipa), phrase by phrase.
3. expected sounds: phonikud turns the vocalised script into IPA; its model also marks the stress on the plain script.
4. stress, measured: loudness and pitch of every syllable of every word.
Prints HEAR>{json}: per word { script, expected, heard, differs, stress_expected, stress_measured }, and the suspects."""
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

# ---- 2. heard sounds
heard = []
try:                                           # the IPA Whisper, as a CTranslate2 model (the same runtime as step 1)
    from faster_whisper import WhisperModel
    mi = WhisperModel('thewh1teagle/whisper-heb-ipa-large-v3-turbo-ct2', device='cpu', compute_type='int8')
    for a, b in phrases:
        segs, _ = mi.transcribe(audio[int(a * SR):int(b * SR)], language='he', beam_size=5, condition_on_previous_text=False)
        heard.append({'s': round(a, 2), 'e': round(b, 2), 'ipa': ' '.join(x.text.strip() for x in segs)})
    out['heard'] = heard; out['heard_model'] = 'thewh1teagle/whisper-heb-ipa-large-v3-turbo-ct2'
except Exception as e:
    out['notes'].append('heard (ct2) failed: ' + repr(e)[:300])
    try:
        from transformers import pipeline
        pipe = pipeline('automatic-speech-recognition', model='aunikud/whisper-heb-ipa', generate_kwargs={'language': 'he', 'task': 'transcribe'})
        for a, b in phrases: heard.append({'s': round(a, 2), 'e': round(b, 2), 'ipa': pipe({'raw': audio[int(a * SR):int(b * SR)], 'sampling_rate': SR})['text'].strip()})
        out['heard'] = heard; out['heard_model'] = 'aunikud/whisper-heb-ipa'
    except Exception as e2: out['notes'].append('heard failed: ' + repr(e2)[:300])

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

# ---- 4. stress, measured: the syllables of a word are its loud stretches around vowels
def f0(x):
    x = x - x.mean()
    if len(x) < SR // 60: return 0
    ac = np.correlate(x, x, 'full')[len(x) - 1:]; lo, hi = SR // 350, SR // 70
    return float(SR / (lo + np.argmax(ac[lo:hi]))) if ac[0] > 0 else 0
def syllables(a, b):
    i0, i1 = int(a / .01), int(b / .01); r = rms[i0:i1]
    if len(r) < 4: return []
    sm = np.convolve(r, np.ones(3) / 3, 'same'); peaks = [k for k in range(1, len(sm) - 1) if sm[k] >= sm[k - 1] and sm[k] > sm[k + 1] and sm[k] > sm.max() - 14]
    keep = []
    for k in peaks:                                   # two peaks belong to two syllables only if there is a dip between them
        if keep and (k - keep[-1] < 7 or sm[keep[-1]:k].min() > min(sm[keep[-1]], sm[k]) - 2.5): 
            if sm[k] > sm[keep[-1]]: keep[-1] = k
        else: keep.append(k)
    res = []
    for k in keep: t = (i0 + k) * .01; seg = audio[int((t - .02) * SR):int((t + .03) * SR)]; res.append({'t': round(t, 2), 'db': round(float(sm[k]), 1), 'hz': round(f0(seg))})
    return res

VOW = 'aeiouɔɛəɪʊ'
clean = lambda s: re.sub(r"[^a-zʔχʁʃʒɡŋʤʧɔɛəɪʊ]", '', (s or '').lower().replace('g', 'ɡ').replace('x', 'χ').replace('r', 'ʁ'))
def stress_pos(ipa):                                  # which vowel carries the stress mark, counted from the end (1 = last)
    if not ipa or 'ˈ' not in ipa: return None
    after = ipa.split('ˈ', 1)[1]; return max(1, sum(c in VOW for c in after))
hw = [(x, h['s'], h['e']) for h in heard for x in h['ipa'].split()]
match = align([e or '' for e in exp_ours], [x[0] for x in hw], key=clean) if hw and any(exp_ours) else [None] * len(said)
words, suspects = [], []
for i, sw in enumerate(said):
    h = hw[match[i]][0] if match[i] is not None else None; e1, e2 = exp_ours[i], exp_model[i]
    row = {'i': i, 'script': plain[i], 'said': sw, 'expected': e1, 'expected_model': e2, 'heard': h}
    if times[i]:
        row['t'] = times[i]; syl = syllables(times[i][0] - .03, times[i][1] + .06); row['syllables'] = syl
        if len(syl) >= 2:
            score = [x['db'] + 12 * np.log2(max(60, x['hz']) / 150) * .5 for x in syl]; row['stress_measured'] = len(syl) - int(np.argmax(score))   # 1 = last syllable
    row['stress_expected'] = stress_pos(e2) or stress_pos(e1)
    why = []
    if h is not None and e1:
        d = lev(clean(e1), clean(h)) / max(1, len(clean(e1)))
        if d > .34 and not (e2 and lev(clean(e2), clean(h)) / max(1, len(clean(e2))) <= .2): why.append(f'sounds differ ({d:.2f})')
        ve, vh = [c for c in clean(e1) if c in VOW], [c for c in clean(h) if c in VOW]
        if len(ve) != len(vh): why.append(f'{len(vh)} vowels heard, {len(ve)} expected')
        if stress_pos(h) and row['stress_expected'] and stress_pos(h) != row['stress_expected']: why.append('stress heard on another syllable')
    elif e1: why.append('not found in what was heard')
    if row.get('stress_measured') and row['stress_expected'] and row['stress_measured'] != row['stress_expected'] and len(row.get('syllables', [])) == sum(c in VOW for c in clean(e1 or '')): why.append(f"stress measured on syllable {row['stress_measured']} from the end, expected {row['stress_expected']}")
    if why: row['why'] = why; suspects.append(row)
    words.append(row)
out['words'] = words; out['suspects'] = [{k: r[k] for k in ('script', 'expected', 'expected_model', 'heard', 'why', 't') if k in r} for r in suspects]
print('HEAR>' + json.dumps(out, ensure_ascii=False))
