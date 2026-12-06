# OpenAPI v2 Interactive Explorer

The canonical OpenAPI 3.1 contract for `tantra serve` (`/api/v2`) is bundled directly with this site at [`openapi.v2.json`](openapi.v2.json) and generated from `tantra-runtime/crates/tantra-runtime-api-rest/schema/openapi.v2.json`.

- **Table reference**: [API Specification](api-reference.md)
- **Raw OpenAPI JSON**: [`openapi.v2.json`](openapi.v2.json)
- **Live runtime Swagger UI**: `GET /docs` on a running `tantra serve` instance

<div id="redoc-container"></div>
<script src="https://cdn.redoc.ly/redoc/latest/bundles/redoc.standalone.js"></script>
<script>
  if (typeof Redoc !== "undefined") {
    Redoc.init("../openapi.v2.json", {}, document.getElementById("redoc-container"));
  }
</script>
