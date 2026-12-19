// expect: no-unreachable
export function answer(): string {
  return 'yes';
  console.info('never runs');
}
