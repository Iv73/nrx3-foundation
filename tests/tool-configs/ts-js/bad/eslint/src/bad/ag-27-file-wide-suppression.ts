// expect: @eslint-community/eslint-comments/no-unlimited-disable, @eslint-community/eslint-comments/disable-enable-pair, unused-disable-directive
/* eslint-disable -- legacy file */
export function parse(text: string): string {
  return text.trim();
}
