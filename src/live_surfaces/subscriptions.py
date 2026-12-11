"""Independent readers borrow a surface without taking its execution lifetime."""

from functools import cached_property
from weakref import WeakSet


class SurfaceSubscriptions[Reader]:
    """One reader leaving never disconnects another reader of the same resource."""

    @cached_property
    def _surface_readers(self) -> WeakSet[Reader]:
        return WeakSet()

    @property
    def subscribers(self) -> tuple[Reader, ...]:
        return tuple(self._surface_readers)

    def subscribe(self, reader: Reader) -> None:
        self._surface_readers.add(reader)

    def unsubscribe(self, reader: Reader) -> None:
        self._surface_readers.discard(reader)

    def close_subscriptions(self) -> None:
        self._surface_readers.clear()
