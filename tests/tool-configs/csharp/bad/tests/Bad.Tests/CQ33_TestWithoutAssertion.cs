// Expect: S2699 (CQ-33)
namespace Bad.Tests;

public sealed class CQ33TestWithoutAssertion
{
    [Fact]
    public void Sum_OfAnEmptyArray_IsZero()
    {
        _ = Array.Empty<int>().Sum();
    }
}
