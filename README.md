# Pironman 5 — Native Core Candidate

Development milestone: 2026-12-02

## Candidate

- Core commit: ab204167a62d5ecfdd591b022e418cc24e8c205a
- Python SDK: python-pironman 0.4.0
- Documentation commit: 77f5e33292e00dcfd80ac1bc178408ab778e9732
- Native integration scope: read-only monitoring

## Engineering validation

- Native tests: 25/25 passed
- Statement coverage: 100%
- Branch coverage: 100%
- Ruff, Mypy and Pylint passed
- Two physical Pironman 5 Max devices tested
- Quality scale schema: 54/54 rules

## Core validation

- Targeted Hassfest simulation: PASS
- Full repository Hassfest simulation: PASS
- Core metadata generation: PASS
- Actual documented Bronze rules: 16/20

Simulation does not constitute official Bronze compliance.

## Documentation validation

- Markdown lint: PASS
- Textlint: PASS
- Full Astro website build: PASS

## Brands validation

- Official validator Docker build: PASS
- Full repository validation: FAIL
- Images checked: 18804
- Reported issues: 178
- No Pironman-specific entries found in validation log
- Both Pironman PNG assets successfully inspected
- Image dimensions: 256x256 and 512x512

Full Brands compliance has not been established.
Brand assets remain local pending permission.

## Outstanding requirements

- Manufacturer brand permission
- External documentation and brands review
- Actual Bronze compliance
- Regular Hassfest validation without simulation
- Official Core review and acceptance

## Project references

- https://github.com/ChristophKomenda/python-pironman
- https://github.com/ChristophKomenda/pironman5-homeassistant-container
- https://github.com/ChristophKomenda/core/tree/feat/pironman-read-only-integration
- https://github.com/ChristophKomenda/home-assistant.io/tree/docs/pironman5-integration

No upstream PR or production deployment performed.
