// Expect: CA2007 (CS-04)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS04LibraryAwaitWithoutConfigureAwait
{
    /// <summary>Fixture.</summary>
    /// <param name="path">Path.</param>
    /// <param name="cancellationToken">Cancellation.</param>
    /// <returns>Text.</returns>
    public static async Task<string> ReadAsync(string path, CancellationToken cancellationToken) =>
        await File.ReadAllTextAsync(path, cancellationToken);
}
