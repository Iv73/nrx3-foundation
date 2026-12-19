// Expect: S8969 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG16UnnecessaryNullForgiving
{
    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Length.</returns>
    public static int Length(string text) => text!.Length;
}
