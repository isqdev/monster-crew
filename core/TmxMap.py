"""Small TMX reader for the runtime map format used by this project.

The editor (Tiled) is the source of truth for terrain and gameplay object
placement.  This module intentionally reads only the features used by the
project: embedded tilesets, finite tile layers and object groups.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
import zlib


@dataclass(frozen=True)
class TileDefinition:
    gid: int
    image_path: Path
    source_x: int
    source_y: int
    width: int
    height: int


@dataclass(frozen=True)
class TileLayer:
    name: str
    properties: dict[str, object]
    gids: tuple[int, ...]


@dataclass(frozen=True)
class MapObject:
    name: str
    type: str
    x: float
    y: float
    width: float
    height: float
    properties: dict[str, object]


def _read_properties(element):
    properties = {}
    for property_node in element.findall("./properties/property"):
        name = property_node.get("name")
        if not name:
            continue
        value = property_node.get("value", property_node.text or "")
        value_type = property_node.get("type", "string")
        if value_type == "bool":
            value = value.lower() == "true"
        elif value_type == "int":
            value = int(value)
        elif value_type == "float":
            value = float(value)
        properties[name] = value
    return properties


class TmxMap:
    def __init__(self, path):
        self.path = Path(path).resolve()
        root = ET.parse(self.path).getroot()
        if root.tag != "map":
            raise ValueError(f"{self.path} is not a TMX map")
        if root.get("infinite", "0") != "0":
            raise ValueError("Infinite TMX maps are not supported")

        self.width = int(root.get("width", 0))
        self.height = int(root.get("height", 0))
        self.tile_width = int(root.get("tilewidth", 0))
        self.tile_height = int(root.get("tileheight", 0))
        if min(self.width, self.height, self.tile_width, self.tile_height) <= 0:
            raise ValueError("TMX map must define positive dimensions")

        self.properties = _read_properties(root)
        self.tiles = self._load_tiles(root)
        self.layers = self._load_layers(root)
        self.objects = self._load_objects(root)

    @property
    def pixel_width(self):
        return self.width * self.tile_width

    @property
    def pixel_height(self):
        return self.height * self.tile_height

    def _load_tiles(self, root):
        definitions = {}
        for tileset_node in root.findall("tileset"):
            if tileset_node.get("source"):
                raise ValueError("External TSX tilesets are not supported")

            first_gid = int(tileset_node.get("firstgid", 1))
            tile_width = int(tileset_node.get("tilewidth", self.tile_width))
            tile_height = int(tileset_node.get("tileheight", self.tile_height))
            columns = int(tileset_node.get("columns", 0))
            image_node = tileset_node.find("image")
            tile_count = int(tileset_node.get("tilecount", 0))
            if image_node is not None and image_node.get("source") and columns > 0:
                image_path = (self.path.parent / image_node.get("source")).resolve()
                for tile_id in range(tile_count):
                    definitions[first_gid + tile_id] = TileDefinition(
                        gid=first_gid + tile_id,
                        image_path=image_path,
                        source_x=(tile_id % columns) * tile_width,
                        source_y=(tile_id // columns) * tile_height,
                        width=tile_width,
                        height=tile_height,
                    )
                continue

            # Image-collection tilesets (used by catalog_map.tmx) keep one
            # image inside each <tile> instead of a single sprite sheet.
            for tile_node in tileset_node.findall("tile"):
                tile_image = tile_node.find("image")
                if tile_image is None or not tile_image.get("source"):
                    continue
                tile_id = int(tile_node.get("id", 0))
                definitions[first_gid + tile_id] = TileDefinition(
                    gid=first_gid + tile_id,
                    image_path=(self.path.parent / tile_image.get("source")).resolve(),
                    source_x=0,
                    source_y=0,
                    width=int(tile_image.get("width", tile_width)),
                    height=int(tile_image.get("height", tile_height)),
                )
        return definitions

    def _load_layers(self, root):
        layers = []
        for layer_node in root.findall("layer"):
            data_node = layer_node.find("data")
            if data_node is None:
                continue
            gids = self._decode_layer(data_node)
            expected = self.width * self.height
            if len(gids) != expected:
                raise ValueError(
                    f"Layer '{layer_node.get('name', '')}' contains {len(gids)} tiles; expected {expected}"
                )
            layers.append(
                TileLayer(
                    name=layer_node.get("name", ""),
                    properties=_read_properties(layer_node),
                    gids=tuple(gids),
                )
            )
        return layers

    @staticmethod
    def _decode_layer(data_node):
        encoding = data_node.get("encoding")
        compression = data_node.get("compression")
        if encoding != "base64":
            raise ValueError("TMX layers must use base64 encoding")

        payload = base64.b64decode("".join((data_node.text or "").split()))
        if compression == "zlib":
            payload = zlib.decompress(payload)
        elif compression not in (None, ""):
            raise ValueError(f"Unsupported TMX compression: {compression}")
        if len(payload) % 4 != 0:
            raise ValueError("Invalid TMX layer byte length")
        return struct.unpack(f"<{len(payload) // 4}I", payload)

    @staticmethod
    def _load_objects(root):
        objects = []
        for group in root.findall("objectgroup"):
            for object_node in group.findall("object"):
                objects.append(
                    MapObject(
                        name=object_node.get("name", ""),
                        type=object_node.get("type", ""),
                        x=float(object_node.get("x", 0)),
                        y=float(object_node.get("y", 0)),
                        width=float(object_node.get("width", 0)),
                        height=float(object_node.get("height", 0)),
                        properties=_read_properties(object_node),
                    )
                )
        return objects
