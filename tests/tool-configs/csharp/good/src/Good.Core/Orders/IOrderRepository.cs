namespace Good.Core.Orders;

/// <summary>Stores and retrieves orders.</summary>
public interface IOrderRepository
{
    /// <summary>Finds an order by its identifier.</summary>
    /// <param name="id">The order identifier.</param>
    /// <param name="cancellationToken">Cancels the lookup.</param>
    /// <returns>The order, or <see langword="null"/> when no order has this identifier.</returns>
    Task<Order?> FindAsync(Guid id, CancellationToken cancellationToken);

    /// <summary>Saves an order, replacing the stored version.</summary>
    /// <param name="order">The order to save.</param>
    /// <param name="cancellationToken">Cancels the save.</param>
    /// <returns>A task that completes when the order is saved.</returns>
    Task SaveAsync(Order order, CancellationToken cancellationToken);
}
