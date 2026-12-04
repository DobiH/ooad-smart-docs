"""Factory: choose the Document class by file extension. New formats are registered, not hard-coded."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from smart_docs.document import Document, ImageDocument, TextDocument
from smart_docs.ocr import OcrEngine, TesseractAdapter

Creator = Callable[[Path], Document]


class DocumentFactory:
    """.txt/.md -> TextDocument; .png/.jpg/.jpeg/.tif/.tiff -> ImageDocument with the factory's OCR
    (TesseractAdapter if none is given); anything else -> ValueError.

    Formats live in a registry (extension -> creator), so a new one is added with register(),
    not by editing an if/elif chain (Open/Closed).
    """

    TEXT_EXTENSIONS = (".txt", ".md")
    IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".tif", ".tiff")

    def __init__(self, ocr: OcrEngine | None = None):
        self._ocr = ocr if ocr is not None else TesseractAdapter()
        self._registry: dict[str, Creator] = {}
        for extension in self.TEXT_EXTENSIONS:
            self.register(extension, TextDocument)
        for extension in self.IMAGE_EXTENSIONS:
            self.register(extension, lambda path: ImageDocument(path, self._ocr))

    @staticmethod
    def _normalize(extension: str) -> str:
        extension = extension.lower()
        return extension if extension.startswith(".") else "." + extension

    def register(self, extension: str, creator: Creator) -> None:
        self._registry[self._normalize(extension)] = creator

    def create(self, path: str | Path) -> Document:
        path = Path(path)
        creator = self._registry.get(path.suffix.lower())
        if creator is None:
            raise ValueError(f"Unsupported file type: {path.suffix or '(none)'} ({path.name})")
        return creator(path)
