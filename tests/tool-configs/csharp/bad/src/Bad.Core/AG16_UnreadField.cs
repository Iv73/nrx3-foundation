// Expect: IDE0052 (AG-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public sealed class AG16UnreadField
{
    private int _count;

    /// <summary>Fixture.</summary>
    public void Increment() => _count++;
}
