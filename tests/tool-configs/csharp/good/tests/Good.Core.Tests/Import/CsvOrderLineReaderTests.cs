using Good.Core.Import;
using Good.Core.Orders;

namespace Good.Core.Tests.Import;

public sealed class CsvOrderLineReaderTests : IDisposable
{
    private const string Header = "sku,quantity,unit_price";

    private readonly string _path = Path.GetTempFileName();

    public void Dispose() => File.Delete(_path);

    [Fact]
    public async Task ReadAsync_ParsesEachDataLine()
    {
        await File.WriteAllLinesAsync(_path, [Header, "A-1,3,4.25", "B-2,1,10"]);

        IReadOnlyList<OrderLine> lines = await CsvOrderLineReader.ReadAsync(_path, CancellationToken.None);

        OrderLine[] expected =
        [
            OrderLines.Of(3, 4.25m) with { Sku = "A-1" },
            OrderLines.Of(1, 10m) with { Sku = "B-2" },
        ];
        Assert.Equal(expected, lines);
    }

    [Theory]
    [InlineData("A-1,3")]
    [InlineData("A-1,zero,4.25")]
    [InlineData("A-1,3,-1")]
    public async Task ReadAsync_RejectsAMalformedLine(string dataLine)
    {
        await File.WriteAllLinesAsync(_path, [Header, dataLine]);

        await Assert.ThrowsAsync<FormatException>(() => CsvOrderLineReader.ReadAsync(_path, CancellationToken.None));
    }
}
