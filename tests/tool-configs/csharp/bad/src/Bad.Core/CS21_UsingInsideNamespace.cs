// Expect: IDE0065 (CS-21)
namespace Bad.Core;

using System.Globalization;

/// <summary>Fixture.</summary>
public static class CS21UsingInsideNamespace
{
    /// <summary>Fixture.</summary>
    /// <param name="value">Value.</param>
    /// <returns>Text.</returns>
    public static string Format(int value) => value.ToString(CultureInfo.InvariantCulture);
}
