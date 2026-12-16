using System;
using System.Threading;
using System.Threading.Tasks;

// Illustrative C# 7.3 WinForms MVP fragment.
// Application provides Customer, ICustomerRepository, logging and UI controls.
// Invoke presenter methods on the UI thread.
public interface ICustomerView
{
    string CustomerName { get; set; }
    string Email { get; set; }
    event EventHandler SaveClicked;
    void ShowMessage(string message);
    void CloseView();
}

public sealed class CustomerPresenter : IDisposable
{
    private readonly ICustomerView _view;
    private readonly ICustomerRepository _repository;
    private readonly Action<Exception> _reportError;
    private readonly CancellationTokenSource _lifetime = new CancellationTokenSource();
    private bool _saving;
    private bool _disposed;

    public CustomerPresenter(ICustomerView view, ICustomerRepository repository,
        Action<Exception> reportError)
    {
        _view = view ?? throw new ArgumentNullException(nameof(view));
        _repository = repository ?? throw new ArgumentNullException(nameof(repository));
        _reportError = reportError ?? throw new ArgumentNullException(nameof(reportError));
        _view.SaveClicked += OnSaveClicked;
    }

    private async void OnSaveClicked(object sender, EventArgs e)
    {
        await SaveAsync();
    }

    public async Task SaveAsync()
    {
        if (_disposed || _saving) return;
        _saving = true;
        var token = _lifetime.Token;
        try
        {
            if (string.IsNullOrWhiteSpace(_view.CustomerName))
            {
                _view.ShowMessage("Name is required");
                return;
            }

            var customer = new Customer(_view.CustomerName, _view.Email);
            await _repository.SaveAsync(customer, token);
            if (!_disposed && !token.IsCancellationRequested)
            {
                _view.ShowMessage("Saved successfully");
                _view.CloseView();
            }
        }
        catch (OperationCanceledException) when (token.IsCancellationRequested) { }
        catch (Exception ex)
        {
            _reportError(ex); // Supply a non-throwing, redacting error reporter.
            if (!_disposed) _view.ShowMessage("Unable to save customer.");
        }
        finally
        {
            _saving = false;
            if (_disposed) _lifetime.Dispose();
        }
    }

    public void Dispose()
    {
        if (_disposed) return;
        _disposed = true;
        _view.SaveClicked -= OnSaveClicked;
        try { _lifetime.Cancel(); }
        finally { if (!_saving) _lifetime.Dispose(); }
    }
}
// The form/composition root owns and disposes the presenter when the form closes.
