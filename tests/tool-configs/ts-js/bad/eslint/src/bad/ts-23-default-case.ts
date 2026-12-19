// expect: default-case
export function label(code: string): string {
  switch (code) {
    case 'a':
      return 'Alpha';
    // no default
  }
  return 'Unknown';
}
