using System;
using System.Threading;
using System.Threading.Tasks;
using System.ServiceModel;

internal static class Program
{
    private static int _count;
    private static void Check(bool condition, string name)
    {
        if (!condition) throw new InvalidOperationException("FAIL: " + name);
        _count++;
        Console.WriteLine("PASS: " + name);
    }
    private static void Throws<T>(Action action, string name) where T : Exception
    {
        try { action(); }
        catch (T) { Check(true, name); return; }
        throw new InvalidOperationException("FAIL: " + name);
    }
    [STAThread]
    private static int Main()
    {
        try
        {
            var a = new Money(10m, "usd");
            var b = new Money(10m, "USD");
            Check(a.Equals(b), "Money equality");
            Check(a.GetHashCode() == b.GetHashCode(), "Money hash equality");
            Check(a.Add(b).Amount == 20m, "Money addition");
            Throws<ArgumentNullException>(() => a.Add(null), "Money null guard");
            Throws<InvalidOperationException>(() => a.Add(new Money(1m, "EUR")), "Currency mismatch");
            Throws<ArgumentOutOfRangeException>(() => new Money(-1m, "USD"), "Negative amount");

            int calls = 0;
            var command = new RelayCommand(() => { calls++; return Task.CompletedTask; }, e => { throw e; });
            command.ExecuteAsync(null).GetAwaiter().GetResult();
            Check(calls == 1 && command.CanExecute(null), "WPF awaitable command");
            var blocked = new RelayCommand(() => { calls++; return Task.CompletedTask; }, e => { throw e; }, () => false);
            blocked.ExecuteAsync(null).GetAwaiter().GetResult();
            Check(calls == 1, "WPF CanExecute");

            var view = new FakeView { CustomerName = "A", Email = "a@example.com" };
            var repo = new FakeRepository();
            Exception error = null;
            using (var presenter = new CustomerPresenter(view, repo, e => error = e))
            {
                view.CustomerName = "";
                presenter.SaveAsync().GetAwaiter().GetResult();
                Check(repo.Calls == 0 && view.Message == "Name is required", "Presenter validation");
                view.CustomerName = "A";
                presenter.SaveAsync().GetAwaiter().GetResult();
                Check(repo.Calls == 1 && view.Closed, "Presenter save");
                repo.Fail = true;
                presenter.SaveAsync().GetAwaiter().GetResult();
                Check(error != null && view.Message == "Unable to save customer.", "Presenter redacted failure");
            }
            Check(view.Subscribers == 0, "Presenter unsubscribes");

            var bindings = WcfExample.CreateBindings();
            Check(bindings.Length == 4, "WCF binding construction");
            Check(((BasicHttpBinding)bindings[0]).Security.Mode == BasicHttpSecurityMode.Transport, "WCF HTTPS transport");
            Console.WriteLine("PASS: " + _count + " runtime smoke assertions. No DB or remote endpoint contacted.");
            return 0;
        }
        catch (Exception ex) { Console.Error.WriteLine(ex); return 1; }
    }
    private sealed class FakeView : ICustomerView
    {
        private EventHandler _saveClicked;
        public int Subscribers { get { return _saveClicked == null ? 0 : _saveClicked.GetInvocationList().Length; } }
        public string CustomerName { get; set; }
        public string Email { get; set; }
        public string Message { get; private set; }
        public bool Closed { get; private set; }
        public event EventHandler SaveClicked { add { _saveClicked += value; } remove { _saveClicked -= value; } }
        public void ShowMessage(string message) { Message = message; }
        public void CloseView() { Closed = true; }
    }
    private sealed class FakeRepository : ICustomerRepository
    {
        public int Calls { get; private set; }
        public bool Fail { get; set; }
        public Task SaveAsync(Customer customer, CancellationToken ct)
        {
            Calls++;
            if (Fail) return Task.FromException(new InvalidOperationException("private db error"));
            return Task.CompletedTask;
        }
    }
}
