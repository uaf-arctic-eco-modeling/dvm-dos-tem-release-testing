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

import pyddt.util.outspec as outspec
import pyddt.util.runmask as runmask
import pyddt.util.setup_working_directory as setup_working_directory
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
  if args.bundle_lock is not None:
    bundle_directory = ensure_bundle(args.bundle_lock)
    input_directory = bundle_directory / 'data' / 'apex_2km_buffer'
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
