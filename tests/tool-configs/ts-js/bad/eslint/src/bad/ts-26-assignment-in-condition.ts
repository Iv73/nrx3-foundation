// expect: no-cond-assign
export function words(text: string): string[] {
  const pattern = /\w+/g;
  const found: string[] = [];
  let match: RegExpExecArray | null;
  while ((match = pattern.exec(text))) {
    found.push(match[0]);
  }
  return found;
}
