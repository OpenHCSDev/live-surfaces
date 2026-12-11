"""Independent readers borrow a surface without taking its execution lifetime."""

from functools import cached_property
from weakref import ReferenceType, WeakKeyDictionary, WeakSet, ref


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


class SurfaceReaderScope[Reader]:
    """Retire this scope's borrowed readers, never their shared resources.

    A resource owns its subscribers; this scope owns which of those readers it
    borrowed. Both sides remain weak so neither keeps a native view alive.
    """

    @cached_property
    def _surface_loans(self) -> WeakKeyDictionary[Reader, ReferenceType[SurfaceSubscriptions[Reader]]]:
        return WeakKeyDictionary()

    def track_surface_reader(self, source: SurfaceSubscriptions[Reader], reader: Reader) -> None:
        self.release_surface_reader(reader)
        self._surface_loans[reader] = ref(source)

    def release_surface_reader(self, reader: Reader) -> None:
        if reader in self._surface_loans:
            source = self._surface_loans.pop(reader)()
            if source is not None:
                source.unsubscribe(reader)

    def release_surface_readers(self) -> None:
        for reader in tuple(self._surface_loans):
            self.release_surface_reader(reader)
