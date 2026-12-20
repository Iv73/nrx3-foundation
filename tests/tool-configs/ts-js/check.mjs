// nrx3 standards: proves the TS/JS tool configs (tool-configs/ts-js, react, angular).
// - good/: a realistic project; every tool must pass with zero findings.
// - bad/eslint/: each file states on its first line the ESLint rules it must trigger, `// expect: rule-a, rule-b`;
//   ESLint must report exactly those rules for that file, no fewer, no more.
// - bad/<tool>/<case>/: files laid over a copy of good/, plus case.json {"run": [tool, ...args], "expect": [text]};
//   the tool must fail and print every expected text.
// - the rules the kit's config turns on for a source file must match template/claude/nrx3-standards/eslint-rules.json,
//   which the stop hook uses to find kit rules a project's own ESLint config lacks (AG-36); --write-rules rewrites it.
// Usage: node check.mjs [--work <dir>] [--profile ts-js|react|angular]... [--write-rules] (default: every profile)
import { spawnSync } from 'node:child_process';
import {
  cpSync,
  existsSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  rmSync,
  statSync,
  writeFileSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const kit = resolve(here, '../../../tool-configs');
const args = process.argv.slice(2);
const option = (name) => {
  const index = args.indexOf(name);
  return index === -1 ? undefined : args[index + 1];
};
const work = resolve(option('--work') ?? join(tmpdir(), 'nrx3-toolcfg-ts-js'));
const profiles = args.flatMap((arg, i) =>
  args[i - 1] === '--profile' ? [arg] : [],
);

/** Each profile: its fixtures folder, and the kit files copied into the fixture project (source -> name). */
const PROFILES = {
  'ts-js': { fixtures: here, eslint: 'ts-js/eslint.config.mjs' },
  react: {
    fixtures: resolve(here, '../react'),
    eslint: 'react/eslint.config.mjs',
  },
  angular: {
    fixtures: resolve(here, '../angular'),
    eslint: 'angular/eslint.config.mjs',
  },
};
const SHARED = {
  'ts-js/knip.jsonc': 'knip.jsonc',
  'ts-js/.jscpd.json': '.jscpd.json',
  'ts-js/.dependency-cruiser.cjs': '.dependency-cruiser.cjs',
  'ts-js/tsconfig.nrx3.json': 'tsconfig.nrx3.json',
  'prettier/.prettierrc.json': '.prettierrc.json',
};

let failures = 0;
const fail = (message) => {
  failures += 1;
  console.log(`  FAIL ${message}`);
};

function run(cwd, tool, toolArgs) {
  const bin = join(work, 'node_modules', '.bin', tool);
  const started = performance.now();
  // One command line: the .bin shims are .cmd files on Windows, which only a shell runs.
  const command = [bin, ...toolArgs].map((part) => `"${part}"`).join(' ');
  const result = spawnSync(command, { cwd, shell: true, encoding: 'utf8' });
  const seconds = ((performance.now() - started) / 1000).toFixed(1);
  return {
    code: result.status,
    out: `${result.stdout}${result.stderr}`,
    seconds,
  };
}

function install() {
  mkdirSync(work, { recursive: true });
  const wanted = readFileSync(join(here, 'package.json'), 'utf8');
  const current = existsSync(join(work, 'package.json'))
    ? readFileSync(join(work, 'package.json'), 'utf8')
    : '';
  if (wanted !== current || !existsSync(join(work, 'node_modules'))) {
    writeFileSync(join(work, 'package.json'), wanted);
    console.log(`npm install in ${work}`);
    const result = spawnSync('npm install --no-audit --no-fund', {
      cwd: work,
      shell: true,
      stdio: 'inherit',
    });
    if (result.status !== 0) {
      throw new Error('npm install failed');
    }
  }
}

function project(profile, name, overlay) {
  const target = join(work, profile, name);
  rmSync(target, { recursive: true, force: true });
  cpSync(join(PROFILES[profile].fixtures, 'good'), target, { recursive: true });
  for (const [source, file] of Object.entries({
    ...SHARED,
    [PROFILES[profile].eslint]: 'eslint.config.mjs',
  })) {
    cpSync(join(kit, source), join(target, file));
  }
  if (overlay) {
    cpSync(overlay, target, { recursive: true });
    rmSync(join(target, 'case.json'), { force: true });
  }
  return target;
}

function filesUnder(dir) {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    return statSync(path).isDirectory() ? filesUnder(path) : [path];
  });
}

/** The commands every good project must pass, in the order the stop hook and CI would run them. */
const GOOD_RUNS = [
  ['eslint', ['.', '--max-warnings=0']],
  ['tsc', ['--noEmit', '-p', 'tsconfig.json']],
  ['prettier', ['--check', '.']],
  ['knip', []],
  ['jscpd', []],
  ['depcruise', ['src', '--config', '.dependency-cruiser.cjs']],
];

const RULES_FILE = resolve(
  here,
  '../../../template/claude/nrx3-standards/eslint-rules.json',
);
const rulesList = existsSync(RULES_FILE)
  ? JSON.parse(readFileSync(RULES_FILE, 'utf8'))
  : {};
/** The file kinds the hook compares: a source file, and a component file where the profile has one. */
const PROBES = { 'ts-js': ['ts'], react: ['ts', 'tsx'], angular: ['ts'] };

/** The rules the kit's config turns on, as errors, for a source file of each kind. */
function checkRules(profile, dir) {
  const found = {};
  for (const kind of PROBES[profile]) {
    const { code, out } = run(dir, 'eslint', [
      '--print-config',
      `src/nrx3-rule-probe.${kind}`,
    ]);
    if (code !== 0) {
      fail(`eslint --print-config (${kind}) exited ${String(code)}\n${out}`);
      return;
    }
    const rules = JSON.parse(out.slice(out.indexOf('{'))).rules ?? {};
    found[kind] = Object.entries(rules)
      .filter(([, value]) =>
        [2, 'error'].includes(Array.isArray(value) ? value[0] : value),
      )
      .map(([name]) => name)
      .sort();
  }
  if (args.includes('--write-rules')) {
    rulesList[profile] = found;
    writeFileSync(RULES_FILE, `${JSON.stringify(rulesList, null, 2)}\n`);
    console.log(`  ok   eslint-rules.json written (${profile})`);
  } else if (JSON.stringify(rulesList[profile]) === JSON.stringify(found)) {
    console.log(`  ok   eslint-rules.json matches the config (${profile})`);
  } else {
    fail(
      `eslint-rules.json is out of step with ${PROFILES[profile].eslint}: run with --write-rules`,
    );
  }
}

function checkGood(profile) {
  console.log(`[${profile}] good/`);
  const dir = project(profile, 'good');
  checkRules(profile, dir);
  for (const [tool, toolArgs] of GOOD_RUNS) {
    const { code, out, seconds } = run(dir, tool, toolArgs);
    if (code === 0) {
      console.log(`  ok   ${tool} ${toolArgs.join(' ')} (${seconds} s)`);
    } else {
      fail(`${tool} ${toolArgs.join(' ')} exited ${String(code)}\n${out}`);
    }
  }
}

function checkBadEslint(profile) {
  const bad = join(PROFILES[profile].fixtures, 'bad', 'eslint');
  if (!existsSync(bad)) {
    return;
  }
  console.log(`[${profile}] bad/eslint/`);
  const dir = project(profile, 'bad-eslint', bad);
  const files = filesUnder(bad).map((file) =>
    relative(bad, file).replaceAll('\\', '/'),
  );
  const { out } = run(dir, 'eslint', ['--format', 'json', ...files]);
  const results = JSON.parse(out.slice(out.indexOf('[')));
  for (const file of files) {
    const header = readFileSync(join(bad, file), 'utf8').split('\n')[0] ?? '';
    const expected = new Set(
      (header.match(/expect:\s*(.*?)\s*(?:-->)?\s*$/)?.[1] ?? '')
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean),
    );
    const result = results.find((r) =>
      r.filePath.replaceAll('\\', '/').endsWith(file),
    );
    const found = new Set(
      (result?.messages ?? []).map(
        (m) =>
          m.ruleId ??
          (/^Unused \S+ directive/.test(m.message)
            ? 'unused-disable-directive'
            : `parse: ${m.message}`),
      ),
    );
    const missing = [...expected].filter((rule) => !found.has(rule));
    const extra = [...found].filter((rule) => !expected.has(rule));
    if (expected.size === 0) {
      fail(`${file}: no "// expect:" header`);
    } else if (missing.length > 0 || extra.length > 0) {
      fail(
        `${file}: missing [${missing.join(', ')}] extra [${extra.join(', ')}]`,
      );
    } else {
      console.log(`  ok   ${file}: ${[...expected].join(', ')}`);
    }
  }
}

function checkBadTools(profile) {
  const bad = join(PROFILES[profile].fixtures, 'bad');
  if (!existsSync(bad)) {
    return;
  }
  for (const tool of readdirSync(bad).filter((name) => name !== 'eslint')) {
    for (const name of readdirSync(join(bad, tool))) {
      const overlay = join(bad, tool, name);
      const spec = JSON.parse(readFileSync(join(overlay, 'case.json'), 'utf8'));
      const dir = project(profile, `bad-${tool}-${name}`, overlay);
      const [command, ...commandArgs] = spec.run;
      const { code, out } = run(dir, command, commandArgs);
      const missing = spec.expect.filter((text) => !out.includes(text));
      if (code === 0) {
        fail(`bad/${tool}/${name}: ${command} passed\n${out}`);
      } else if (missing.length > 0) {
        fail(
          `bad/${tool}/${name}: output lacks ${JSON.stringify(missing)}\n${out}`,
        );
      } else {
        console.log(
          `  ok   bad/${tool}/${name}: ${command} failed with ${spec.expect.join(' | ')}`,
        );
      }
    }
  }
}

install();
for (const profile of profiles.length > 0 ? profiles : Object.keys(PROFILES)) {
  if (!existsSync(join(PROFILES[profile].fixtures, 'good'))) {
    console.log(`[${profile}] no fixtures, skipped`);
    continue;
  }
  checkGood(profile);
  checkBadEslint(profile);
  checkBadTools(profile);
}
console.log(
  failures === 0 ? 'ALL CHECKS PASSED' : `${String(failures)} CHECK(S) FAILED`,
);
process.exitCode = failures === 0 ? 0 : 1;
