// expect: nrx3/no-magic-numbers
export function retryOptions(): { attempts: number } {
  return { attempts: 5 };
}
