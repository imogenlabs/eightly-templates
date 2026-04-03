# HomelabARR Template Schema

JSON Schema (draft-07) for validating Docker Compose templates used in HomelabARR.

The schema validates structure, not values -- templates use `${VAR}` syntax extensively, so string values are not constrained.

## Validation

### Using ajv-cli (Node.js)

First convert YAML to JSON, then validate:

```bash
# Install tools
npm install -g ajv-cli js-yaml

# Convert and validate in one shot
npx js-yaml my-template.yml | npx ajv validate -s schema/template.schema.json -d /dev/stdin
```

### Using Python

```bash
pip install pyyaml jsonschema
```

```python
import json, yaml, jsonschema

with open("schema/template.schema.json") as f:
    schema = json.load(f)

with open("my-template.yml") as f:
    template = yaml.safe_load(f)

jsonschema.validate(template, schema)
print("Valid.")
```

### Using yq + ajv (no Python needed)

```bash
# Install yq (brew install yq) and ajv-cli
yq -o json my-template.yml | npx ajv validate -s schema/template.schema.json -d /dev/stdin
```

## What it checks

- `services` key is required, must contain at least one service
- Each service must have an `image` field
- Standard Docker Compose fields are typed (environment, volumes, ports, labels, networks, healthcheck, deploy, etc.)
- Top-level `networks` and `volumes` are validated
- `additionalProperties` is allowed on services to handle less common Docker Compose options

## What it does NOT check

- Variable syntax (`${VAR}`) correctness
- Whether referenced networks/volumes are defined
- Image tag validity
- Port conflicts
