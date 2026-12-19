// Expect: IDE1006 (CS-28)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public sealed class CS28DoubleUnderscore
{
    private int __count;

    /// <summary>Fixture.</summary>
    /// <returns>The count.</returns>
    public int Next() => ++__count;
}
