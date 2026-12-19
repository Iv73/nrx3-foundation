// Expect: IDE1006 (CS-25)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS25ParameterNaming
{
    /// <summary>Fixture.</summary>
    /// <param name="Text">Text.</param>
    /// <returns>Length.</returns>
    public static int Length(string Text)
    {
        ArgumentNullException.ThrowIfNull(Text);
        int TextLength = Text.Length;
        return TextLength;
    }
}
