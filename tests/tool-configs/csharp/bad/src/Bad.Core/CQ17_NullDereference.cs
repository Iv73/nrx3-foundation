// Expect: CS8602 (CQ-17)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CQ17NullDereference
{
    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Length.</returns>
    public static int Length(string? text) => text.Length;
}
