// Expect: IDE0090 (CS-16)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS16RepeatedType
{
    /// <summary>Fixture.</summary>
    /// <returns>Names.</returns>
    public static IReadOnlyList<string> Names()
    {
        List<string> names = new List<string>();
        names.Add("Ada");
        return names;
    }
}
