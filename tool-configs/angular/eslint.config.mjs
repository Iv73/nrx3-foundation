// @ts-check
// nrx3 standards: ESLint flat config for Angular projects. It replaces the eslint.config.js that `ng add angular-eslint`
// generates. Same as tool-configs/ts-js/eslint.config.mjs plus the Angular blocks at the end (NG-xx): keep both in step.
//
// Every rule below is an error. A warning never blocks anything (the stop hook reads the exit code), so the presets
// that ship warnings are raised to errors by `asErrors`. Each kit rule ID is written next to the rule that enforces it.
// Rules of the kit that no tool can check stay for review (tests/tool-configs/ts-js/README.md lists them).
//
// Install (exact versions verified together):
//   npm install --save-dev --save-exact eslint@10.17.0 @eslint/js@10.0.1 typescript@6.0.3 typescript-eslint@8.76.0 \
//     eslint-plugin-import-x@4.20.3 eslint-import-resolver-typescript@4.4.6 \
//     @eslint-community/eslint-plugin-eslint-comments@4.8.1 @vitest/eslint-plugin@1.6.28 \
//     eslint-plugin-playwright@2.12.3 globals@17.15.0 prettier@3.10.3 angular-eslint@22.8.0
// typescript-eslint 8.76 supports TypeScript >=4.8.4 <6.1.0: do not install TypeScript 7 with it.
//
// Project knobs: the file globs just below (tests, end-to-end tests, files that must export a default value).
import js from '@eslint/js';
import comments from '@eslint-community/eslint-plugin-eslint-comments/configs';
import vitest from '@vitest/eslint-plugin';
import { createTypeScriptImportResolver } from 'eslint-import-resolver-typescript';
import angular from 'angular-eslint';
import { importX } from 'eslint-plugin-import-x';
import playwright from 'eslint-plugin-playwright';
import { defineConfig, globalIgnores } from 'eslint/config';
import globals from 'globals';
import tseslint from 'typescript-eslint';

const CODE_FILES = ['**/*.{ts,tsx,mts,cts,js,jsx,mjs,cjs}'];
const JS_FILES = ['**/*.{js,jsx,mjs,cjs}'];
/** End-to-end tests (Playwright). */
const E2E_FILES = ['**/e2e/**/*.{ts,js}'];
/** Unit and integration tests (Vitest). */
const UNIT_TEST_FILES = [
  '**/*.{test,spec}.{ts,tsx,mts,cts,js,jsx,mjs,cjs}',
  '**/__tests__/**/*.{ts,tsx,js,jsx}',
];
/** Files a tool loads through their default export (TS-02 exception). Add framework files here (pages, routes). */
const DEFAULT_EXPORT_FILES = [
  '**/*.config.{ts,mts,cts,js,mjs,cjs}',
  '**/*.d.ts',
];

/** NG-09: the application's selector prefix (angular.json "prefix"). */
const SELECTOR_PREFIX = 'app';

/** CQ-02: HTTP status codes are names in their own right, the same in every API and every test. */
// prettier-ignore
const HTTP_STATUS_CODES = [200, 201, 202, 204, 301, 302, 304, 400, 401, 403, 404, 405, 409, 410, 412, 413, 415, 422,
  429, 500, 502, 503, 504];
/** CQ-33: one behaviour per test. Raise only with a written reason. */
const MAX_UNIT_EXPECTS = 3;
const MAX_E2E_EXPECTS = 5;
/** Vitest takes a message as the second argument of `expect`. */
const MAX_EXPECT_ARGS = 2;
/** CQ-08, CQ-10, CQ-11: the thresholds of the kit's Rust config (clippy.toml, Clippy's default for parameters). */
const MAX_PARAMS = 7;
const MAX_DEPTH = 4;
const MAX_FUNCTION_LINES = 60;
/** CQ-11 in JSX files: formatted markup takes a line per attribute, so components get more room (kit choice). */
const MAX_COMPONENT_LINES = 100;
// CQ-33: a title that joins a second action ("returns the total and logs it") names two tests. A bare "and" is not
// refused: "a date and time" is one thing. Add the verbs your titles use, and those of the tests' language.
// prettier-ignore
const TEST_VERBS = [
  'accepts', 'adds', 'allows', 'applies', 'asks', 'blocks', 'builds', 'calls', 'cancels', 'changes',
  'clears', 'closes', 'computes', 'creates', 'deletes', 'disables', 'displays', 'emits', 'enables', 'fails',
  'fetches', 'finds', 'hides', 'ignores', 'keeps', 'loads', 'logs', 'marks', 'moves', 'navigates',
  'notifies', 'opens', 'parses', 'redirects', 'refuses', 'rejects', 'removes', 'renders', 'resets',
  'resolves', 'retries', 'returns', 'saves', 'sends', 'sets', 'shows', 'sorts', 'starts', 'stops', 'stores',
  'submits', 'throws', 'updates', 'validates', 'writes',
];
const ONE_BEHAVIOUR_TITLE = [
  `\\band\\s+(?:also\\s+|then\\s+)?(?:${TEST_VERBS.join('|')})\\b`,
  'One behaviour per test (CQ-33): split the test, or name its single behaviour.',
];

/** Raises every rule a preset sets to "warn" to "error" (a warning blocks nothing). */
function asErrors(configs) {
  const raise = (level) =>
    level === 'warn' || level === 1
      ? 'error'
      : Array.isArray(level) && (level[0] === 'warn' || level[0] === 1)
        ? ['error', ...level.slice(1)]
        : level;
  return configs.map((config) =>
    config.rules
      ? {
          ...config,
          rules: Object.fromEntries(
            Object.entries(config.rules).map(([name, level]) => [
              name,
              raise(level),
            ]),
          ),
        }
      : config,
  );
}

// CQ-02: `no-magic-numbers` of typescript-eslint, plus what names a number just as well as `const LIMIT = 10`:
// - a module-level `const` built of numbers: `const WINDOW_MS = 10 * 60_000`, `const SIZES = [8, 16] as const`;
// - in a test, the value a matcher expects (`expect(total(order)).toBe(42)`), the arguments of the expected call
//   (`expect(add(2, 3))`) and the table of a parameterised test (`it.each([...])`), whose title names each column.
// Unlike the base rule, it also checks numbers in JSX: `<textarea maxLength={280} />` hides a business value.
const CONSTANT_PARTS = new Set([
  'BinaryExpression',
  'UnaryExpression',
  'ArrayExpression',
  'ObjectExpression',
  'Property',
  'TSAsExpression',
  'TSSatisfiesExpression',
  'NewExpression',
]);
const TEST_FILE = /\.(test|spec)\.[cm]?[jt]sx?$|[\\/](e2e|__tests__)[\\/]/;

function definesModuleConstant(node) {
  let current = node.parent;
  while (current && CONSTANT_PARTS.has(current.type)) {
    current = current.parent;
  }
  const declaration =
    current?.type === 'VariableDeclarator' ? current.parent : undefined;
  const owner = declaration?.parent;
  return (
    declaration?.kind === 'const' &&
    (owner?.type === 'Program' ||
      (owner?.type === 'ExportNamedDeclaration' &&
        owner.parent.type === 'Program'))
  );
}

function isExpectChain(call) {
  let target = call.callee;
  while (
    target.type === 'MemberExpression' ||
    target.type === 'CallExpression'
  ) {
    target = target.type === 'MemberExpression' ? target.object : target.callee;
  }
  return target.type === 'Identifier' && target.name === 'expect';
}

function isNamedByTest(node) {
  for (let current = node.parent; current; current = current.parent) {
    if (current.type !== 'CallExpression') {
      continue;
    }
    const { callee } = current;
    const isEachTable =
      callee.type === 'MemberExpression' &&
      callee.property.type === 'Identifier' &&
      callee.property.name === 'each';
    if (isEachTable || isExpectChain(current)) {
      return true;
    }
  }
  return false;
}

const baseMagicNumbers = tseslint.plugin.rules['no-magic-numbers'];
const noMagicNumbers = {
  meta: {
    ...baseMagicNumbers.meta,
    docs: { description: 'Numbers are named constants (CQ-02).' },
  },
  create(context) {
    const isTest = TEST_FILE.test(context.filename);
    const filtered = Object.create(context, {
      report: {
        value(descriptor) {
          if (
            definesModuleConstant(descriptor.node) ||
            (isTest && isNamedByTest(descriptor.node))
          ) {
            return;
          }
          context.report(descriptor);
        },
      },
    });
    const ignored = new Set(context.options[0]?.ignore ?? []);
    /** The base rule lets every number through in JSX (`maxLength={280}`); this one does not. */
    function checkJsxNumber(literal) {
      const negated = literal.parent.type === 'UnaryExpression';
      const value = negated ? -literal.value : literal.value;
      if (
        typeof literal.value !== 'number' ||
        ignored.has(value) ||
        (isTest && isNamedByTest(literal))
      ) {
        return;
      }
      context.report({
        node: literal,
        messageId: 'noMagic',
        data: { raw: negated ? `-${literal.raw}` : literal.raw },
      });
    }
    return {
      ...baseMagicNumbers.create(filtered),
      'JSXExpressionContainer > Literal': checkJsxNumber,
      "JSXExpressionContainer > UnaryExpression[operator='-'] > Literal":
        checkJsxNumber,
    };
  },
};

const RESTRICTED_SYNTAX = [
  {
    selector:
      'PropertyDefinition > PrivateIdentifier, MethodDefinition > PrivateIdentifier',
    message: 'Use TypeScript `private`, not a #private field (TS-12).',
  },
  {
    selector: 'TSEnumDeclaration[const=true]',
    message: 'No `const enum` (TS-32).',
  },
  {
    selector:
      ':matches(MethodDefinition, PropertyDefinition)[static=true] ThisExpression, StaticBlock ThisExpression',
    message: 'No `this` in a static context; name the class (TS-14).',
  },
  {
    // An error class (Error, TypeError, HttpError) called without `new`; a factory (buildError()) is a function.
    selector:
      'ThrowStatement > CallExpression[callee.name=/^([A-Z][A-Za-z0-9]*)?Error$/]',
    message: 'Create the error with `new` (TS-24).',
  },
];
// CQ-17: a test fails on a missing value; it never replaces it with a made-up one.
const RESTRICTED_TEST_SYNTAX = [
  {
    // A made-up fallback: a literal (except null, which says "absent"), a text, a list, an object or a variable.
    // A computed fallback (a call, a property) invents nothing and stays allowed.
    selector:
      "LogicalExpression[operator='??'] > :matches(Literal[raw!='null'], TemplateLiteral, ArrayExpression, " +
      "ObjectExpression, Identifier[name!='undefined']).right",
    message: 'A test fails on a missing value instead of replacing it (CQ-17).',
  },
  {
    selector: "AssignmentExpression[operator='??=']",
    message: 'A test fails on a missing value instead of replacing it (CQ-17).',
  },
];

export default defineConfig([
  globalIgnores([
    '**/node_modules/',
    '**/dist/',
    '**/build/',
    '**/coverage/',
    '**/.angular/',
    '**/playwright-report/',
    '**/test-results/',
  ]),
  {
    linterOptions: {
      reportUnusedDisableDirectives: 'error', // AG-16, AG-27: a suppression that silences nothing is dead code
      reportUnusedInlineConfigs: 'error', // AG-27
    },
  },
  {
    files: CODE_FILES,
    extends: [
      js.configs.recommended,
      ...asErrors(tseslint.configs.strictTypeChecked),
      comments.recommended, // AG-27: no file-wide suppression, every disable has its matching enable
      // Without these settings import-x reads only .js files and import-x/no-cycle finds no cycle in TypeScript.
      importX.flatConfigs.typescript,
    ],
    plugins: {
      'import-x': importX,
      nrx3: { rules: { 'no-magic-numbers': noMagicNumbers } },
    },
    languageOptions: {
      parserOptions: {
        projectService: true,
        tsconfigRootDir: import.meta.dirname,
      },
    },
    settings: {
      'import-x/resolver-next': [createTypeScriptImportResolver()],
    },
    rules: {
      // Modules, imports, exports
      '@typescript-eslint/no-namespace': 'error', // TS-01
      'import-x/no-default-export': 'error', // TS-02
      'import-x/no-mutable-exports': 'error', // TS-03 (unused exports: knip)
      '@typescript-eslint/no-extraneous-class': 'error', // TS-04
      '@typescript-eslint/consistent-type-imports': 'error', // TS-05
      '@typescript-eslint/consistent-type-exports': 'error', // TS-05
      '@typescript-eslint/no-import-type-side-effects': 'error', // TS-05
      'import-x/no-cycle': 'error', // TS-06 (dependency-cruiser checks it too, on the whole project)
      // Variables and literals
      'no-var': 'error', // TS-07
      'prefer-const': 'error', // TS-07
      'one-var': ['error', 'never'], // TS-07
      '@typescript-eslint/no-array-constructor': 'error', // TS-08
      'no-object-constructor': 'error', // TS-08
      'guard-for-in': 'error', // TS-09
      'prefer-template': 'error', // TS-10 (quotes and semicolons, TS-10 and TS-11: Prettier)
      'no-multi-str': 'error', // TS-10
      // Classes and functions
      'no-restricted-syntax': ['error', ...RESTRICTED_SYNTAX], // TS-12, TS-14, TS-24, TS-32
      '@typescript-eslint/prefer-readonly': 'error', // TS-12
      '@typescript-eslint/no-useless-constructor': 'error', // TS-13
      'no-extend-native': 'error', // TS-15
      'no-proto': 'error', // TS-15
      'prefer-arrow-callback': 'error', // TS-16
      'prefer-rest-params': 'error', // TS-20
      // Routine shape (tests are exempt from the length limit below: a describe block is not a routine)
      '@typescript-eslint/max-params': ['error', { max: MAX_PARAMS }], // CQ-08
      'max-depth': ['error', MAX_DEPTH], // CQ-10: guard clauses instead of deep nesting
      'max-lines-per-function': [
        'error',
        { max: MAX_FUNCTION_LINES, skipBlankLines: true, skipComments: true },
      ], // CQ-11
      // Control flow and errors
      curly: ['error', 'all'], // TS-21
      eqeqeq: ['error', 'always'], // TS-22
      'default-case': ['error', { commentPattern: '^(?!)$' }], // TS-23: no comment can replace the default group
      'default-case-last': 'error', // TS-23
      '@typescript-eslint/only-throw-error': 'error', // TS-24
      'preserve-caught-error': ['error', { requireCatchParameter: true }], // TS-24: `cause` carries the caught error
      'no-empty': 'error', // TS-25: an empty catch needs a comment inside
      'no-extra-boolean-cast': ['error', { enforceForInnerExpressions: true }], // TS-26
      'no-cond-assign': ['error', 'always'], // TS-26
      // Type system
      '@typescript-eslint/no-explicit-any': 'error', // TS-27
      '@typescript-eslint/ban-ts-comment': [
        'error',
        {
          'ts-ignore': true,
          'ts-expect-error': true,
          'ts-nocheck': true,
          'ts-check': false,
        },
      ], // TS-28
      '@typescript-eslint/consistent-type-assertions': [
        'error',
        { assertionStyle: 'as', objectLiteralTypeAssertions: 'never' },
      ], // TS-29
      '@typescript-eslint/explicit-module-boundary-types': 'error', // TS-30
      '@typescript-eslint/consistent-type-definitions': ['error', 'interface'], // TS-31
      '@typescript-eslint/array-type': ['error', { default: 'array-simple' }], // TS-31
      '@typescript-eslint/no-wrapper-object-types': 'error', // TS-32
      '@typescript-eslint/no-empty-object-type': 'error', // TS-32
      // Disallowed
      'no-eval': 'error', // TS-34
      '@typescript-eslint/no-implied-eval': 'error', // TS-34
      'no-new-func': 'error', // TS-34
      'no-with': 'error', // TS-34
      'no-debugger': 'error', // TS-34
      // Names
      '@typescript-eslint/naming-convention': [
        'error',
        { selector: 'typeLike', format: ['StrictPascalCase'] },
        { selector: 'enumMember', format: ['UPPER_CASE'] },
        {
          selector: 'variable',
          format: ['strictCamelCase', 'UPPER_CASE', 'StrictPascalCase'],
        },
        {
          selector: 'function',
          format: ['strictCamelCase', 'StrictPascalCase'],
        },
        {
          selector: 'parameter',
          format: ['strictCamelCase'],
          leadingUnderscore: 'allow',
        },
        { selector: ['classMethod', 'accessor'], format: ['strictCamelCase'] },
        {
          selector: 'classProperty',
          format: ['strictCamelCase', 'UPPER_CASE'],
        },
      ], // TS-35: acronyms as words (strict formats refuse "loadHTTPUrl")
      // Code quality
      'nrx3/no-magic-numbers': [
        'error',
        {
          ignore: [-1, 0, 1, ...HTTP_STATUS_CODES],
          detectObjects: true,
          ignoreArrayIndexes: true,
          ignoreEnums: true,
          ignoreNumericLiteralTypes: true,
          ignoreReadonlyClassProperties: true,
          ignoreTypeIndexes: true,
        },
      ], // CQ-02
      '@typescript-eslint/no-unnecessary-condition': 'error', // CQ-17: a fallback on a value that cannot be absent
      // Two options of the strict preset relaxed: they refuse idiomatic, safe code (`${count} items`,
      // `onClick={() => setOpen(true)}`).
      '@typescript-eslint/restrict-template-expressions': [
        'error',
        { allowNumber: true },
      ],
      '@typescript-eslint/no-confusing-void-expression': [
        'error',
        { ignoreArrowShorthand: true },
      ],
      '@typescript-eslint/no-non-null-assertion': 'error', // CQ-17, TS-29
      '@typescript-eslint/no-unused-vars': [
        'error',
        { ignoreRestSiblings: true },
      ], // AG-16
      'no-unused-private-class-members': 'off', // replaced by the TypeScript version, which knows `private`
      '@typescript-eslint/no-unused-private-class-members': 'error', // AG-16
      'no-unreachable': 'error', // AG-16
      'no-warning-comments': [
        'error',
        { terms: ['todo', 'fixme', 'xxx', 'hack'] },
      ], // AG-26: no placeholder left
      '@eslint-community/eslint-comments/require-description': 'error', // AG-27: `-- reason` on every suppression
    },
  },
  {
    // Plain JavaScript has no type information and no type annotations. Its globals are Node's (tool and config
    // files); add globals.browser for JavaScript that runs in a page.
    files: JS_FILES,
    extends: [tseslint.configs.disableTypeChecked],
    languageOptions: { globals: globals.node },
    rules: {
      '@typescript-eslint/explicit-module-boundary-types': 'off',
      '@typescript-eslint/prefer-readonly': 'off',
      '@typescript-eslint/naming-convention': 'off',
    },
  },
  {
    files: ['**/*.cjs'],
    languageOptions: { sourceType: 'commonjs' },
  },
  {
    files: DEFAULT_EXPORT_FILES,
    rules: { 'import-x/no-default-export': 'off' }, // TS-02: the tool requires a default export
  },
  {
    files: ['**/*.{tsx,jsx}'],
    rules: {
      'max-lines-per-function': [
        'error',
        { max: MAX_COMPONENT_LINES, skipBlankLines: true, skipComments: true },
      ], // CQ-11
    },
  },
  {
    files: UNIT_TEST_FILES,
    ignores: E2E_FILES,
    extends: asErrors([vitest.configs.recommended]),
    rules: {
      'vitest/max-expects': ['error', { max: MAX_UNIT_EXPECTS }], // CQ-33
      'max-lines-per-function': 'off', // CQ-11 is about routines; describe blocks group tests
      'vitest/valid-title': [
        'error',
        {
          mustNotMatch: { it: ONE_BEHAVIOUR_TITLE, test: ONE_BEHAVIOUR_TITLE },
        },
      ], // CQ-33
      'vitest/valid-expect': ['error', { maxArgs: MAX_EXPECT_ARGS }],
      'vitest/no-conditional-in-test': 'error', // CQ-33
      'vitest/no-conditional-tests': 'error', // CQ-33
      'vitest/no-disabled-tests': 'error', // AG-26
      'vitest/warn-todo': 'error', // AG-26: no placeholder test
      'vitest/no-duplicate-hooks': 'error', // CQ-33 readable
      '@typescript-eslint/unbound-method': 'off', // replaced by the test-aware version below
      'vitest/unbound-method': 'error',
      'no-restricted-syntax': [
        'error',
        ...RESTRICTED_SYNTAX,
        ...RESTRICTED_TEST_SYNTAX,
      ], // CQ-17
    },
  },
  {
    files: E2E_FILES,
    extends: asErrors([playwright.configs['flat/recommended']]),
    rules: {
      'playwright/max-expects': ['error', { max: MAX_E2E_EXPECTS }], // CQ-33
      'max-lines-per-function': 'off', // CQ-11 is about routines; describe blocks group tests
      'playwright/valid-title': [
        'error',
        { mustNotMatch: { test: ONE_BEHAVIOUR_TITLE } },
      ], // CQ-33
      'playwright/no-skipped-test': 'error', // AG-26
      'no-restricted-syntax': [
        'error',
        ...RESTRICTED_SYNTAX,
        ...RESTRICTED_TEST_SYNTAX,
      ], // CQ-17
    },
  },
  {
    files: ['**/*.ts'],
    extends: asErrors(angular.configs.tsRecommended),
    processor: angular.processInlineTemplates,
    rules: {
      // An empty component, directive or service class is normal in Angular: the decorator carries it (TS-04).
      '@typescript-eslint/no-extraneous-class': [
        'error',
        { allowWithDecorator: true },
      ],
      '@angular-eslint/component-selector': [
        'error',
        { type: 'element', prefix: SELECTOR_PREFIX, style: 'kebab-case' },
      ], // NG-09
      '@angular-eslint/directive-selector': [
        'error',
        { type: 'attribute', prefix: SELECTOR_PREFIX, style: 'camelCase' },
      ], // NG-09
      // NG-08. Constructor injection also gets consistent-type-imports (TS-05), as the type checker sees the injected
      // class as a type only: fix both with inject(), never with `import type`, which breaks the injection.
      '@angular-eslint/prefer-inject': 'error',
      '@angular-eslint/inject-at-top': 'error', // NG-10
      '@angular-eslint/prefer-output-readonly': 'error', // NG-14
      // NG-14: input(), model(), output() and signal queries are readonly. Decorator inputs and queries stay
      // allowed, as the kit allows them.
      '@angular-eslint/prefer-signals': [
        'error',
        {
          preferReadonlySignalProperties: true,
          preferInputSignals: false,
          preferQuerySignals: false,
        },
      ],
      '@angular-eslint/use-lifecycle-interface': 'error', // NG-17
      '@angular-eslint/no-async-lifecycle-method': 'error', // NG-17
    },
  },
  {
    files: ['**/*.html'],
    // CQ-37: templateAccessibility checks text alternatives, labels, keyboard access and valid ARIA.
    extends: asErrors([
      ...angular.configs.templateRecommended,
      ...angular.configs.templateAccessibility,
    ]),
    rules: {
      '@angular-eslint/template/prefer-class-binding': 'error', // NG-15
      '@angular-eslint/template/prefer-style-binding': 'error', // NG-15
      '@angular-eslint/template/eqeqeq': 'error', // TS-22
      '@angular-eslint/template/no-any': 'error', // TS-27
      '@angular-eslint/template/no-non-null-assertion': 'error', // CQ-17, TS-29
    },
  },
]);
