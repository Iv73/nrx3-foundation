// Expect: IDE1006 (CS-23)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS23MethodNotPascalCase
{
    /// <summary>Fixture.</summary>
    /// <param name="value">Value.</param>
    /// <returns>Doubled value.</returns>
    public static int computeValue(int value) => value + value;
}
