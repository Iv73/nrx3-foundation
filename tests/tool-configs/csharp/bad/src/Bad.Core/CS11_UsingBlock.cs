// Expect: IDE0063 (CS-11)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS11UsingBlock
{
    /// <summary>Fixture.</summary>
    /// <param name="path">Path.</param>
    /// <returns>First line.</returns>
    public static string? FirstLine(string path)
    {
        using (var reader = new StreamReader(path))
        {
            return reader.ReadLine();
        }
    }
}
