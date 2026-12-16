using System;
internal static class Program
{
    private static int Main()
    {
        var a = new Money(1m, "EUR");
        var b = new Money(2m, "EUR");
        if (a.Add(b).Amount != 3m) return 1;
        Console.WriteLine("PASS: classic MSBuild / C# 7.3");
        return 0;
    }
}
