// Who gets a reminder email, and which one. Pure: no network, no clock of its own, so tests/nudge_check.mjs can run it
// under Node and the edge function (index.ts) under Deno.
//
// The rules keep the emails scarce:
//   - only players who switched reminders on (data.mail.on), and never more than one email in seven days;
//   - only in the early evening where the player is (data.tz), and only when today's five lines are not done yet;
//   - "last": a streak of three days or more that has been on hold for three days: tonight is the last night to win
//     it back (the page's rule: a streak survives GRACE missed days in a row, and five lines bring it back);
//   - "streak": a streak of three days or more that goes on hold at midnight unless five lines are played today;
//   - "slips": three or more lines the player slipped on and has not played for three days, after two quiet days.
// Anything else: no email.

export const DAILY = 5, GRACE = 3;
const DAY = 864e5, WEEK = 7 * DAY;
export const COACHES = {knight: 'Pip', rook: 'Rocco', pawn: 'Dot'};

// the date (YYYY-MM-DD) and hour in a time zone
export function localParts(now, tz){
  let f;
  try { f = new Intl.DateTimeFormat('en-CA', {timeZone: tz || 'UTC', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', hourCycle: 'h23'}); }
  catch(e){ f = new Intl.DateTimeFormat('en-CA', {timeZone: 'UTC', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', hourCycle: 'h23'}); }
  const p = Object.fromEntries(f.formatToParts(new Date(now)).map(x => [x.type, x.value]));
  return {key: `${p.year}-${p.month}-${p.day}`, hour: Number(p.hour) % 24};
}
export function shiftKey(key, d){ const [y, m, dd] = key.split('-').map(Number); return new Date(Date.UTC(y, m - 1, dd + d)).toISOString().slice(0, 10); }

const count = v => Array.isArray(v) ? v.length : (v || 0);

// is a line switched on (the page's rule, Lines.on in app/lines.js): the last word of its own switch, its lesson's and
// its opening's; nothing set: on. keys: line id -> [its lesson's key, its opening's key] (keys.json, from the build)
export function lineOn(on, id, keys = {}){
  if (!on) return true;
  let b = on[id] || null; for (const k of keys[id] || []){ const e = on[k]; if (e && (!b || e[1] > b[1])) b = e; }
  return b ? !!b[0] : true;
}

export function pickNudge(data, now, lastSent, titles = {}, keys = {}){
  if (!data || !data.mail || !data.mail.on) return null;
  if (lastSent && now - lastSent < WEEK) return null;
  const L = localParts(now, data.tz);
  if (L.hour < 17 || L.hour > 20) return null;
  const days = data.days || {}, n = k => count(days[k]);
  if (n(L.key) >= DAILY) return null;
  const recs = Object.entries(data.lines || {});
  if (!recs.length) return null;
  const coach = COACHES[(data.set || {}).who] || 'Pip';
  // the streak as the page counts it: back from the newest day with five lines, missed days (no more than GRACE in a
  // row) bridged and not counted. ago: how many days back that newest day is (1: yesterday).
  const done = i => n(shiftKey(L.key, -i)) >= DAILY;
  let ago = 0; for (let i = 1; i <= GRACE + 1 && !ago; i++) if (done(i)) ago = i;
  let streak = 0; if (ago) for (let i = ago, miss = 0; miss <= GRACE; i++){ if (done(i)){ streak++; miss = 0; } else miss++; }
  if (streak >= 3 && ago === GRACE + 1) return {kind: 'last', coach, streak, count: 0, lessons: []};
  if (streak >= 3 && ago === 1) return {kind: 'streak', coach, streak, count: 0, lessons: []};
  const lastActive = Math.max(0, ...recs.map(([, r]) => (r && r.last) || 0));
  // (a line the player has switched off is not waiting for anything)
  const slips = recs.filter(([id, r]) => r && r.seen && !r.box && (r.last || 0) < now - 3 * DAY && lineOn(data.on, id, keys)).sort((a, b) => (a[1].last || 0) - (b[1].last || 0));
  if (slips.length >= 3 && now - lastActive > 2 * DAY){
    const lessons = [...new Set(slips.map(([id]) => titles[id]).filter(Boolean))].slice(0, 2);
    return {kind: 'slips', coach, streak: 0, count: slips.length, lessons};
  }
  return null;
}

const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const words = n => ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'][n] || String(n);
const listOf = xs => xs.length < 2 ? xs.join('') : xs.slice(0, -1).join(', ') + ' and ' + xs[xs.length - 1];

// the email itself: a subject, a plain-text body and a small HTML body, in the coach's voice and without notation
export function writeNudge(pick, site, unsub){
  const go = (site || '').replace(/#.*$/, '') + '#drill';
  let subject, lines;
  if (pick.kind === 'last'){
    subject = `Your ${pick.streak}-day streak is gone after tonight`;
    lines = [`${pick.coach} here.`, `Your streak of ${words(pick.streak)} days has been on hold for three days, and tonight is the last night to win it back. Five lines do it, about ten minutes.`];
  } else if (pick.kind === 'streak'){
    subject = `Keep your ${pick.streak}-day streak going tonight`;
    lines = [`${pick.coach} here.`, `Your streak stands at ${words(pick.streak)} days. Five lines tonight keep it going, about ten minutes.`];
  } else {
    subject = `${pick.count} lines you slipped on are waiting`;
    lines = [`${pick.coach} here.`, `${pick.count > 10 ? 'More than ten' : words(pick.count)[0].toUpperCase() + words(pick.count).slice(1)} of your lines had a slip last time${pick.lessons.length ? `, ${pick.lessons.length > 1 ? 'among them' : 'including'} ${listOf(pick.lessons)}` : ''}. The second try is where a line sticks: today's five start with them.`];
  }
  const foot = `You get this at most once a week, and only because reminders are on in your profile. Turn them off: ${unsub}`;
  const text = lines.join('\n\n') + `\n\nPlay today's five: ${go}\n\n${foot}\n`;
  const html = `<div style="font:16px/1.55 -apple-system,Segoe UI,sans-serif;color:#12201A;max-width:520px;margin:0 auto;padding:24px">
${lines.map(l => `<p style="margin:0 0 14px">${esc(l)}</p>`).join('\n')}
<p style="margin:22px 0"><a href="${esc(go)}" style="display:inline-block;background:#0D6A4E;color:#fff;text-decoration:none;font-weight:700;padding:12px 20px;border-radius:5px">Play today's five</a></p>
<p style="margin:28px 0 0;font-size:12.5px;color:#566960">You get this at most once a week, and only because reminders are on in your profile. <a href="${esc(unsub)}" style="color:#566960">Turn them off</a>.</p></div>`;
  return {subject, text, html};
}
