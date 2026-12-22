# Test results

SpacemiT stores each test result in a YAML file whose filename matches its `id`. Copy `_template.yaml` and replace every placeholder with observed values.

- External developer submissions use source level B and review status `Pending verification`.
- Results directly provided or confirmed by upstream maintainers use source level C and review status `Verified`.
- Public information from upstream READMEs, benchmark documents, or releases uses source level D and review status `Pending verification`. It is not an independent SpacemiT test.
- Results produced by SpacemiT or an authorized tester use source level A; set review status according to the actual review.
- Do not commit large logs. Provide a stable link and SHA-256 checksum.

Do not overwrite historical results. Submit corrections as new records and preserve the differences.
