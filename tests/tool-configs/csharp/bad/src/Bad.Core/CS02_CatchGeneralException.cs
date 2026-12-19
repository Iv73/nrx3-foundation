// Expect: CA1031 (CS-02)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS02CatchAll
{
    /// <summary>Fixture.</summary>
    /// <param name="path">Path.</param>
    /// <returns>Text or empty.</returns>
    public static string ReadOrEmpty(string path)
    {
        try
        {
            return File.ReadAllText(path);
        }
        catch (Exception error)
        {
            Console.Error.WriteLine(error.Message);
            return string.Empty;
        }
    }
}
