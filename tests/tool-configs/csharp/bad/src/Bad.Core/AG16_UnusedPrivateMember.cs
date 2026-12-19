// Expect: IDE0051, S1144 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG16UnusedPrivateMember
{
    /// <summary>Fixture.</summary>
    /// <param name="value">Value.</param>
    /// <returns>Doubled value.</returns>
    public static int Twice(int value) => value + value;

    private static int Unused(int value) => value * value;
}
