// Expect: S125 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG16CommentedOutCode
{
    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Length.</returns>
    public static int Length(string text)
    {
        // int old = text.Trim().Length;
        // return old;
        return text.Length;
    }
}
