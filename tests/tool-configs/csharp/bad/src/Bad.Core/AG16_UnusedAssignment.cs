// Expect: IDE0059 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG16UnusedAssignment
{
    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Length.</returns>
    public static int Length(string text)
    {
        int length = 0;
        length = text.Length;
        return length;
    }
}
