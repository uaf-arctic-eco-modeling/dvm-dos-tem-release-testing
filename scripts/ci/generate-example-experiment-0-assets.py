#!/usr/bin/env python
'''Generate ignored Sphinx assets for Example Experiment 0.

The model output directory may be a locally generated run or an output
snapshot extracted from the pinned test-data bundle. The generated images are
build artifacts, not documentation source files.
'''

import argparse
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / 'pyddt' / 'examples'))
sys.path.insert(0, str(REPO_ROOT / 'pyddt' / 'src'))

import example_experiment_0
from pyddt.util.test_data import ensure_bundle


DEFAULT_PLOT_DIRECTORY = (
    REPO_ROOT
    / 'docs_src'
    / 'sphinx'
    / 'source'
    / '_generated'
    / 'example_experiment_0'
)


def cmdline_define():
  '''Define the asset-generation command line.'''
  parser = argparse.ArgumentParser(
      description='Generate Example Experiment 0 documentation plots.'
  )
  parser.add_argument(
      '--output-directory',
      type=Path,
      help='Directory containing Example Experiment 0 output NetCDF files.',
  )
  parser.add_argument(
      '--bundle-lock',
      type=Path,
      help='Pinned bundle containing examples/example_experiment_0/output.',
  )
  parser.add_argument(
      '--plot-directory',
      type=Path,
      default=DEFAULT_PLOT_DIRECTORY,
      help='Ignored Sphinx asset directory for generated PNG files.',
  )
  return parser


def cmdline_run(args):
  '''Generate plot files from a model output directory or bundle snapshot.'''
  if (args.output_directory is None) == (args.bundle_lock is None):
    raise ValueError('Provide exactly one of --output-directory or --bundle-lock.')
  if args.bundle_lock is not None:
    bundle_directory = ensure_bundle(args.bundle_lock)
    output_directory = bundle_directory / 'examples' / 'example_experiment_0' / 'output'
  else:
    output_directory = args.output_directory
  paths = example_experiment_0.plot_experiment(
      output_directory,
      args.plot_directory,
  )
  for path in paths:
    print(path)
  return 0


def main(argv=None):
  '''Generate Example Experiment 0 documentation assets.'''
  args = cmdline_define().parse_args(argv)
  return cmdline_run(args)


if __name__ == '__main__':
  sys.exit(main())
