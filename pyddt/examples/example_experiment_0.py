#!/usr/bin/env python
'''Set up and optionally run the Example Experiment 0 single-site run.

This example is intended to run inside the ``dvmdostem-dev`` container. It
uses the repository's Toolik demo input data, prepares one active pixel, and
configures the output variables described in the accompanying tutorial.
Model execution is opt-in because the full experiment is more expensive than
the setup step.
'''

import argparse
from pathlib import Path
import subprocess
import sys
import textwrap

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

import pyddt.util.outspec as outspec
import pyddt.util.runmask as runmask
import pyddt.util.setup_working_directory as setup_working_directory
from pyddt.util.output import load_trsc_dataframe
from pyddt.util.test_data import ensure_bundle


REPO_ROOT = Path(__file__).resolve().parents[2]
BUNDLE_LOCK = REPO_ROOT / 'testing-data' / 'bundle-lock.json'
INPUT_DIRECTORY = (
    REPO_ROOT
    / 'demo-data'
    / 'cru-ts40_ar5_rcp85_ncar-ccsm4_toolik_field_station_10x10'
)
DEFAULT_WORK_DIRECTORY = Path('/data/workflows/docs/example_experiment_0')
DEFAULT_EXECUTABLE = Path('/work/dvmdostem')

OUTPUT_SELECTIONS = (
    ('RHSOM', 'm'),
    ('RG', 'm'),
    ('RM', 'm'),
    ('TLAYER', 'l', 'm'),
    ('GPP', 'm', 'p'),
    ('VEGC', 'y'),
    ('ALD', 'y'),
    ('CMTNUM', 'y'),
    ('SHLWC', 'y', 'l'),
    ('SHLWDZ', 'y', 'l'),
    ('DEEPC', 'y', 'l'),
    ('DEEPDZ', 'y', 'l'),
    ('MINEC', 'y', 'l'),
    ('LAYERDZ', 'y'),
    ('LAYERDEPTH', 'y'),
    ('LAYERTYPE', 'y'),
)


def prepare_experiment(input_directory, work_directory, force=False):
  '''Create and configure the Example Experiment 0 working directory.

  Parameters
  ----------
  input_directory : pathlib.Path
    Directory containing the Toolik demo input NetCDF files.
  work_directory : pathlib.Path
    Directory where the model run will be created.
  force : bool
    Replace an existing working directory when true.

  Returns
  -------
  pathlib.Path
    The configured model working directory.
  '''
  setup_arguments = [
      '--input-data-path',
      str(input_directory),
  ]
  if force:
    setup_arguments.append('--force')
  setup_arguments.append(str(work_directory))
  setup_working_directory.cmdline_entry(setup_arguments)

  run_mask = work_directory / 'run-mask.nc'
  runmask.cmdline_entry(['--reset', str(run_mask)])
  runmask.cmdline_entry(['--yx', '0', '0', str(run_mask)])

  output_specification = work_directory / 'config' / 'output_spec.csv'
  outspec.cmdline_entry([str(output_specification), '--empty'])
  for selection in OUTPUT_SELECTIONS:
    outspec.cmdline_entry([
        str(output_specification),
        '--on',
        *selection,
    ])

  return work_directory


def run_experiment(work_directory, executable=DEFAULT_EXECUTABLE):
  '''Run all stages of Example Experiment 0.

  Parameters
  ----------
  work_directory : pathlib.Path
    Configured model working directory.
  executable : pathlib.Path
    Path to the ``dvmdostem`` executable.

  Returns
  -------
  int
    The model process return code.
  '''
  command = [
      str(executable),
      '-l',
      'warn',
      '--force-cmt',
      '5',
      '-p',
      '100',
      '-e',
      '1000',
      '-s',
      '250',
      '-t',
      '115',
      '-n',
      '85',
  ]
  result = subprocess.run(command, cwd=str(work_directory), check=False)
  if result.returncode != 0:
    raise RuntimeError(
        'Example Experiment 0 failed with return code '
        f'{result.returncode}.'
    )
  return result.returncode


def calculate_nee(output_directory):
  '''Calculate monthly net ecosystem exchange from model outputs.

  Parameters
  ----------
  output_directory : pathlib.Path
    Directory containing the transient and scenario output files.

  Returns
  -------
  pandas.Series
    Monthly NEE, calculated as ecosystem GPP minus autotrophic and
    heterotrophic respiration.
  '''
  output_directory = str(output_directory)
  rhsom, _ = load_trsc_dataframe(
      'RHSOM', 'monthly', px_y=0, px_x=0, fileprefix=output_directory)
  rm, _ = load_trsc_dataframe(
      'RM', 'monthly', px_y=0, px_x=0, fileprefix=output_directory)
  rg, _ = load_trsc_dataframe(
      'RG', 'monthly', px_y=0, px_x=0, fileprefix=output_directory)
  gpp, _ = load_trsc_dataframe(
      'GPP', 'monthly', px_y=0, px_x=0, fileprefix=output_directory)
  return gpp.sum(axis=1) - rhsom.iloc[:, 0] - rm.iloc[:, 0] - rg.iloc[:, 0]


def _decade_mask(index, start_year, end_year):
  return (index.year >= start_year) & (index.year <= end_year)


def plot_nee(output_directory, plot_directory):
  '''Plot monthly net ecosystem exchange.'''
  nee = calculate_nee(output_directory)
  figure, axes = plt.subplots(2, 1, figsize=(8, 6), constrained_layout=True)
  axes[0].plot(nee.index, nee, color='black')
  axes[0].set_ylabel('NEE')
  axes[1].plot(nee.loc['1940':'1950'].index, nee.loc['1940':'1950'])
  axes[1].set_ylabel('NEE')
  axes[1].set_xlabel('Year')
  path = Path(plot_directory) / 'nee.png'
  figure.savefig(path, dpi=120)
  plt.close(figure)
  return path


def plot_active_layer_depth(output_directory, plot_directory):
  '''Plot active layer depth across the transient and scenario stages.'''
  data, meta = load_trsc_dataframe(
      'ALD', 'yearly', px_y=0, px_x=0, fileprefix=str(output_directory))
  figure, axis = plt.subplots(figsize=(8, 4), constrained_layout=True)
  axis.plot(data.index, data.iloc[:, 0], label='ALD')
  axis.axvline(data.index[115], linestyle='dotted', color='red')
  axis.set_xlabel('Year')
  axis.set_ylabel('ALD ({})'.format(meta['var_units']))
  path = Path(plot_directory) / 'active-layer-depth.png'
  figure.savefig(path, dpi=120)
  plt.close(figure)
  return path


def plot_seasonal_gpp(output_directory, plot_directory):
  '''Plot decadal mean and standard deviation of monthly ecosystem GPP.'''
  data, meta = load_trsc_dataframe(
      'GPP', 'monthly', px_y=0, px_x=0, fileprefix=str(output_directory))
  ecosystem_gpp = data.sum(axis=1)
  figure, axis = plt.subplots(figsize=(8, 4), constrained_layout=True)
  for start_year, end_year in ((1990, 1999), (2040, 2049), (2090, 2099)):
    selected = ecosystem_gpp[_decade_mask(ecosystem_gpp.index, start_year, end_year)]
    mean = selected.groupby(selected.index.month).mean()
    standard_deviation = selected.groupby(selected.index.month).std()
    axis.plot(mean.index, mean, label='{}-{}'.format(start_year, end_year))
    axis.fill_between(
        mean.index,
        mean - standard_deviation,
        mean + standard_deviation,
        alpha=0.2,
    )
  axis.set_xlabel('Month')
  axis.set_ylabel('GPP ({})'.format(meta['var_units']))
  axis.legend()
  path = Path(plot_directory) / 'seasonal-gpp.png'
  figure.savefig(path, dpi=120)
  plt.close(figure)
  return path


def plot_soil_temperature(output_directory, plot_directory):
  '''Plot mean summer soil temperature by layer for three decades.'''
  data, meta = load_trsc_dataframe(
      'TLAYER', 'monthly', px_y=0, px_x=0, fileprefix=str(output_directory))
  summer = data[data.index.month.isin((6, 7, 8))]
  figure, axis = plt.subplots(figsize=(8, 4), constrained_layout=True)
  for start_year, end_year in ((1990, 1999), (2040, 2049), (2090, 2099)):
    selected = summer[_decade_mask(summer.index, start_year, end_year)]
    mean = selected.mean(axis=0)
    axis.plot(np.arange(len(mean)), mean, marker='o',
              label='{}-{}'.format(start_year, end_year))
  axis.set_xlabel('Soil layer')
  axis.set_ylabel('Temperature ({})'.format(meta['var_units']))
  axis.legend()
  path = Path(plot_directory) / 'soil-temperature.png'
  figure.savefig(path, dpi=120)
  plt.close(figure)
  return path


def plot_experiment(output_directory, plot_directory):
  '''Generate all Example Experiment 0 plots.

  Parameters
  ----------
  output_directory : pathlib.Path
    Directory containing the model output files.
  plot_directory : pathlib.Path
    Directory where generated PNG files should be written.

  Returns
  -------
  list of pathlib.Path
    Generated plot files.
  '''
  Path(plot_directory).mkdir(parents=True, exist_ok=True)
  return [
      plot_nee(output_directory, plot_directory),
      plot_active_layer_depth(output_directory, plot_directory),
      plot_seasonal_gpp(output_directory, plot_directory),
      plot_soil_temperature(output_directory, plot_directory),
  ]


def cmdline_define():
  '''Define the command-line interface for the example.'''
  parser = argparse.ArgumentParser(
      formatter_class=argparse.RawDescriptionHelpFormatter,
      description=textwrap.dedent('''
        Prepare and optionally run the Example Experiment 0 single-site
        dvmdostem experiment.
      '''),
  )
  parser.add_argument(
      '--input-data-path',
      type=Path,
      default=INPUT_DIRECTORY,
      help=textwrap.dedent('''\
        Directory containing compatible model input data. Ignored when
        --bundle-lock is provided.'''),
  )
  parser.add_argument(
      '--bundle-lock',
      type=Path,
      help=textwrap.dedent('''\
        Use the pinned test-data bundle and its apex_2km_buffer input
        directory instead of the local demo data.'''),
  )
  parser.add_argument(
      '--work-dir',
      type=Path,
      default=DEFAULT_WORK_DIRECTORY,
      help=textwrap.dedent('''\
        Directory where the model experiment will be created.'''),
  )
  parser.add_argument(
      '--executable',
      type=Path,
      default=DEFAULT_EXECUTABLE,
      help=textwrap.dedent('''\
        Path to the dvmdostem executable used with --run.'''),
  )
  parser.add_argument(
      '--force',
      action='store_true',
      help=textwrap.dedent('''\
        Replace an existing experiment directory.'''),
  )
  parser.add_argument(
      '--run',
      action='store_true',
      help=textwrap.dedent('''\
        Run all model stages after preparing the experiment.'''),
  )
  parser.add_argument(
      '--plot-dir',
      type=Path,
      help=textwrap.dedent('''\
        Generate the example plots in this directory after setup or a run.'''),
  )
  return parser


def cmdline_parse(argv=None):
  '''Parse command-line arguments for the example.'''
  parser = cmdline_define()
  args = parser.parse_args(argv)
  if args.bundle_lock is None and not args.input_data_path.is_dir():
    parser.error(
        f'Input data directory does not exist: {args.input_data_path}'
    )
  if args.run and not args.executable.is_file():
    parser.error(
        f'Model executable does not exist: {args.executable}'
    )
  return args


def cmdline_run(args):
  '''Prepare the example experiment and optionally run the model.'''
  input_directory = args.input_data_path
  output_directory = args.work_dir / 'output'
  bundle_output_directory = None
  if args.bundle_lock is not None:
    bundle_directory = ensure_bundle(args.bundle_lock)
    input_directory = bundle_directory / 'data' / 'apex_2km_buffer'
    bundle_output_directory = (
        bundle_directory
        / 'data'
        / 'examples'
        / 'example_experiment_0'
        / 'output'
    )
    if args.plot_dir is not None and bundle_output_directory.is_dir():
      output_directory = bundle_output_directory
  plotting_existing_experiment = (
      args.plot_dir is not None
      and not args.run
      and (
          args.work_dir.exists()
          or (
              bundle_output_directory is not None
              and bundle_output_directory.is_dir()
          )
      )
      and not args.force
  )
  if plotting_existing_experiment:
    if output_directory == bundle_output_directory:
      print(f'Using bundled experiment output: {output_directory}')
    else:
      print(f'Using existing experiment directory: {args.work_dir}')
  else:
    prepare_experiment(
        input_directory,
        args.work_dir,
        force=args.force,
    )
  print(f'Experiment directory: {args.work_dir}')
  if args.run:
    run_experiment(args.work_dir, executable=args.executable)
    print('Model stages completed.')
  else:
    print('Model execution skipped; rerun with --run to execute the experiment.')
  if args.plot_dir is not None:
    plot_experiment(output_directory, args.plot_dir)
    print(f'Plots written to: {args.plot_dir}')
  return 0


def cmdline_entry(argv=None):
  '''Parse arguments and run the example.'''
  args = cmdline_parse(argv)
  return cmdline_run(args)


def main(argv=None):
  '''Run Example Experiment 0 from the command line.'''
  return cmdline_entry(argv=argv)


if __name__ == '__main__':
  sys.exit(cmdline_entry())
