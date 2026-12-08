# Tasks (Day 004, drill A)

## 1. Spec
- [ ] 1.1 Read the new scenario "every label in the spec is accepted"; `openspec validate accept-every-detection-label --strict` passes

## 2. Test (red)
- [ ] 2.1 `test_every_label_in_the_spec_is_accepted`, parametrized over the four labels: 3 fail (`vehicle`, `animal`, `package`), 1 passes (`person`)

## 3. Code (green)
- [ ] 3.1 `label` lists exactly the spec's four labels

## 4. Docs
- [ ] 4.1 Regenerate `docs/contracts/schemas/camera-detection.v1.json`; its `enum` shows the four labels
- [ ] 4.2 Archive: `openspec archive accept-every-detection-label -y`
