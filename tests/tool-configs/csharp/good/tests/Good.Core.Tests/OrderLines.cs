using Good.Core.Orders;

namespace Good.Core.Tests;

/// <summary>Builds order lines for tests.</summary>
internal static class OrderLines
{
    public static OrderLine Of(int quantity, decimal unitPrice) =>
        new() { Sku = "SKU-TEST", Quantity = quantity, UnitPrice = unitPrice };
}
