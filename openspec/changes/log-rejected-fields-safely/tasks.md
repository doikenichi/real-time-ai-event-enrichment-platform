# Tasks (Day 004, challenge A)

## 1. Spec
- [ ] 1.1 Add the "two unknown fields" scenario; `openspec validate log-rejected-fields-safely --strict` passes

## 2. Tests (red)
- [ ] 2.1 An identity field → one warning record naming the field (pytest `caplog`)
- [ ] 2.2 The refused value appears in no captured log record

## 3. Code (green → refactor)
- [ ] 3.1 The Day 003 validation handler writes one warning with the field names only

## 4. Docs
- [ ] 4.1 arc42 §8: logging without personal data
