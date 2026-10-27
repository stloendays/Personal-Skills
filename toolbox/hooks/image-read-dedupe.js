// PreToolUse (Read) and PostCompact hook: do not read the same image bytes twice in one context.
//
// A 60-day audit (2026-10-27) found 4,758 image reads (~6 M tokens), with one figure read up to 20 times while
// unchanged. The image from the first read is still in context, so a byte-identical re-read only adds tokens.
// - Read of an image: SHA-1 of the file; if this agent already read the same bytes in this session, deny once with
//   a pointer to vcheck. Repeating the same Read within 2 minutes is allowed (escape hatch).
// - PostCompact: forget the session's record, because compaction drops earlier images from context.
// State lives in %LOCALAPPDATA%\claude-image-reads\<session>.json. Anything unexpected lets the call through.

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const IMAGE = /\.(png|jpe?g|gif|webp|bmp)$/i;
const OVERRIDE_MS = 120000;
const dir = path.join(process.env.LOCALAPPDATA || process.env.TEMP, 'claude-image-reads');

let raw = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (d) => (raw += d));
process.stdin.on('end', () => {
  const ev = JSON.parse(raw);
  const stateFile = path.join(dir, `${ev.session_id}.json`);
  if (ev.hook_event_name === 'PostCompact') {
    fs.rmSync(stateFile, { force: true });
    return;
  }
  const file = ev.tool_input && ev.tool_input.file_path;
  if (ev.tool_name !== 'Read' || !file || !IMAGE.test(file) || !fs.existsSync(file)) return;

  const sha = crypto.createHash('sha1').update(fs.readFileSync(file)).digest('hex');
  const key = `${ev.agent_id || 'main'}|${path.resolve(file).toLowerCase()}`;
  const state = fs.existsSync(stateFile) ? JSON.parse(fs.readFileSync(stateFile, 'utf8')) : {};
  const seen = state[key];
  const now = Date.now();
  let deny = false;
  if (seen && seen.sha === sha && !(seen.blockedAt && now - seen.blockedAt < OVERRIDE_MS)) {
    deny = true;
    state[key] = { ...seen, blockedAt: now };
  } else {
    state[key] = { sha, at: now };
  }
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(stateFile, JSON.stringify(state));
  if (!deny) return;

  const at = new Date(seen.at).toTimeString().slice(0, 5);
  process.stdout.write(JSON.stringify({
    hookSpecificOutput: {
      hookEventName: 'PreToolUse',
      permissionDecision: 'deny',
      permissionDecisionReason:
        `${path.basename(file)} is byte-identical to the copy you read at ${at}; that image is still in your context. ` +
        'Use it, or run `vcheck <file>` to see only what changed. If the earlier read is genuinely gone from your ' +
        'context, repeat this Read within 2 minutes and it will go through.',
    },
  }));
});
