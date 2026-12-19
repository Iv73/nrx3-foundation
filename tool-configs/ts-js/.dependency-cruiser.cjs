// @ts-check
// nrx3 standards: dependency-cruiser, the project's architecture checked on every import.
// Run: npx depcruise src --config .dependency-cruiser.cjs (add every source folder: src e2e apps packages...).
// Every rule is an error. The base rules hold for any project; the project adds its layer rules from its ADRs in the
// TEMPLATE section at the end of `forbidden`.

/** Files that are loaded by a tool, not imported: they may have no importer. */
const TOOL_LOADED =
  '(^|/)[^/]+\\.config\\.[cm]?[jt]s$|\\.d\\.ts$|(^|/)(main|index)\\.[cm]?[jt]sx?$';
const TEST_FILE = '\\.(test|spec)\\.[cm]?[jt]sx?$|(^|/)(e2e|__tests__)/';

/** @type {import('dependency-cruiser').IConfiguration} */
module.exports = {
  forbidden: [
    {
      name: 'no-circular',
      comment: 'TS-06: no import cycle between modules.',
      severity: 'error',
      from: {},
      to: { circular: true },
    },
    {
      name: 'no-orphans',
      comment:
        'AG-16: a module nobody imports and that imports nothing is dead (tests and tool-loaded files aside).',
      severity: 'error',
      from: { orphan: true, pathNot: [TOOL_LOADED, TEST_FILE] },
      to: {},
    },
    {
      name: 'not-to-unresolvable',
      comment: 'An import that resolves to nothing is a bug.',
      severity: 'error',
      from: {},
      to: { couldNotResolve: true },
    },
    {
      name: 'no-non-package-json',
      comment:
        'Every imported package is declared in package.json (no phantom dependency).',
      severity: 'error',
      from: {},
      to: { dependencyTypes: ['npm-no-pkg', 'npm-unknown'] },
    },
    {
      name: 'not-to-dev-dep',
      comment:
        'Production code does not import a devDependency (tests and tool files may).',
      severity: 'error',
      from: {
        path: '^(src|apps|packages)/',
        pathNot: [TEST_FILE, TOOL_LOADED],
      },
      to: {
        dependencyTypes: ['npm-dev'],
        dependencyTypesNot: ['type-only'],
        pathNot: ['node_modules/@types/'],
      },
    },
    {
      name: 'not-to-test',
      comment: 'Production code does not import test code.',
      severity: 'error',
      from: { pathNot: TEST_FILE },
      to: { path: TEST_FILE },
    },

    // ---------------------------------------------------------------------------------------------------------------
    // TEMPLATE: the project's layer rules, one per constraint of its ADRs. Copy, uncomment, adapt the paths, and name
    // the ADR in `comment`. Example for presentation -> application -> domain <- infrastructure (CQ-35, CQ-25):
    //
    // {
    //   name: 'presentation-not-infrastructure',
    //   comment: 'ADR 0003: the UI reaches data through the application layer, never an adapter.',
    //   severity: 'error',
    //   from: { path: '^src/presentation/' },
    //   to: { path: '^src/infrastructure/' },
    // },
    // {
    //   name: 'domain-alone',
    //   comment: 'ADR 0004: business rules import nothing outside the domain (no framework, no I/O).',
    //   severity: 'error',
    //   from: { path: '^src/domain/', pathNot: TEST_FILE },
    //   to: { pathNot: '^src/domain/' },
    // },
    // {
    //   name: 'application-not-presentation',
    //   comment: 'ADR 0003: a use case does not know the UI.',
    //   severity: 'error',
    //   from: { path: '^src/application/' },
    //   to: { path: '^src/presentation/' },
    // },
    // ---------------------------------------------------------------------------------------------------------------
  ],
  options: {
    doNotFollow: { path: 'node_modules' },
    exclude: { path: '(^|/)(node_modules|dist|build|coverage)/' },
    tsPreCompilationDeps: true, // type-only imports count: a cycle through types is still a cycle
    tsConfig: { fileName: 'tsconfig.json' },
    enhancedResolveOptions: {
      exportsFields: ['exports'],
      conditionNames: ['import', 'require', 'node', 'default', 'types'],
      mainFields: ['module', 'main', 'types', 'typings'],
    },
    skipAnalysisNotInRules: true,
  },
};
