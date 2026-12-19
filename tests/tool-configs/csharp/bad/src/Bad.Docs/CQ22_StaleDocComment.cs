// Expect: CS1572, CS1573 (CQ-22). Alone in its project: the compiler checks doc comments only when the code compiles.
namespace Bad.Docs;

/// <summary>Fixture.</summary>
public static class CQ22StaleDocComment
{
    /// <summary>Adds the tax.</summary>
    /// <param name="amount">Amount before tax.</param>
    /// <param name="rate">Tax rate.</param>
    /// <returns>Total.</returns>
    public static decimal Total(decimal price, decimal rate) => price + (price * rate);
}
