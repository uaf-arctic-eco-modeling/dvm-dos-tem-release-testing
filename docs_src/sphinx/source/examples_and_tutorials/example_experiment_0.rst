.. # with overline, for parts
   * with overline, for chapters
   =, for sections
   -, for subsections
   ^, for subsubsections
   ", for paragraphs


#######################################
EE 0 - Single Site Run
#######################################

Example Experiment 0 demonstrates a complete single-site simulation using the
Toolik demo input data. It prepares one active pixel, configures representative
monthly and yearly outputs, and can optionally run all model stages.

The runnable source is kept in ``pyddt/examples/example_experiment_0.py``.
The documentation includes that file without executing it, so documentation
builds do not depend on generated model outputs or a pre-existing experiment
directory.

Here we have designed a small experiment with answers to the unknowns posed in
:ref:`setting up a run <examples_and_tutorials/basic_model_run:setting up a dvmdostem run>`


.. list-table::
   :widths: 40 60

   * - **Question**
     - **Answer**
   * - | Where on your computer you want to store
       | your model run(s)?
     - ``/data/workflows/docs/example_experiment_0/``
   * - | What spatial (geographic) area you want
       | to run?
     - | Toolik, pixels (0,0), (1,1), (2,2)
       | ``/work/demo-data/cru-ts40_ar5_rcp85_ncar-ccsm4_toolik_field_station_10x10/``
   * - What variables you want to output?
     - | GPP: monthly, by PFT
       | RHSOM, RG, RM: monthly
       | TLAYER: monthly by layer
       | VEGC: yearly
       | ALD: yearly
       | CMTNUM: yearly
       | LAYERDZ, LAYERDEPTH, LAYERTYPE: yearly
       | SHLWC, SHLWDZ: yearly
       | DEEPC, DEEPDZ: yearly
       | MINEC: yearly
   * - Which stages to run and for how many years?
     - All stages, pr 100, eq 1000, sp 250, tr 115, sc 85 
   * - | Is the community type (CMT) fixed or driven by 
       | input vegetation.nc map?
     - Force to CMT05
   * - | For which stages should the output files be 
       | generated and saved?
     - sp, tr, sc
   * - | Calibration settings if necessary
       | (i.e. ``--cal-mode``)?
     - No
   * - | Any other command line options or environment
       | settings?
     - No


************************
Run the example
************************

The example is intended to run inside the ``dvmdostem-dev`` Docker service.
From the repository root:

.. code-block:: shell

   $ docker compose up -d dvmdostem-dev
   $ docker compose exec -T dvmdostem-dev \
       python pyddt/examples/example_experiment_0.py

The setup-only command creates the experiment under
``/data/workflows/docs/example_experiment_0``. It creates:

* a working directory configured to reference the Toolik demo inputs;
* a run mask with only pixel ``(0, 0)`` enabled;
* an output specification containing the variables used by this example; and
* the configuration and parameter files required by the model.

To run the model after preparing the directory, pass ``--run``:

.. code-block:: shell

   $ docker compose exec -T dvmdostem-dev \
       python pyddt/examples/example_experiment_0.py --run

The full run uses the documented settings: 100 pre-run years, 1000 equilibrium
years, 250 spinup years, 115 transient years, and 85 scenario years, forced to
community type 5. This is intentionally opt-in because it is substantially
more expensive than setup.

Use ``--work-dir`` to choose another location, ``--force`` to replace an
existing experiment, and ``--input-data-path`` to use another compatible input
directory:

.. code-block:: shell

   $ docker compose exec -T dvmdostem-dev \
       python pyddt/examples/example_experiment_0.py \
       --work-dir /data/workflows/my-example-experiment

************************
Runnable source
************************

.. literalinclude:: ../../../../pyddt/examples/example_experiment_0.py
   :language: python
   :linenos:

************************
How this is tested
************************

The setup path is covered by
``pyddt/tests/test_example_experiment_0.py`` and is registered as the
``example-experiment-0-workflow`` Integration test. The test verifies that the
example remains synchronized with the current working-directory, run-mask, and
output-specification utilities without running the long model experiment.

.. code-block:: shell

   $ ./scripts/test.sh integration --size medium
