from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any


Replacement = Callable[..., object]


class ReviserRegistry:
    """Apply class refinements in an explicit, GluonJ-like order."""

    def __init__(self) -> None:
        self._installed: set[str] = set()

    def apply(
        self,
        name: str,
        requires: Iterable[str],
        install: Callable[[ReviserRegistry], None],
    ) -> None:
        if name in self._installed:
            return
        missing = set(requires) - self._installed
        if missing:
            missing_names = ", ".join(sorted(missing))
            raise RuntimeError(f"reviser {name!r} requires: {missing_names}")
        install(self)
        self._installed.add(name)

    def add_method(self, target: type[Any], name: str, method: Replacement) -> None:
        if hasattr(target, name):
            raise RuntimeError(f"{target.__name__}.{name} already exists")
        setattr(target, name, method)

    def add_field(self, target: type[Any], name: str, default: object) -> None:
        if hasattr(target, name):
            raise RuntimeError(f"{target.__name__}.{name} already exists")
        setattr(target, name, default)

    def revise_method(
        self,
        target: type[Any],
        name: str,
        replacement: Callable[..., object],
    ) -> None:
        previous = getattr(target, name, None)
        if previous is None or not callable(previous):
            raise RuntimeError(f"cannot revise missing method {target.__name__}.{name}")

        def refined(instance: object, *args: object, **kwargs: object) -> object:
            def super_method(*super_args: object, **super_kwargs: object) -> object:
                return previous(instance, *super_args, **super_kwargs)

            return replacement(instance, super_method, *args, **kwargs)

        refined.__name__ = name
        refined.__qualname__ = f"{target.__name__}.{name}"
        refined.__doc__ = getattr(replacement, "__doc__", None)
        setattr(target, name, refined)
