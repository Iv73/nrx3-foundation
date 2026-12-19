// Expect: S2178 (CS-10)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS10NonShortCircuit
{
    /// <summary>Fixture.</summary>
    /// <param name="first">First.</param>
    /// <param name="second">Second.</param>
    /// <returns>Both.</returns>
    public static bool Both(bool first, bool second) => first & second;
}
