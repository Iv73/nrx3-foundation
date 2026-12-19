// Expect: S1481, IDE0059 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG16UnusedLocal
{
    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Trimmed text.</returns>
    public static string Trimmed(string text)
    {
        int length = text.Length;
        return text.Trim();
    }
}
