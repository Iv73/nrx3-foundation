// expect: unused-disable-directive
export function trimmed(text: string): string {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any -- left over from an older version
  return text.trim();
}
