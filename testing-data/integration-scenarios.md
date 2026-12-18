# Integration scenarios

Integration scenarios are executable checks of user-facing model workflows.
They run independently from documentation rendering and use the same pinned
Test-data bundle locally and in CI.

## Basic model run

- **Scenario:** `pyddt/tests/test_runnable_example.py`
- **Harness command:** `./scripts/test.sh integration --size medium`
- **Owner:** `@model-maintainers`
- **Purpose:** Set up one enabled pixel, run all model stages for one year,
  force community type 5, and verify that the executable completes the run.
- **Bundle:** `dvmdostem-standard` release `v0.1.0`
- **Bundle digest:**
  `baf24a515e432f9eb6b9c133a04be893487f1018ab8272be056597d8f9628f64`
- **Input path inside the bundle:** `data/apex_2km_buffer`

The scenario is intentionally shorter than the full tutorial in
`docs_src/sphinx/source/examples_and_tutorials/basic_model_run.rst`. The
tutorial remains instructional documentation; it is not executed while
building the documentation. The integration test exercises the stable,
reproducible command contract separately.

Run the scenario directly inside the development container with:

```bash
pytest -q pyddt/tests/test_runnable_example.py
```

## Sensitivity analysis example

- **Scenario:** `pyddt/tests/test_sensitivity_example.py`
- **Harness command:** `./scripts/test.sh integration --size medium`
- **Owner:** `@model-maintainers`
- **Purpose:** Execute the documented Sensitivity example with one sample and
  verify that its setup artifacts and sample-specific run directory are
  created.
- **Bundle:** `dvmdostem-standard` release `v0.1.0`
- **Bundle digest:**
  `baf24a515e432f9eb6b9c133a04be893487f1018ab8272be056597d8f9628f64`
- **Input path inside the bundle:** `data/apex_2km_buffer`

This scenario intentionally runs the example in setup-only mode. Model
execution and Sensitivity output validation are covered by the dedicated
Sensitivity integration scenarios.

Run the scenario directly inside the development container with:

```bash
pytest -q pyddt/tests/test_sensitivity_example.py
```

## Example Experiment 0

- **Scenario:** `pyddt/tests/test_example_experiment_0.py`
- **Harness command:** `./scripts/test.sh integration --size medium`
- **Owner:** `@model-maintainers`
- **Purpose:** Run the documented Example Experiment 0 setup path and verify
  its working directory, run mask, and output specification.
- **Bundle:** `dvmdostem-standard` release `v0.1.0`
- **Bundle digest:**
  `baf24a515e432f9eb6b9c133a04be893487f1018ab8272be056597d8f9628f64`
- **Input path inside the bundle:** `data/apex_2km_buffer`

This scenario intentionally stops after setup. The full Example Experiment 0
model run is opt-in because it uses a long multi-stage simulation.

Run the scenario directly inside the development container with:

```bash
pytest -q pyddt/tests/test_example_experiment_0.py
```
