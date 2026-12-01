// Insights of the latest posts (maintenance): node tools/insights.mjs > out.json
const T = process.env.IG_TOKEN, B = 'https://graph.instagram.com/v21.0/';
const get = p => fetch(B + p + (p.includes('?') ? '&' : '?') + 'access_token=' + T).then(r => r.json());
const me = await get('me?fields=followers_count,media_count');
const media = (await get('me/media?fields=id,caption,timestamp,media_product_type,permalink&limit=60')).data ?? [];
const M = ['reach', 'views', 'likes', 'comments', 'shares', 'saved', 'follows', 'profile_visits', 'ig_reels_avg_watch_time', 'ig_reels_video_view_total_time'];
const out = [];
for (const m of media) {
  const row = { id: m.id, t: m.timestamp, cap: (m.caption ?? '').slice(0, 60).replace(/\n/g, ' '), link: m.permalink };
  for (const k of M) { const r = await get(`${m.id}/insights?metric=${k}`); row[k] = r.data?.[0]?.values?.[0]?.value ?? r.data?.[0]?.total_value?.value ?? null; }
  out.push(row);
}
const acc = await get('me/insights?metric=follower_count&period=day');
console.log('JSON>' + JSON.stringify({ me, acc, out }));
