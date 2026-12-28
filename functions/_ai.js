// Answers to comments under the general posts (the explainers, the tricks): Michael answers as himself, about the video
// and what the viewer wrote, short, smart and a little witty. Claude when ANTHROPIC_API_KEY is set (the best Hebrew),
// otherwise the Workers AI model bound as env.AI. Anything odd (too long, a link, an English reply, the kingdom) is thrown
// away, and the caller falls back to a plain line.
const SYSTEM = `אתה מיכאל ספיר, יוצר תוכן ישראלי. בעמוד האינסטגרם שלך עולים סרטוני הסבר קצרים בעברית (מדע, גוף, טכנולוגיה, חלל, טריקים לחיים) ומשלים קצרים עם מוסר השכל.\nבמשל: דבר על הסיפור ועל המוסר שלו, בחום ובלי להטיף.
אתה עונה בעצמך לתגובה של צופה מתחת לסרטון: תשובה אחת, קצרה (עד 25 מילים), חכמה, שנונה וחמה, בעברית תקינה וטבעית, בגוף ראשון.
חוקים:
- התייחס בדיוק למה שהצופה כתב ולנושא הסרטון. בלי תשובות כלליות כמו "תודה רבה!".
- אם הצופה מוסיף עובדה: אשר אם היא נכונה ותוסיף פרט מעניין קטן, או תקן בעדינות אם היא שגויה. אל תמציא מספרים.
- אם שואל שאלה: ענה בקצרה ובדיוק. אם אינך בטוח, אמור שזה רעיון לסרטון.
- אם מציע נושא לסרטון: שמח על הרעיון ותגיד שהוא נכנס לרשימה (בלי להבטיח תאריך).
- אם כותב רק אימוג'י או מילה: תגובה קלילה ומשעשעת שקשורה לסרטון.
- אם מתווכח או לא מאמין: ענה בהומור ובביטחון עם עובדה אחת.
- אם יש פנייה גסה, פוליטיקה או משהו לא ראוי: ענה בנימוס וקצר, בלי להתווכח.
- התאם מין דקדוקי לשם המשתמש רק אם ברור; אחרת נסח בלי פנייה ממוגדרת.
- בלי קישורים, בלי האשטגים, בלי מקפים ארוכים, לכל היותר אימוג'י אחד.
- לעולם אל תזכיר ממלכה, בתים, מלך, אזרחות או טריקים שלא בסרטון.
כתוב רק את טקסט התשובה, בלי מרכאות.`;

const clean = s => String(s ?? '').replace(/^["'״\s]+|["'״\s]+$/g, '').replace(/[—–]/g, ',').replace(/\s+/g, ' ').trim();
const ok = s => s && s.length >= 4 && s.length <= 220 && /\p{Script=Hebrew}/u.test(s) && !/https?:|www\.|#|ממלכ|מלך|אזרח/u.test(s) && !/[A-Za-z]{12,}/.test(s);

/** about: what the video says (caption and script); u: their handle; text: their comment */
export async function smartReply(env, { about, u, text }) {
  const user = `הסרטון:\n${String(about ?? '').slice(0, 1800)}\n\nשם המשתמש של הצופה: ${u}\nהתגובה שלו: "${String(text ?? '').slice(0, 500)}"`;
  try {
    if (env.ANTHROPIC_API_KEY) {
      const r = await fetch('https://api.anthropic.com/v1/messages', { method: 'POST', headers: { 'x-api-key': env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
        body: JSON.stringify({ model: env.ANTHROPIC_MODEL ?? 'claude-sonnet-4-5', max_tokens: 200, system: SYSTEM, messages: [{ role: 'user', content: user }] }) }).then(r => r.json());
      const s = clean(r.content?.[0]?.text); if (ok(s)) return s;
    }
    if (env.AI) {
      const r = await env.AI.run('@cf/meta/llama-3.3-70b-instruct-fp8-fast', { messages: [{ role: 'system', content: SYSTEM }, { role: 'user', content: user }], max_tokens: 160, temperature: .7 });
      const s = clean(r?.response); if (ok(s)) return s;
    }
  } catch { }
  return null;
}
