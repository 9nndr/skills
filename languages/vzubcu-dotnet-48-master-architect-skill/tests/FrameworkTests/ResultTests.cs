using System.Collections.Generic;
using NUnit.Framework;

[TestFixture]
public sealed class ResultTests
{
    [Test]
    public void RejectsNull() { Assert.That(new OrderValidator().ValidateOrder(null).IsSuccess, Is.False); }
    [Test]
    public void AcceptsValidOrder()
    {
        var request=new CreateOrderRequest { Amount=1m, Items=new List<OrderItem>{new OrderItem("A",1,1m)} };
        var result=new OrderValidator().ValidateOrder(request);
        Assert.That(result.IsSuccess, Is.True);
        Assert.That(result.Value.Items.Count, Is.EqualTo(1));
    }
}
