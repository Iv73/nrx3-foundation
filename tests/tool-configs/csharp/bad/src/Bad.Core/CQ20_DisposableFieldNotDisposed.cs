// Expect: CA2213 (CQ-20)
namespace Bad.Core;

/// <summary>Fixture.</summary>
public sealed class CQ20DisposableFieldNotDisposed : IDisposable
{
    private readonly MemoryStream _buffer;
    private readonly StreamWriter _log;

    /// <summary>Initializes a new instance of the <see cref="CQ20DisposableFieldNotDisposed"/> class.</summary>
    /// <param name="logPath">Log path.</param>
    public CQ20DisposableFieldNotDisposed(string logPath)
    {
        _buffer = new MemoryStream();
        _log = new StreamWriter(logPath);
    }

    /// <summary>Gets the buffer length.</summary>
    public long Length => _buffer.Length;

    /// <inheritdoc/>
    public void Dispose() => _buffer.Dispose();

    /// <summary>Writes a line to the log.</summary>
    /// <param name="line">Line.</param>
    public void Log(string line) => _log.WriteLine(line);
}
