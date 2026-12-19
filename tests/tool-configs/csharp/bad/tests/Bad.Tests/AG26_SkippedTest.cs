// Expect: xUnit1004 (AG-26)
namespace Bad.Tests;

public sealed class AG26SkippedTest
{
    [Fact(Skip = "Fails on the build server")]
    public void Total_IsZero_ForAnEmptyOrder()
    {
        Assert.Equal(0, Array.Empty<int>().Sum());
    }
}
