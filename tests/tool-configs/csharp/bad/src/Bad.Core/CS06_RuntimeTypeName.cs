// Expect (dotnet format): IDE0049 (CS-06). The build does not run IDE0049; dotnet format does.
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS06RuntimeTypeName
{
    /// <summary>Fixture.</summary>
    /// <param name="text">Text.</param>
    /// <returns>Trimmed text.</returns>
    public static String Trim(String text) => text.Trim();
}
