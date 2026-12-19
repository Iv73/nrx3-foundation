namespace Good.Core.Orders;

/// <summary>Applies business operations to stored orders.</summary>
/// <param name="repository">Where orders are stored.</param>
public sealed class OrderService(IOrderRepository repository)
{
    /// <summary>Cancels an order that has not shipped yet.</summary>
    /// <param name="id">The order identifier.</param>
    /// <param name="cancellationToken">Cancels the operation.</param>
    /// <returns>The cancelled order.</returns>
    /// <exception cref="OrderNotFoundException">No order has this identifier.</exception>
    /// <exception cref="InvalidOperationException">The order can no longer be cancelled.</exception>
    public async Task<Order> CancelAsync(Guid id, CancellationToken cancellationToken)
    {
        Order order = await repository.FindAsync(id, cancellationToken).ConfigureAwait(false)
            ?? throw new OrderNotFoundException($"Order {id} does not exist.");

        if (!order.CanBeCancelled)
        {
            throw new InvalidOperationException($"Order {id} is {order.Status} and can no longer be cancelled.");
        }

        Order cancelled = order with { Status = OrderStatus.Cancelled };
        await repository.SaveAsync(cancelled, cancellationToken).ConfigureAwait(false);
        return cancelled;
    }
}
