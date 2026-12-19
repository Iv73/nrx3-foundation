using System.Text;

namespace Good.Core.Import;

/// <summary>Appends imported file names to an archive log, one per line.</summary>
public sealed class OrderFileArchive : IDisposable
{
    private readonly StreamWriter _writer;
    private readonly Lock _gate = new();

    /// <summary>Initializes a new instance of the <see cref="OrderFileArchive"/> class.</summary>
    /// <param name="logPath">Path of the archive log; created when missing.</param>
    public OrderFileArchive(string logPath)
    {
        _writer = new StreamWriter(logPath, append: true, Encoding.UTF8);
    }

    /// <summary>Records that a file was imported.</summary>
    /// <param name="fileName">Name of the imported file.</param>
    public void Record(string fileName)
    {
        lock (_gate)
        {
            _writer.WriteLine(fileName);
        }
    }

    /// <inheritdoc/>
    public void Dispose() => _writer.Dispose();
}
