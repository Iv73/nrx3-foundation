// Expect: S4144 (CQ-23)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CQ23IdenticalMethods
{
    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Normalized text.</returns>
    public static string NormalizeName(string text)
    {
        string trimmed = text.Trim();
        return trimmed.ToUpperInvariant();
    }

    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Normalized text.</returns>
    public static string NormalizeCity(string text)
    {
        string trimmed = text.Trim();
        return trimmed.ToUpperInvariant();
    }
}
