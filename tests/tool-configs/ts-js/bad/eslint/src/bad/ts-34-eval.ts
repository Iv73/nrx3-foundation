// expect: no-eval, no-new-func, no-debugger, @typescript-eslint/no-implied-eval
export function run(code: string): unknown {
  debugger;
  const compiled = new Function(code);
  return [eval(code), compiled];
}
