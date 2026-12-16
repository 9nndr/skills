# Windows and Git Bash pitfalls

Android development on Windows works well from Git Bash, with a few traps.

## Paths

- **MSYS path conversion.** Git Bash rewrites arguments that look like Unix paths into Windows paths, so
  `adb shell ls /data/local/tmp` becomes `ls C:/Program Files/Git/data/local/tmp` on the device. Prefix such commands
  with `MSYS_NO_PATHCONV=1`, or write device paths as `//data/local/tmp`.
- Quote paths with spaces (`"/c/Program Files/Android/Android Studio/jbr"`). Many Windows home folders and project
  folders contain spaces.
- `cd` in one tool call may not carry over to the next; use absolute paths.
- `tar` on Windows treats `C:` as a remote host: use `tar --force-local`.

## Java and Gradle

```bash
export JAVA_HOME="/c/Program Files/Android/Android Studio/jbr"
./gradlew.bat :app:assembleDebug
```

Use `gradlew.bat` from Git Bash; the `gradlew` shell script also works but `.bat` matches what Android Studio runs.

## Sandboxed (packaged) apps see a different AppData

Apps installed as MSIX packages (some desktop AI clients among them) get a virtualized `%LOCALAPPDATA%`. Inside such an
app, the shell may show the SDK at `~/AppData/Local/Android/Sdk`, while a native Windows program started from it (for
example Python) needs the real location, which can be
`%LOCALAPPDATA%\Packages\<package-family>\LocalCache\Local\Android\Sdk`. Symptom: the shell runs `adb` fine but
Python's `subprocess` reports "file not found". Fix: resolve the real path once (`scripts/find_sdk.sh` checks both)
and pass it explicitly, e.g. through an environment variable.

## Text encoding

- The Windows console code page (e.g. cp1254 for Turkish) garbles UTF-8 output from Python. Set
  `PYTHONUTF8=1` / `PYTHONIOENCODING=utf-8`, and read files as bytes + `.decode("utf-8")`.
- Git warns "LF will be replaced by CRLF" when `core.autocrlf` is on. When a script edits a file, keep the file's
  existing line endings: detect `\r\n`, normalize to `\n` for editing, restore before writing.
- A Turkish JVM locale breaks some Java tools (Firestore emulator returned 500 instead of 403 and locked documents):
  `-Duser.language=en -Duser.country=US`.

## Long commands

Deeply nested quotes (bash -> adb shell -> sh -c -> run-as) break easily. Write the script to a file and run the file;
pass values as arguments or environment variables, not by string interpolation.

## Python helpers

Run helper scripts with `python -I` (isolated mode) when the working directory contains downloaded or untrusted
files, so a stray `json.py` next to them cannot shadow the standard library.
