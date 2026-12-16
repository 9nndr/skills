using System;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NUnit.Framework;

// Characterization Tests for Legacy Code (.NET 4.8)
// Characterize observed behavior before risky behavior-preserving refactors.

[TestFixture]
public class LegacyOrderProcessorCharacterizationTests
{
    private LegacyOrderProcessor _processor;

    [SetUp]
    public void SetUp()
    {
        _processor = new LegacyOrderProcessor();
    }

    [Test]
    public void CalculateDiscount_VIPCustomer_Returns20Percent()
    {
        // Documents CURRENT behavior — do NOT fix the bug yet
        var result = _processor.CalculateDiscount("VIP", 100m);
        Assert.That(result, Is.EqualTo(20m));
    }

    [Test]
    public void CalculateDiscount_RegularCustomer_Returns5Percent()
    {
        var result = _processor.CalculateDiscount("REGULAR", 100m);
        Assert.That(result, Is.EqualTo(5m));
    }

    [Test]
    public void CalculateDiscount_NullCustomerType_ThrowsNullReference()
    {
        // Documents the crash — this becomes your safety net
        Assert.Throws<NullReferenceException>(() =>
            _processor.CalculateDiscount(null, 100m));
    }

    [Test]
    public void CalculateDiscount_EmptyString_ReturnsZero()
    {
        // Even weird edge cases get documented
        var result = _processor.CalculateDiscount("", 100m);
        Assert.That(result, Is.EqualTo(0m));
    }

    [Test]
    public void CalculateDiscount_NegativeAmount_ReturnsNegativeDiscount()
    {
        // Document the bug before fixing
        var result = _processor.CalculateDiscount("VIP", -100m);
        Assert.That(result, Is.EqualTo(-20m));
    }
}

// Refactoring must preserve documented behavior. For intentional bug fixes,
// add a regression test for the desired contract and update obsolete assertions.
// Passing characterization tests alone does not establish complete safety.
