// Expect: IDE1006 (CS-23)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS23ConstantNotPascalCase
{
    private const int maxRetries = 3;

    /// <summary>Fixture.</summary>
    /// <returns>Retries.</returns>
    public static int Retries() => maxRetries;
}
