// Expect: CS0162 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG16UnreachableCode
{
    /// <summary>Fixture.</summary>
    /// <returns>A value.</returns>
    public static int Value()
    {
        return 0;
        Console.WriteLine("never");
    }
}
