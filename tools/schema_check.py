"""A small JSON Schema checker using only the Python standard library.

It supports the subset of JSON Schema (draft 2020-12) used by the schemas in
schema/: type, const, enum, properties, required, additionalProperties
(false only), items, minItems, uniqueItems, minLength, pattern, minimum, and
$ref to a local "#/$defs/..." or to another schema file in the same folder.
Any other keyword in a schema raises an error, so a schema can't silently ask
for a check this code doesn't do.
"""

import json
import re
from pathlib import Path

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schema"

_SUPPORTED = {
    "$schema", "$id", "$defs", "$ref", "title", "description",
    "type", "const", "enum", "properties", "required", "additionalProperties",
    "items", "minItems", "uniqueItems", "minLength", "pattern", "minimum",
}

_TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


def load_schema(name, schema_dir=SCHEMA_DIR):
    with open(Path(schema_dir) / name, encoding="utf-8") as f:
        return json.load(f)


class Validator:
    def __init__(self, schema_name, schema_dir=SCHEMA_DIR):
        self.schema_dir = Path(schema_dir)
        self._files = {}
        self.root_name = schema_name
        self.root = self._file(schema_name)

    def _file(self, name):
        if name not in self._files:
            self._files[name] = load_schema(name, self.schema_dir)
        return self._files[name]

    def _resolve(self, ref, current_file):
        file_part, _, pointer = ref.partition("#")
        name = file_part or current_file
        node = self._file(name)
        for part in [p for p in pointer.split("/") if p]:
            node = node[part]
        return node, name

    def errors(self, instance):
        """Return a list of error strings; an empty list means valid."""
        out = []
        self._check(instance, self.root, self.root_name, "$", out)
        return out

    def _check(self, value, schema, current_file, path, out):
        unknown = set(schema) - _SUPPORTED
        if unknown:
            raise ValueError(f"unsupported schema keywords {sorted(unknown)} at {path}")

        if "$ref" in schema:
            target, target_file = self._resolve(schema["$ref"], current_file)
            self._check(value, target, target_file, path, out)
            return

        if "type" in schema:
            allowed = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
            if not any(_TYPES[t](value) for t in allowed):
                out.append(f"{path}: expected {' or '.join(allowed)}, got {type(value).__name__}")
                return

        if "const" in schema and value != schema["const"]:
            out.append(f"{path}: must be {schema['const']!r}")
        if "enum" in schema and value not in schema["enum"]:
            out.append(f"{path}: {value!r} is not one of {schema['enum']}")

        if isinstance(value, str):
            if len(value) < schema.get("minLength", 0):
                out.append(f"{path}: shorter than {schema['minLength']} characters")
            if "pattern" in schema and not re.search(schema["pattern"], value):
                out.append(f"{path}: {value!r} does not match {schema['pattern']}")

        if _TYPES["number"](value) and "minimum" in schema and value < schema["minimum"]:
            out.append(f"{path}: {value} is less than {schema['minimum']}")

        if isinstance(value, dict):
            for key in schema.get("required", []):
                if key not in value:
                    out.append(f"{path}: missing required field {key!r}")
            props = schema.get("properties", {})
            if schema.get("additionalProperties") is False:
                for key in value:
                    if key not in props:
                        out.append(f"{path}: unexpected field {key!r}")
            for key, sub in props.items():
                if key in value:
                    self._check(value[key], sub, current_file, f"{path}.{key}", out)

        if isinstance(value, list):
            if len(value) < schema.get("minItems", 0):
                out.append(f"{path}: needs at least {schema['minItems']} item(s)")
            if schema.get("uniqueItems"):
                seen = [json.dumps(v, sort_keys=True) for v in value]
                if len(seen) != len(set(seen)):
                    out.append(f"{path}: items are not unique")
            if "items" in schema:
                for i, v in enumerate(value):
                    self._check(v, schema["items"], current_file, f"{path}[{i}]", out)
