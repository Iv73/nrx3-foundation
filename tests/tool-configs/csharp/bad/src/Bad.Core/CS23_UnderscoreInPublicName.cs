// Expect: CA1707 (CS-23)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS23UnderscoreInPublicName
{
    /// <summary>Fixture.</summary>
    /// <param name="value">Value.</param>
    /// <returns>Doubled value.</returns>
    public static int Compute_Value(int value) => value + value;
}
