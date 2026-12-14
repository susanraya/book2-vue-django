"""Write the API's OpenAPI document, the source of the frontend's typed API client.

Run from backend/: `python -m scripts.export_openapi ../frontend/src/api/openapi.json`.
The frontend's `npm run gen:api` runs it, then generates src/api/schema.ts from the file.
drf-spectacular reads the views and serializers; it opens no database connection.
"""

import argparse
import os
from pathlib import Path

import django


def main() -> None:
    parser = argparse.ArgumentParser(description="Write the API's OpenAPI document.")
    parser.add_argument("output", type=Path, help="where to write the JSON document")
    output: Path = parser.parse_args().output
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()
    from drf_spectacular.generators import SchemaGenerator
    from drf_spectacular.renderers import OpenApiJsonRenderer

    schema = SchemaGenerator().get_schema(request=None, public=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(OpenApiJsonRenderer().render(schema) + b"\n")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
