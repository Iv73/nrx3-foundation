// Expect: CA1823, IDE0051 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public sealed class AG16UnusedPrivateField
{
    private readonly string _label = "unused";

    /// <summary>Fixture.</summary>
    /// <param name="value">Value.</param>
    /// <returns>Doubled value.</returns>
    public static int Twice(int value) => value + value;
}
