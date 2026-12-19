// Expect: IDE0161 (CS-20)
namespace Bad.Core
{
    /// <summary>Fixture.</summary>
    public static class CS20BlockNamespace
    {
        /// <summary>Fixture.</summary>
        /// <param name="value">Value.</param>
        /// <returns>Doubled value.</returns>
        public static int Twice(int value) => value + value;
    }
}
