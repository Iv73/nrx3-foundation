using Good.Core.Orders;

namespace Good.Core.Tests.Orders;

public sealed class OrderSummaryTests
{
    [Fact]
    public void ByProduct_IgnoresCancelledOrders()
    {
        Order[] orders =
        [
            new(Guid.NewGuid(), OrderStatus.Confirmed, [OrderLines.Of(2, 1m)]),
            new(Guid.NewGuid(), OrderStatus.Cancelled, [OrderLines.Of(5, 1m)]),
        ];

        IReadOnlyList<OrderSummary> summaries = OrderSummary.ByProduct(orders);

        Assert.Equal([new OrderSummary("SKU-TEST", 2)], summaries);
    }
}
