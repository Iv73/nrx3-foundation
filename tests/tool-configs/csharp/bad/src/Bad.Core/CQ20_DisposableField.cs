// Expect: CA1001 (CQ-20)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public sealed class CQ20DisposableField
{
    private readonly MemoryStream _buffer = new();

    /// <summary>Gets the buffer length.</summary>
    public long Length => _buffer.Length;
}
