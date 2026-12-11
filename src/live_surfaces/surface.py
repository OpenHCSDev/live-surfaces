"""Live display contracts shared by text screens, HUDs, and native projections."""

from abc import abstractmethod
from dataclasses import dataclass

from metaclass_registry.declared_family import DeclaredFamily
from rich.style import Style
from rich.text import Text


class Surface(DeclaredFamily, affix="Surface"):
    """One display resource; readers borrow its state rather than rebuilding it."""

    @property
    @abstractmethod
    def updates(self) -> int:
        """The owning resource's current revision."""


@dataclass(frozen=True)
class SurfaceRow:
    """A borrowed styled row. Readers do not mutate the owning text or spans."""

    content: Text
    padding_style: Style
    line_updates: int
    fold_updates: int
    line_number: int
    offset: int
    cursor_column: int | None


class TextSurface(Surface, declared_name=None):
    """Styled rows shared by terminal and HUD projections."""

    @property
    @abstractmethod
    def row_count(self) -> int:
        """Number of visible document rows, including retained history."""

    @abstractmethod
    def row(self, index: int) -> SurfaceRow:
        """Read one row without flattening styles or scanning other rows."""
