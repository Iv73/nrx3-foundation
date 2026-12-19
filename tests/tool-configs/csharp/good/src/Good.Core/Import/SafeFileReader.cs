namespace Good.Core.Import;

/// <summary>Reads optional files, where a missing or locked file is a normal case.</summary>
public static class SafeFileReader
{
    /// <summary>Reads a file, or returns <see langword="null"/> when it cannot be read.</summary>
    /// <param name="path">Path of the file.</param>
    /// <returns>The file content, or <see langword="null"/> when the file is missing, locked or not allowed.</returns>
    public static string? TryRead(string path)
    {
        try
        {
            return File.ReadAllText(path);
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            return null;
        }
    }

    /// <summary>Reads a configuration file that must exist.</summary>
    /// <param name="path">Path of the file.</param>
    /// <returns>The file content.</returns>
    /// <exception cref="InvalidOperationException">The file cannot be read.</exception>
    public static string ReadRequired(string path)
    {
        try
        {
            return File.ReadAllText(path);
        }
        catch (IOException error)
        {
            throw new InvalidOperationException($"The configuration file {path} cannot be read.", error);
        }
    }
}
