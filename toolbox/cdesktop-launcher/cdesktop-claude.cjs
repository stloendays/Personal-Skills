'use strict';
// Reuse native rules and the original project's memory across worktrees.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const cp = require('node:child_process');
const home = os.homedir();
const claude = 'D:/Download/npm-global/node_modules/@anthropic-ai/claude-code/bin/claude.exe';
function git(args, cwd) {
  const r = cp.spawnSync('git', ['-C', cwd, ...args], { encoding: 'utf8', windowsHide: true, timeout: 3000 });
  return r.status === 0 ? r.stdout.trim() : null;
}
function slug(p) { return p.replace(/[^a-zA-Z0-9]/g, '-'); }
function findContext(cwd) {
  let project = git(['rev-parse', '--show-toplevel'], cwd) || cwd;
  const common = git(['rev-parse', '--path-format=absolute', '--git-common-dir'], cwd);
  if (common && path.basename(common).toLowerCase() === '.git') project = path.dirname(common);
  let memory = null;
  for (let dir = project; ; dir = path.dirname(dir)) {
    const candidate = path.join(home, '.claude', 'projects', slug(dir), 'memory');
    if (fs.existsSync(path.join(candidate, 'MEMORY.md'))) { memory = candidate; break; }
    const parent = path.dirname(dir);
    if (parent === dir || dir.toLowerCase() === home.toLowerCase()) break;
  }
  return { cwd, project, memory };
}
function buildArgs(args, context) {
  args = [...args];
  if (context.memory) {
    const i = args.indexOf('--settings');
    if (i >= 0 && args[i + 1]) {
      const original = args[i + 1];
      const settings = JSON.parse(original.trim().startsWith('{') ? original : fs.readFileSync(original, 'utf8').replace(/^\uFEFF/, ''));
      settings.autoMemoryDirectory = context.memory;
      args[i + 1] = JSON.stringify(settings);
    } else args.push('--settings', JSON.stringify({ autoMemoryDirectory: context.memory }));
  }
  const brief = [
    'cdesktop 本地上下文：当前工作目录=' + context.cwd + '；原项目=' + context.project + '。',
    context.memory ? '复用已有项目记忆：' + path.join(context.memory, 'MEMORY.md') + '。' : '优先使用当前项目已有的规则、状态和原生自动记忆。',
    '保留 Claude 原生 CLAUDE.md 和自动记忆加载。首次处理任务时确认最近的 AGENTS.md、CLAUDE.md 与 PROJECT_STATE.md；已在上下文中的内容不要重复读取。',
    '跨工具背景仅在相关时查询 ~/.ai-shared/PROJECT_INDEX.md，再定向读取对应文件。先搜关键词再读必要段落，不批量加载所有记忆、历史会话或整个项目；当前文件和 Git 状态优先于旧记忆。',
    '工作树使用当前目录文件；原项目仅作规则和记忆参考。除用户明确要求记住外，不额外维护重复的全局记忆。'
  ].join('\n');
  const i = args.indexOf('--append-system-prompt');
  if (i >= 0 && args[i + 1]) args[i + 1] += '\n' + brief;
  else args.push('--append-system-prompt', brief);
  return args;
}
if (require.main === module) {
  try {
    const context = findContext(process.cwd());
    if (process.argv[2] === '--cdesktop-context-check') {
      console.log(JSON.stringify({ ...context, extraPromptChars: buildArgs([], context).at(-1).length, claudeExists: fs.existsSync(claude) }, null, 2));
    } else {
      const child = cp.spawn(claude, buildArgs(process.argv.slice(2), context), { stdio: 'inherit', windowsHide: true, env: process.env });
      child.on('error', e => { console.error('[cdesktop Claude] ' + e.message); process.exitCode = 1; });
      child.on('exit', code => { process.exitCode = code ?? 1; });
      for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => child.kill(signal));
    }
  } catch (e) { console.error('[cdesktop Claude] ' + e.message); process.exitCode = 1; }
}
module.exports = { findContext, buildArgs, slug };
