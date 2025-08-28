import os
from typing import BinaryIO, Union

from .base import Storage


class LocalStorage(Storage):
    def __init__(self, root: str) -> None:
        self.root = root
        os.makedirs(self.root, exist_ok=True)

    def _full_path(self, path: str) -> str:
        return os.path.join(self.root, path)

    def save(self, path: str, fileobj: Union[BinaryIO, bytes]) -> str:
        full_path = self._full_path(path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "wb") as f:
            if isinstance(fileobj, (bytes, bytearray)):
                f.write(fileobj)
            else:
                f.write(fileobj.read())
        return full_path

    def open(self, path: str, mode: str = "rb") -> BinaryIO:
        return open(self._full_path(path), mode)


