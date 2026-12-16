---
name: clean-python
description: Use when writing, editing, or reviewing Python - type hints, dataclasses and validation models, imports, exceptions, and the slop patterns common in generated Python such as Any and bare dict, getattr and hasattr probes, except Exception, imports inside functions, underscore prefixes by habit, and docstrings that restate the signature
---

# Clean Python

Read `anti-slop:writing-clean-code` first. This skill adds what is specific to Python. The repository's `pyproject.toml`, linter, formatter, and type checker configuration outrank it.

## Type hints

- Every function, method, and class attribute is annotated, including the return type.
- One syntax: `X | None`, `list[int]`, `dict[str, float]`. No `Optional`, `Union`, `List`, or `Dict` in new code.
- Parameterize every container. Bare `dict`, `list`, `tuple`, and `set` hide the element types.
- No `Any`, and no `dict[str, Any]` passed between functions as a record. Write a dataclass or a `TypedDict`.
- A callback type names its parameters. Use a `Protocol` with `__call__` when `Callable[[A, B], C]` would leave the reader guessing what the arguments mean.
- No `*args` or `**kwargs` on a function whose arguments you know. Name them.
- A closed set of values is a `Literal[...]` or an `Enum`.
- No `cast` and no `# type: ignore` in place of narrowing with `isinstance`. A suppression that must stay carries its error code and a reason.
- Untrusted input may be typed `object`. Narrow it before the first field access and do not pass it onward.

## Data structures

- Internal value objects are `@dataclass(kw_only=True)`. Mutable defaults use `field(default_factory=...)`.
- Data crossing a boundary (API request and response, configuration files, anything that needs validation) uses the validation library the repository has. Do not hand-write validators it gives you.
- One concept gets one representation. Not a dataclass here and a dict of the same fields there.
- No mutable default arguments. `def f(tags: list[str] = [])` is a bug: use `None` and create the list inside.

## Naming

- `snake_case` functions and variables, `PascalCase` classes, `UPPER_SNAKE_CASE` constants.
- A leading underscore is the exception. Use it only for a name that would be a mistake to touch from outside its class or module. It is not a badge for "only used in this file", and attributes that other methods of the same class read do not need one.
- Units in the name: `timeout_seconds`, `sample_rate_hertz`, `token_lengths`.

## Imports

- Three groups separated by blank lines: standard library, third party, local. Alphabetical inside each.
- Imports are at module scope. Do not import inside a function to defer a heavy dependency or to escape a circular import. Break the cycle by moving the shared type to the module that creates it.
- Do not use `if TYPE_CHECKING:` to hide an import that the module needs. Follow the repository where it has an established pattern.
- No wildcard imports. Import from the module that defines the name, not through a chain of `__init__.py` re-exports.
- No `sys.path` edits.

## Exceptions

- No bare `except:`, and no `except Exception:` that passes, prints, or returns a default.
- Catch the specific exception, as close to the call as possible, and only where you can do something about it.
- When translating, chain it: `raise ConfigError(f"Invalid config at {config_path}") from error`.
- `assert` states an internal invariant you control. `raise ValueError`, `TypeError`, `FileNotFoundError`, or a domain exception is for bad input and environment problems.
- Access attributes directly on known types. No `getattr(obj, "name", None)` and no `hasattr` probing for a field the class defines.
- Remove a mapping entry with `mapping.pop(key)`.

## Standard library first

`pathlib` for paths, `dataclasses`, `enum`, `itertools`, `functools` (`cache`, `partial`), `collections` (`Counter`, `defaultdict`, `deque`), `contextlib`, `tomllib`, `argparse`. A three-line wrapper around one of these is noise.

## Structure

- `if __name__ == "__main__":` appears only in entry-point modules.
- Module-level code in a library defines things. It does not read the environment, configure logging, or touch global state.
- A class with `__init__` and one method is a function. A class holding only static methods is a module.
- Context managers own resources: `with open(...)`, never a manual `close()`.

## Logging and output

- `logger = logging.getLogger(__name__)` once per module. Logging is configured once, in the entry point.
- `print` is for output the user of a CLI reads. Runtime information goes through the logger.
- f-strings for string building. No `%` formatting or `.format()` in new code.

## Comments and docstrings

- One short module docstring. Function docstrings are one to three lines in the repository's docstring style.
- `Args:` and `Returns:` sections only when they say something the names and annotations do not.
- `# noqa` carries the rule code and a reason.

## Example

Slop:

```python
def load_config(path=None, **kwargs) -> Dict[str, Any]:
    """Load the config.

    Args:
        path: The path.

    Returns:
        The config.
    """
    try:
        import yaml
        with open(path or "/home/dev/config.yaml") as f:
            data = yaml.safe_load(f)
        return data if data else {}
    except Exception as e:
        print(f"Error loading config: {e}")
        return {}
```

Clean, in a repository that already uses pydantic:

```python
class ServerConfig(BaseModel):
    host: str
    port: int
    request_timeout_seconds: float


def load_server_config(config_path: Path) -> ServerConfig:
    return ServerConfig.model_validate(yaml.safe_load(config_path.read_text()))
```

The fields are visible, the path has no machine-specific default, the import is at the top of the module, and a missing or invalid file stops the program instead of producing an empty configuration.

## Tests

- `pytest` with plain `assert`. `pytest.mark.parametrize` replaces copied tests.
- Shared fakes and fixtures live in `conftest.py` or a fixtures package. A test file does not import another test file.
- No timed waits. Force an ordering with an event or a barrier.
