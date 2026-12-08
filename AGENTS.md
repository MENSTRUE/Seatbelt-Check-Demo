# AGENTS.md — Repository Engineering Rules

## 1. Source of Truth

- Existing repository files are authoritative.
- Inspect before modifying.
- Do not invent dataset metadata, metrics, model results, or screenshots.
- Keep implementation and documentation synchronized.

## 2. Fixed Structure

Follow the established 100 Days of Projects structure.

- Preserve notebooks/, models/, reports/, assets/.
- Do not create datasets/.
- Do not rename root directories.
- Do not add root directories without technical justification.
- Use .gitkeep only when required for empty directories.

## 3. Change Management

- Never overwrite existing files without inspection and explicit approval.
- Avoid unrelated refactoring.
- Preserve existing experiment artifacts.
- Explain every structural change.

## 4. Scientific Integrity

- Separate train, validation, and test.
- Select checkpoints using validation only.
- Keep held-out test evaluation independent.
- Record data provenance and split methodology.
- Never fabricate results.

## 5. Model Integrity

- Preserve class order.
- Validate preprocessing and inference contracts.
- Record checkpoint provenance and hashes.
- Verify exported models before claiming success.

## 6. Code Quality

- Use modular architecture.
- Add meaningful tests.
- Validate inputs.
- Handle exceptions explicitly.
- Avoid hardcoded secrets and absolute local paths.

## 7. Security and Privacy

- Never commit .env files or credentials.
- Restrict file upload types and sizes.
- Treat cabin imagery as potentially sensitive.
- Avoid unnecessary image retention.

## 8. Documentation

Update relevant README files and reports when behavior changes.

Label unfinished functionality as planned or not implemented.

## 9. Testing

Run relevant tests after modifications.

Report commands, actual results, failures, and untested areas.

## 10. Delivery

Summarize changed files, verification evidence, known limitations, and next steps.
