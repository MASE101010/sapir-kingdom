const A = process.env.CLOUDFLARE_ACCOUNT_ID, T = process.env.CLOUDFLARE_API_TOKEN;
const sys = `אתה מנהל עמוד אינסטגרם של סרטוני הסבר מדעיים קצרים בעברית (מפי מיכאל ספיר). אתה עונה לתגובות של צופים: תשובה אחת קצרה (עד 20 מילים), חכמה ושנונה, בעברית טבעית ונכונה, שמתייחסת בדיוק למה שהצופה כתב ולנושא הסרטון. אם הצופה מוסיף עובדה, תאשר או תתקן בעדינות ותוסיף פרט מעניין. בלי קישורים, בלי האשטגים, אימוג'י אחד לכל היותר. אל תזכיר ממלכה, בתים או מלך.`;
const video = 'הסרטון: מה יקרה אם כדור הארץ יפסיק להסתובב פתאום. האוויר והים ימשיכו לנוע במהירות של כ-1,600 קמ"ש בקו המשווה, יום ולילה יימשכו חצי שנה.';
const comments = ['והכי מפחיד שהמהירות הזו היא רק בקו המשווה. כאן בישראל זה בערך 1,400 קמ״ש, וכל מה שלא מחובר לקרקע ימשיך לטוס בכיוון המזרח, נכון?', 'וואו לא ידעתי', 'שטויות זה לא יכול לקרות', '😂😂😂', 'תעשו סרטון על חורים שחורים'];
for (const model of ['@cf/meta/llama-3.3-70b-instruct-fp8-fast', '@cf/google/gemma-3-12b-it', '@cf/meta/llama-4-scout-17b-16e-instruct']) {
  console.log('==== ' + model);
  for (const c of comments) {
    const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${A}/ai/run/${model}`, { method: 'POST', headers: { authorization: `Bearer ${T}`, 'content-type': 'application/json' },
      body: JSON.stringify({ messages: [{ role: 'system', content: sys }, { role: 'user', content: `${video}\n\nהתגובה של הצופה: "${c}"\n\nכתוב רק את התשובה.` }], max_tokens: 120 }) }).then(r => r.json()).catch(e => ({ error: String(e) }));
    console.log('Q:', c); console.log('A:', r.result?.response ?? JSON.stringify(r.errors ?? r).slice(0, 300));
  }
}
