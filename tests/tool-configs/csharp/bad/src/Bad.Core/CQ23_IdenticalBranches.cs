// Expect: S1871 (CQ-23)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CQ23IdenticalBranches
{
    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Label.</returns>
    public static string Label(string text)
    {
        if (text.StartsWith('a'))
        {
            string upper = text.ToUpperInvariant();
            return upper.Trim();
        }
        else if (text.StartsWith('b'))
        {
            string upper = text.ToUpperInvariant();
            return upper.Trim();
        }

        return text;
    }
}
