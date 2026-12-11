"""Rich HUDs borrow the same styled document rows as terminal projections."""

from abc import abstractmethod

from rich.console import Console, RenderableType
from rich.style import Style
from rich.text import Text

from live_surfaces.changes import (
    SurfaceDamage,
    SurfaceRowRange,
    SurfaceRowsDamage,
    WholeSurfaceDamage,
)
from live_surfaces.projection import SurfaceRepaint
from live_surfaces.subscriptions import SurfaceSubscriptions
from live_surfaces.surface import SurfaceRow, TextSurface


class RichSurface(TextSurface, SurfaceSubscriptions[SurfaceRepaint], declared_name=None):
    """A native-record provider supplies Rich content; this parent owns its rows."""

    def __init__(self, *, width: int, padding_style: Style) -> None:
        self._width = width
        self._padding_style = padding_style
        self._updates = 0
        self._rows: tuple[SurfaceRow, ...] = ()
        self._console = Console(width=width, force_terminal=True, color_system="truecolor")

    @abstractmethod
    def renderable(self) -> RenderableType:
        """Read the current provider's facts without rebuilding their authority."""

    @property
    def updates(self) -> int:
        return self._updates

    @property
    def width(self) -> int:
        return self._width

    @property
    def row_count(self) -> int:
        return len(self._rows)

    def row(self, index: int) -> SurfaceRow:
        if not 0 <= index < len(self._rows):
            raise IndexError(index)
        return self._rows[index]

    def refresh(self) -> SurfaceDamage[SurfaceRepaint]:
        return self._render_frame(self.width)

    def resize(self, width: int) -> SurfaceDamage[SurfaceRepaint]:
        return self._render_frame(width)

    def _render_frame(self, width: int) -> SurfaceDamage[SurfaceRepaint]:
        if width <= 0:
            raise ValueError("a surface width must be positive")
        contents: list[Text] = []
        for segments in self._console.render_lines(
            self.renderable(), self._console.options.update_width(width), pad=False,
        ):
            text = Text()
            for segment in segments:
                if segment.control:
                    raise ValueError("terminal controls belong to TerminalState, not a Rich HUD")
                text.append(segment.text, style=segment.style)
            contents.append(text)
        layout_changed = width != self.width or len(contents) != self.row_count
        changed = [
            index for index, content in enumerate(contents)
            if layout_changed or content != self._rows[index].content
        ]
        intervals: list[SurfaceRowRange] = []
        for index in changed:
            if intervals and intervals[-1].stop == index:
                previous = intervals[-1]
                intervals[-1] = SurfaceRowRange(previous.start, index + 1)
            else:
                intervals.append(SurfaceRowRange(index, index + 1))
        damage = WholeSurfaceDamage() if layout_changed else SurfaceRowsDamage(tuple(intervals))
        if damage.changes_anything():
            self._updates += 1
            changed_rows = set(changed)
            self._rows = tuple(
                SurfaceRow(content, self._padding_style, self.updates, self.updates, index, 0, None)
                if index in changed_rows else self._rows[index]
                for index, content in enumerate(contents)
            )
            self._width = width
            for view in self.subscribers:
                damage.repaint(view)
        return damage


class RecordSurface[Record](RichSurface, declared_name=None):
    """A captured native record supplies a HUD; its stores remain authoritative."""

    def __init__(self, record: Record, *, width: int, padding_style: Style) -> None:
        self._record = record
        super().__init__(width=width, padding_style=padding_style)
        self.refresh()

    @property
    def record(self) -> Record:
        return self._record

    def replace_record(self, record: Record) -> SurfaceDamage[SurfaceRepaint]:
        self._record = record
        return self.refresh()
