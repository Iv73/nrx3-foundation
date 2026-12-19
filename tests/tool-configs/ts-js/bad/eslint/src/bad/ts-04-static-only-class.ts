// expect: @typescript-eslint/no-extraneous-class
export class StringTools {
  public static shout(text: string): string {
    return text.toUpperCase();
  }
}
