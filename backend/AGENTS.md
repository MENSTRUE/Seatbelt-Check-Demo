# Backend Agent Instructions

- Keep API, core, inference, schemas, and services modular.
- Never use placeholder predictions as real inference.
- Validate image type, size, and decoding.
- Handle model-loading failures.
- Preserve model class ordering and preprocessing.
- Define explicit API request and response contracts.
- Test success, invalid input, and failure cases.
- Do not claim deployment or inference success without verification.
