// Expect: IDE0060 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG16UnusedParameter
{
    /// <summary>Fixture.</summary>
    /// <param name="value">Value.</param>
    /// <param name="unused">Unused.</param>
    /// <returns>The value.</returns>
    public static int Identity(int value, int unused) => value;
}
