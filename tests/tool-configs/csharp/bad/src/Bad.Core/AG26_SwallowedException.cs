// Expect: S108 (AG-26)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class AG26SwallowedError
{
    /// <summary>Fixture.</summary>
    /// <param name="path">Path.</param>
    public static void DeleteQuietly(string path)
    {
        try
        {
            File.Delete(path);
        }
        catch (IOException)
        {
        }
    }
}
