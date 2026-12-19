// Expect: IDE0005 (AG-16)
using System.Text;

namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG16UnusedUsing
{
    /// <summary>Fixture.</summary>
    /// <param name="value">Value.</param>
    /// <returns>Doubled value.</returns>
    public static int Twice(int value) => value + value;
}
