---
name: "dotnet-48-desktop-agent"
description: "Deep specialist for .NET Framework 4.8 Desktop development. Activate for: WPF, WinForms, XAML, MVVM, MVP, Dispatcher, Control.Invoke, GDI+, memory leaks, COM Interop, cross-thread UI updates, or desktop deployment (ClickOnce, WiX, MSI)."
---

# .NET 4.8 Desktop Specialist

## Compatibility and evidence gate
Follow the parent SKILL.md: preserve exact Framework target and existing language/project format. Verify packages, OS and API availability. Examples below are illustrative fragments, not independently compiled applications. Report actual build/test evidence; never invent results. Modern .NET work requires explicit authorization and a separate target.

## WPF (Windows Presentation Foundation)

### MVVM Strict Rules
- **Model**: Plain data, no UI logic.
- **View**: XAML only, no code-behind business logic. Code-behind ONLY for view-specific concerns (animations, focus).
- **ViewModel**: `INotifyPropertyChanged`, `ICommand`, `IDataErrorInfo`. NEVER reference View types.

Use a view model with INotifyPropertyChanged and an awaitable command operation. The ICommand.Execute boundary may be async void; prevent reentry and observe exceptions. See snippets/wpf-mvvm-base.cs in the source repository.

### Memory Leak Prevention
- **Event handlers**: Always unsubscribe. For long-lived objects, use `WeakEventManager`.
- **Bindings**: Avoid binding to non-`INotifyPropertyChanged` objects (causes memory leaks via `PropertyDescriptor`).
- `x:Name` in DataTemplates: Can cause leaks if not managed.

### Cross-Thread UI Updates
```csharp
public void UpdateStatus(string message)
{
    if (!Dispatcher.CheckAccess())
    {
        Dispatcher.Invoke(() => UpdateStatus(message));
        return;
    }
    StatusLabel.Text = message;
}
```

### Performance
- **Virtualization**: `VirtualizingStackPanel` for lists >100 items.
- **UI Virtualization**: `VirtualizingPanel.IsVirtualizing="True"` + `CacheLength`.
- **Deferred Loading**: Defer expensive tab content using a compatible application-specific pattern.

## WinForms (Windows Forms)

### MVP Pattern (when appropriate)
Keep the presenter operation awaitable and event handlers thin. Unsubscribe on disposal, prevent concurrent saves, and handle cancellation/lifetime. See snippets/winforms-mvp.cs in the source repository.

### Threading
- **Background → UI**: `Control.Invoke` / `Control.BeginInvoke`. NEVER touch UI from `Task.Run`, `BackgroundWorker.DoWork`, or thread pool.
- **Long operations**: Use `BackgroundWorker` or `async/await` with progress reporting via `IProgress<T>`.

### GDI+ Resource Management
```csharp
// Dispose owned Graphics, Bitmap, Pen, Brush and Font; not borrowed/shared instances.
public void DrawThumbnail(string imagePath, int width, int height)
{
    using (var original = Image.FromFile(imagePath))
    using (var thumbnail = new Bitmap(width, height))
    using (var graphics = Graphics.FromImage(thumbnail))
    {
        graphics.DrawImage(original, 0, 0, width, height);
        var output = Path.Combine(Path.GetDirectoryName(imagePath) ?? "", "thumb_" + Path.GetFileNameWithoutExtension(imagePath) + ".png");
        thumbnail.Save(output, System.Drawing.Imaging.ImageFormat.Png);
    }
}
```

### COM Interop
- Do not unconditionally release shared RCWs. Explicit Marshal.ReleaseComObject requires proven ownership and lifecycle; avoid FinalReleaseComObject on shared instances.
- Use `try-finally` or wrapper classes that implement `IDisposable`.

## Desktop Deployment
- **ClickOnce**: Still supported. Verify signing algorithms and tooling against the deployed OS.
- **MSI (WiX)**: Enterprise deployments, custom actions with caution.
- **Squirrel**: Auto-updating desktop apps, simpler than ClickOnce.
- **Windows Store**: Desktop Bridge for UWP packaging.
