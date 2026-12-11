from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, fields

Volume = str | dict[str, object]


@dataclass
class Container:
    image: str
    folder: str | None = None
    name: str | None = None
    restart: str | None = None
    profiles: list[str] | None = None
    privileged: bool | None = None
    network: str | None = None
    network_mode: str | None = None
    working_dir: str | None = None
    command: str | None = None
    entrypoint: str | None = None
    user: str | None = None
    shm_size: str | None = None
    cap_add: list[str] | None = None
    cap_drop: list[str] | None = None
    group_add: list[str] | None = None
    sysctls: list[str] | None = None
    devices: list[str] | None = None
    volumes: list[Volume] | None = None
    tmpfs: list[str] | None = None
    environment: list[str] | None = None
    ports: list[str] | None = None
    depends_on: list[str] | None = None
    labels: list[str] | dict[str, str] | None = None
    healthcheck: dict[str, object] | None = None
    _order: list[str] = field(
        default_factory=list, init=False, repr=False, compare=False
    )

    @classmethod
    def fields(cls) -> list[str]:
        return [f.name for f in fields(cls) if not f.name.startswith("_")]

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> Container:
        image = data.get("image")
        if not isinstance(image, str):
            raise TypeError("image must be a string")

        container = cls(image=image)
        for key, value in data.items():
            if key in cls.fields():
                container._order.append(key)
                if key != "image":
                    setattr(container, key, value)

        return container

    def to_dict(self) -> dict[str, object]:
        keys = self._order + [
            key for key in self.fields() if key not in self._order
        ]
        return {
            key: getattr(self, key)
            for key in keys
            if getattr(self, key) is not None
        }


def load_containers(documents: Iterable[object]) -> list[Container]:
    containers: list[Container] = []
    for document in documents:
        if not isinstance(document, Mapping):
            raise TypeError("container entry must be a mapping")

        data: dict[str, object] = {}
        mapping: Mapping[object, object] = document
        for key, value in mapping.items():
            if not isinstance(key, str):
                raise TypeError("container keys must be strings")

            data[key] = value

        containers.append(Container.from_dict(data))

    return containers
