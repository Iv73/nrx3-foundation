// Expect: IDE1006 (CS-25)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public sealed class CS25PrivateFieldNaming
{
    private static readonly object Gate = new();
    private int count;

    /// <summary>Fixture.</summary>
    /// <returns>The count.</returns>
    public int Next()
    {
        lock (Gate)
        {
            return ++count;
        }
    }
}
