# Host Unit Tests (Unity + CMock)

This directory holds host-side C unit tests run by Ceedling (Unity + CMock) in CI Stage 3.

## Layout

- test/test_<module>.c -- Unity test suites compiled with host GCC.
- test/support/ -- Minimal HAL boundary stub headers used by CMock.
- ../project.yml -- Ceedling paths, compiler flags, and CMock configuration.

## Mocking STM32 HAL Boundaries

Include a boundary header with the mock_ prefix inside a test file to generate CMock expectations automatically:

```c
#include "unity.h"
#include "mock_hal_boundary.h"
```

Keep target register headers isolated behind a thin C boundary header so host tests compile without ARM CMSIS headers.

## Running Locally

```bash
gem install ceedling --no-document
ceedling test:all
```

For an STM32CubeIDE folder layout, update :paths: :source: and :paths: :include: in project.yml to Core/Src/** and Core/Inc/**.
