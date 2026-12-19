// Expect: S109 (CQ-02)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CQ02MagicNumber
{
    /// <summary>Fixture.</summary>
    /// <param name="price">Price.</param>
    /// <returns>Price with tax.</returns>
    public static decimal WithTax(decimal price) => price * 1.15m;
}
