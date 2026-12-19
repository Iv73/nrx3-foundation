// Expect: S1172, IDE0060 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG16UnusedPrivateParameter
{
    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Trimmed text.</returns>
    public static string Clean(string text) => Trim(text, ' ');

    private static string Trim(string text, char separator) => text.Trim();
}
