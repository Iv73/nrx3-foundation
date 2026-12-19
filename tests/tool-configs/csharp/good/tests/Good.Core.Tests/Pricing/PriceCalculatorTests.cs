using Good.Core.Pricing;

namespace Good.Core.Tests.Pricing;

public sealed class PriceCalculatorTests
{
    [Fact]
    public void Total_IsZero_ForAnEmptyOrder()
    {
        decimal total = PriceCalculator.Total([]);

        Assert.Equal(0m, total);
    }

    [Theory]
    [InlineData(1, 2.50, 2.50)]
    [InlineData(9, 1.00, 9.00)]
    public void Total_IsQuantityTimesUnitPrice_BelowTheBulkThreshold(int quantity, decimal unitPrice, decimal expected)
    {
        decimal total = PriceCalculator.Total([OrderLines.Of(quantity, unitPrice)]);

        Assert.Equal(expected, total);
    }

    [Fact]
    public void Total_AppliesTheBulkDiscount_FromTheThreshold()
    {
        decimal total = PriceCalculator.Total([OrderLines.Of(PriceCalculator.BulkQuantityThreshold, 1.00m)]);

        decimal expected = PriceCalculator.BulkQuantityThreshold * (1 - PriceCalculator.BulkDiscountRate);
        Assert.Equal(expected, total);
    }

    [Fact]
    public void Total_RejectsANullLineList()
    {
        Assert.Throws<ArgumentNullException>(() => PriceCalculator.Total(null!));
    }
}
