// Expect: CA2000 (CQ-20)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CQ20NotDisposed
{
    /// <summary>Fixture.</summary>
    /// <param name="path">Path.</param>
    /// <returns>First line.</returns>
    public static string? FirstLine(string path)
    {
        var reader = new StreamReader(path);
        return reader.ReadLine();
    }
}
