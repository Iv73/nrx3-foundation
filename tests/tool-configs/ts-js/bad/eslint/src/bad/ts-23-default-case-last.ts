// expect: default-case-last
export function label(code: string): string {
  switch (code) {
    default:
      return 'Unknown';
    case 'a':
      return 'Alpha';
  }
}
