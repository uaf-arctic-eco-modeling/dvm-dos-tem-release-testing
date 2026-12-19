'''Integration coverage for the runnable Example Experiment 0.'''

import os
import pathlib
import subprocess
import sys

import netCDF4 as nc

import pyddt.util.outspec as outspec


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
EXAMPLE = REPO_ROOT / 'pyddt' / 'examples' / 'example_experiment_0.py'
BUNDLE_LOCK = REPO_ROOT / 'testing-data' / 'bundle-lock.json'
INPUT_DIRECTORY = (
    REPO_ROOT
    / 'demo-data'
    / 'cru-ts40_ar5_rcp85_ncar-ccsm4_toolik_field_station_10x10'
)

sys.path.insert(0, str(EXAMPLE.parent))
import example_experiment_0 as example_experiment_0


def test_example_experiment_0_prepares_experiment(tmp_path):
  '''Run the setup-only example and verify its generated inputs.'''
  work_directory = tmp_path / 'example-experiment-0'
  environment = os.environ.copy()
  source_directory = str(REPO_ROOT / 'pyddt' / 'src')
  environment['PYTHONPATH'] = os.pathsep.join(
      filter(None, [source_directory, environment.get('PYTHONPATH')])
  )
  result = subprocess.run(
      [
          sys.executable,
          str(EXAMPLE),
          '--bundle-lock',
          str(BUNDLE_LOCK),
          '--work-dir',
          str(work_directory),
      ],
      cwd=str(REPO_ROOT),
      env=environment,
      capture_output=True,
      text=True,
  )

  assert result.returncode == 0, result.stdout + result.stderr
  assert 'Model execution skipped' in result.stdout
  assert (work_directory / 'config' / 'config.js').is_file()
  assert (work_directory / 'config' / 'output_spec.csv').is_file()
  assert (work_directory / 'run-mask.nc').is_file()

  output_rows = outspec.csv_file_to_data_dict_list(
      work_directory / 'config' / 'output_spec.csv'
  )
  output_by_name = {row['Name']: row for row in output_rows}
  assert output_by_name['GPP']['Monthly'] == 'm'
  assert output_by_name['VEGC']['Yearly'] == 'y'

  with nc.Dataset(work_directory / 'run-mask.nc') as dataset:
    run_mask = dataset.variables['run'][:]
    assert run_mask[0, 0] == 1
    assert run_mask.sum() == 1


def test_example_experiment_0_can_plot_an_existing_experiment(
    tmp_path, monkeypatch
):
  '''Plotting an existing experiment must not recreate its parameters.'''
  work_directory = tmp_path / 'example-experiment-0'
  (work_directory / 'parameters').mkdir(parents=True)
  plot_directory = tmp_path / 'plots'
  calls = []

  def record_plot(output_directory, generated_plot_directory):
    calls.append((output_directory, generated_plot_directory))
    return []

  monkeypatch.setattr(example_experiment_0, 'plot_experiment', record_plot)
  args = example_experiment_0.cmdline_parse([
      '--input-data-path',
      str(INPUT_DIRECTORY),
      '--work-dir',
      str(work_directory),
      '--plot-dir',
      str(plot_directory),
  ])

  assert example_experiment_0.cmdline_run(args) == 0
  assert calls == [(work_directory / 'output', plot_directory)]


def test_example_experiment_0_can_plot_bundle_outputs(tmp_path, monkeypatch):
  '''Plotting can use an output snapshot from the pinned data bundle.'''
  bundle_directory = tmp_path / 'bundle'
  (bundle_directory / 'data' / 'apex_2km_buffer').mkdir(parents=True)
  bundle_output_directory = (
      bundle_directory
      / 'data'
      / 'examples'
      / 'example_experiment_0'
      / 'output'
  )
  bundle_output_directory.mkdir(parents=True)
  plot_directory = tmp_path / 'plots'
  calls = []

  def record_plot(output_directory, generated_plot_directory):
    calls.append((output_directory, generated_plot_directory))
    return []

  monkeypatch.setattr(example_experiment_0, 'ensure_bundle',
                      lambda lock_file: bundle_directory)
  monkeypatch.setattr(example_experiment_0, 'plot_experiment', record_plot)
  args = example_experiment_0.cmdline_parse([
      '--bundle-lock',
      str(tmp_path / 'bundle-lock.json'),
      '--plot-dir',
      str(plot_directory),
  ])

  assert example_experiment_0.cmdline_run(args) == 0
  assert calls == [(bundle_output_directory, plot_directory)]
