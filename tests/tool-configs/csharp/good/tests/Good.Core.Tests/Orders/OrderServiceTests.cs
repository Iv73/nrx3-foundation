using Good.Core.Orders;

namespace Good.Core.Tests.Orders;

public sealed class OrderServiceTests
{
    private readonly InMemoryOrderRepository _repository = new();

    [Fact]
    public async Task CancelAsync_MarksAConfirmedOrderAsCancelled()
    {
        Order order = await _repository.AddAsync(OrderStatus.Confirmed);
        var service = new OrderService(_repository);

        Order cancelled = await service.CancelAsync(order.Id, CancellationToken.None);

        Assert.Equal(OrderStatus.Cancelled, cancelled.Status);
    }

    [Fact]
    public async Task CancelAsync_RefusesAShippedOrder()
    {
        Order order = await _repository.AddAsync(OrderStatus.Shipped);
        var service = new OrderService(_repository);

        await Assert.ThrowsAsync<InvalidOperationException>(() => service.CancelAsync(order.Id, CancellationToken.None));
    }

    [Fact]
    public async Task CancelAsync_ThrowsForAnUnknownOrder()
    {
        var service = new OrderService(_repository);

        await Assert.ThrowsAsync<OrderNotFoundException>(() => service.CancelAsync(Guid.NewGuid(), CancellationToken.None));
    }

    private sealed class InMemoryOrderRepository : IOrderRepository
    {
        private readonly Dictionary<Guid, Order> _orders = [];

        public async Task<Order> AddAsync(OrderStatus status)
        {
            var order = new Order(Guid.NewGuid(), status, [OrderLines.Of(1, 1m)]);
            await SaveAsync(order, CancellationToken.None);
            return order;
        }

        public Task<Order?> FindAsync(Guid id, CancellationToken cancellationToken) =>
            Task.FromResult(_orders.GetValueOrDefault(id));

        public Task SaveAsync(Order order, CancellationToken cancellationToken)
        {
            _orders[order.Id] = order;
            return Task.CompletedTask;
        }
    }
}
