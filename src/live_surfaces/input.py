"""Input capabilities composed with the display state that consumes them."""

from abc import ABC, abstractmethod
from codecs import IncrementalDecoder, getincrementaldecoder
from functools import cached_property


class Utf8TextInput[Damage](ABC):
    """Keep partial UTF-8 bytes with their one text-input resource."""

    @cached_property
    def _utf8_decoder(self) -> IncrementalDecoder:
        return getincrementaldecoder("utf-8")(errors="replace")

    @abstractmethod
    async def write(self, text: str) -> Damage:
        """Apply decoded text through the resource's existing interpreter."""

    async def write_bytes(self, data: bytes, *, final: bool = False) -> Damage:
        """Decode a chunk, including an explicit end-of-stream flush."""
        return await self.write(self._utf8_decoder.decode(data, final=final))
