// Expect: IDE1006, CA1715 (CS-24)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public interface Clock
{
    /// <summary>Gets the time.</summary>
    DateTimeOffset Now { get; }
}
