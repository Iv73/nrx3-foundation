// expect: preserve-caught-error
export function parse(text: string): unknown {
  try {
    return JSON.parse(text);
  } catch (error) {
    console.error(error);
    throw new Error('Invalid JSON');
  }
}
