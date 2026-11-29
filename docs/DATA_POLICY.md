# Data policy and benchmark isolation
- Generated template data in Phase 1 is not teacher-model output. Later teacher/judge integrations must obey provider terms and applicable licensing.
- Do not use model outputs for training when provider terms prohibit it; review terms, privacy, attribution, and data rights.
- Never place the fixed human benchmark into the training or generation pool. Keep benchmark prompts and solutions local and access-restricted where possible.
- Split reproducibly with the fixed seed. The starter benchmark is only a demonstration; expand and verify it independently.
- Dataset version and configuration are recorded with each processed run. Avoid manually editing generated splits; create a new dataset version/config.
