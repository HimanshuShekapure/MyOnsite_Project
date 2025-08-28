from abc import ABC, abstractmethod
from typing import BinaryIO, Union


class Storage(ABC):
    @abstractmethod
    def save(self, path: str, fileobj: Union[BinaryIO, bytes]) -> str:
        ...

    @abstractmethod
    def open(self, path: str, mode: str = "rb") -> BinaryIO:
        ...


