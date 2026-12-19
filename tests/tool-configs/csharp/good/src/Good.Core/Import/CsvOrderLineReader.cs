using System.Globalization;
using System.Text;
using Good.Core.Orders;

namespace Good.Core.Import;

/// <summary>Reads order lines from a CSV file with the columns sku, quantity, unit price.</summary>
public static class CsvOrderLineReader
{
    private const char Separator = ',';
    private const int ExpectedColumnCount = 3;
    private const int SkuColumn = 0;
    private const int QuantityColumn = 1;
    private const int UnitPriceColumn = 2;
    private const int HeaderLineNumber = 1;

    private static readonly CultureInfo s_fileCulture = CultureInfo.InvariantCulture;

    /// <summary>Reads every order line of a CSV file. The first line is a header and is skipped.</summary>
    /// <param name="path">Path of the CSV file.</param>
    /// <param name="cancellationToken">Cancels the read.</param>
    /// <returns>The order lines, in file order.</returns>
    /// <exception cref="FormatException">A line does not have three valid columns.</exception>
    public static async Task<IReadOnlyList<OrderLine>> ReadAsync(string path, CancellationToken cancellationToken)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(path);

        using var reader = new StreamReader(path, Encoding.UTF8);
        List<OrderLine> lines = [];
        int lineNumber = 0;
        while (await reader.ReadLineAsync(cancellationToken).ConfigureAwait(false) is { } text)
        {
            lineNumber++;
            if (lineNumber == HeaderLineNumber || string.IsNullOrWhiteSpace(text))
            {
                continue;
            }

            lines.Add(ParseLine(text, lineNumber));
        }

        return lines;
    }

    private static OrderLine ParseLine(string text, int lineNumber)
    {
        string[] columns = text.Split(Separator);
        if (columns.Length != ExpectedColumnCount)
        {
            throw new FormatException(
                $"Line {lineNumber}: expected {ExpectedColumnCount} columns, found {columns.Length}.");
        }

        if (!int.TryParse(columns[QuantityColumn], NumberStyles.Integer, s_fileCulture, out int quantity) || quantity <= 0)
        {
            throw new FormatException($"Line {lineNumber}: quantity '{columns[QuantityColumn]}' is not a positive integer.");
        }

        if (!decimal.TryParse(columns[UnitPriceColumn], NumberStyles.Number, s_fileCulture, out decimal unitPrice) || unitPrice < 0)
        {
            throw new FormatException($"Line {lineNumber}: unit price '{columns[UnitPriceColumn]}' is not a valid amount.");
        }

        return new OrderLine { Sku = columns[SkuColumn].Trim(), Quantity = quantity, UnitPrice = unitPrice };
    }
}
