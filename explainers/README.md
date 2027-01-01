# Explainers (engine v2, 20.12)

Narrated explainers for @sapirkingdom: real lit 3D in three.js, Michael's voice from ElevenLabs, captions from the
dub's own word timings. Scripts live in `tts.json` (the text sent to ElevenLabs, fully vocalised) and `scripts/<id>.txt`
(the same words as they are shown: no nikud, full spelling, same word count).

## One video, in order

1. `scenes/<id>.js`: `export default { build(S), update(S, t) }`, a pure function of t. `engine/stage.js` gives the
   stage (camera shots, captions, labels, overlays), `engine/kit.js` the shared props. Times come from the dub:
   `S.L(line)`, `S.Wd(line, 'word')`.
2. Before the dub exists: `python3 explainers/draft-voice.py <id>` estimates the timings so the scene can be built.
3. The dub: in the ElevenLabs web editor (voice MICHA, Eleven v4), one `[excited]` line per sentence. Save the
   editor's document first (`editor.getJSON()`), set ours, generate, and put Michael's text back.
4. Bring it in: `dub.yml` (`match` = a few words of the text, `out` = `explainers/dubs/<id>.mp3`). The API key has
   History: Read for this (Michael, 20.12).
5. Check it: `stt.yml` on a 16 kHz mono wav (transcript + phonemes), then `python3 explainers/align.py <id> <stt.json>`
   writes `dubs/<id>.voice.json`. The listening skill's scan must say the voice is Michael's throughout.
   Then `hear.yml` (audio = the mp3, text = `dubs/<id>.said.txt`, plain = `scripts/<id>.txt`), free, about 5 minutes:
   - `notes`: words Whisper wrote differently from the script (a different spelling often means a different sound);
   - `nikud_lint`: words where our nikud and the phonikud model disagree on the vowels, with what was heard. Read
     every one: this is where a wrong nikud of ours shows (אבקה). Best run BEFORE generating, on a draft take;
   - `stress_hints`: words where loudness and pitch peaked on another vowel than expected. Hints only: the stress
     model is wrong on some words (it expects מטה and ישר the wrong way), so judge each, and tell Michael which
     words to listen to.
6. Sound: copy the mp3 and voice.json to `site/episodes/day<id>.*`, write `site/episodes/day<id>.json` (caption,
   firstComment, music, sfx), `python3 reel/sound.py --day <id>`, copy the mix to `dubs/<id>.mix.mp3`.
7. Look: `sh explainers/sheet.sh <id> "t1,t2,..." out/s.jpg --safe` (every text inside the green box, the subject
   between the top cards and the captions). Render: `node explainers/render.mjs --id <id>` (about 18 minutes).
8. Michael approves, then it is scheduled once, as a trial (timed.json), and shared to everyone two days later.

## Pronunciation, learned the hard way

- Speech-to-text and the phoneme check do not catch a wrong stress or a wrong vowel pattern by themselves. Read the
  phonemes against the correct reading of every word, and measure the stress (loudness and pitch of each syllable)
  for words that have two readings.
- אבקה is אַבְקָה (avka); it came out "avaka" from a wrong nikud of ours. Michael had the word removed.
- Replace only the lines that came out wrong: generate them again, cut at the real pauses (energy, not the
  speech-to-text times, which start early), keep the take's own breaths.
- 23.12, the fable: MICHA dropped the dagesh in some words: קוֹבְּרָה came out kovra (write COBRA), מִכְּאֵב came out mikhev
  (write מִקְּאֵב), מְשָׁלִים came out mishelim (write MESHALIM). הַבַּיְתָה can come out "beita": compare the takes by formants.
- The editor may be left on another voice (TULI): check the voice name before generating, save the document, and put
  both text and voice back after the credits count has changed (a slow generation is not a failed one).
- One generation gives two takes: `dub.yml` input `nth` (0 newest) brings either; `out/assemble.py` style joins at the
  quietest 60 ms. Fables get their own music: `explainers/fable_sound.py <id>`.
- 23.12, Michael heard the fully vocalised dub of 9005 and called it wrong: do NOT vocalise every word. Nikud only on words
  that can be read more than one way (שָׁאֲלָה, קָרָאתָ, לְךָ, מַרְפֵּא, רָצִית); plain קוברה, מכאב, הביתה came out right without it.
  Prefer one whole take to a dub joined from several. Send him the voice alone and wait for his ear before rendering.
- 23.12: אֲלַוֶּה (escort) came out אַלְוֶה (loan) in the good take. Regenerate only that sentence in 2-3 spellings (אֲלָוֶוה was the clear one),
  pick by formants (a vowel of F1 ~800 after the l), and swap the phrase at its own pauses: `explainers/fable_patch.py`.
- 23.12, words that end in a vowel or in ת before את/אותו melt together: "והאכילה אותו" came out "he'ekhil-oto" (a comma before אותו fixed it), "עשית את זה"
  came out "asita" (write עָשִׂיתְ אֶת זה). `explainers/fable_slots.py` puts new sentences in the old ones' time slots, so a rendered film stays valid.
- A file for posting must be under 25 MB (Cloudflare Pages' limit per file): a full HD Blender film is encoded in two passes at 2250k first.
- 24.12: before every ElevenLabs generation check that Language says Hebrew: another chat had left it on English, and "דלי" came out "beli",
  "יצא" came out "yatse". Put it back as found afterwards. The history holds other chats' items too (dub.yml looks 200 back).
- 24.12: דְּלִי with a dagesh came out "deli". Write דלי plain or דְלִי, and בַּדְלִי (no dagesh in the ד): "dli", "badli". Latin letters (DLI) are spelled out as "di-el".
- למטה and למעלה are written in plain regular spelling, with no nikud (Michael, 29.12).
- 1.1.2027: write ינסו plain, with no nikud (Michael): יְנַסּוּ came out with the stress in the middle. שרוך: send סְרוֹךְ. נמתח: send ונמתח plain. לוודא: לְוַדֵּא.
- 25.12: no fades or dissolves between scenes, straight cuts (FADE = 0 in every new story file).

- 25.12 (9008): import `fast` right after `rig` in a new story: shapes without bpy.ops (2,200 objects in 3 s instead of 5 minutes). Coplanar faces render black: always offset by a few mm. Dub: ענתה came out onta (write עַנְתָה), תִּבְחֲרוּ came out tivxeru (write תִּבְחָארוּ), מעודדות lost its m (write מְעוֹדֵדוֹת). Never edit tracked files while out/get.sh runs: its pull fails.

## Macro explainers (from 26.12, 9101)

Michael wants explainers in the spirit of @_meetkeanu (2.9M views on "why can you erase pencil but not pen", others there ~2K): a question everybody knows and nobody asked,
the camera goes INSIDE the material, one surprise, no character before the end. Own scripts, designs and twists, never his. `story9101.py`: paper as 15,500 fibres
(hair_curves, colours per point: ink soaks, heat glows, a crater is cut by radius 0), tools by `lathe`/`rbox`, masks for writing. `dub_lines.py` cuts one take into lines with
breaths and writes voice.json. Next: 9102 square root as chocolate (script ready), then paper cuts, fries, mosquito, dividing by zero. One at a time, after his approval.

The laws of mesh, contact, motion and world for every 3D film: `explainers/blender/RULES.md` (30.12). Read them before a new fable, and run `inspect3d.py` before every render.

## Natural contact in the 3D films (Michael, 29.12)

- Nothing passes through anything. Soft things are cloth: `explainers/blender/drape.py` (simulated once by a small script per story, e.g. `cloth9010.py`, saved per frame in an npz that every render machine reads).
- Bodies that touch: `cloth9010.py` also works out, per frame, how far one body must stay from the other (`apart(t)`), and `OFF_` how far behind the fish the turtle walks. Measure the gap in every scene of a new story before rendering.
