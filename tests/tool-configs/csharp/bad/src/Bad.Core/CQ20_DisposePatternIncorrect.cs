// Expect: CA1063, CA1816, S3881 (CQ-20)
namespace Bad.Core;

/// <summary>Fixture: a type others can derive from must implement the full dispose pattern.</summary>
public class CQ20DisposePatternIncorrect : IDisposable
{
    private readonly MemoryStream _buffer = new();

    /// <summary>Gets the buffer length.</summary>
    public long Length => _buffer.Length;

    /// <inheritdoc/>
    public void Dispose() => _buffer.Dispose();
}
