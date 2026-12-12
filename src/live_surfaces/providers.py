"""Nominal provider references travel independently of their native projections."""

from abc import ABC, abstractmethod
from rich.style import Style

from live_surfaces.changes import SurfaceDamage
from live_surfaces.projection import SurfaceRepaint
from live_surfaces.rich_surface import RecordSurface
from live_surfaces.surface import TextSurface


class SurfaceProvider[Context](ABC):
    """A provider keeps resource identity; its context owns reading and execution."""

    @abstractmethod
    def open(self, context: Context, *, width: int, padding_style: Style) -> TextSurface:
        """Open a native projection without manufacturing another process owner."""


class RecordProvider[Context, Record](SurfaceProvider[Context]):
    """Native immutable observations feed the shared styled-row implementation."""

    @property
    @abstractmethod
    def surface_type(self) -> type[RecordSurface[Record]]: ...

    @abstractmethod
    def read(self, context: Context) -> Record:
        """Read the determining owner, not a second dashboard store."""

    def open(self, context: Context, *, width: int, padding_style: Style) -> RecordSurface[Record]:
        return self.surface_type(self.read(context), width=width, padding_style=padding_style)

    def update(self, context: Context, surface: RecordSurface[Record]) -> SurfaceDamage[SurfaceRepaint]:
        return surface.replace_record(self.read(context))
