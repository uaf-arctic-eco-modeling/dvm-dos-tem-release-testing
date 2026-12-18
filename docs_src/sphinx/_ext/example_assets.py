'''Sphinx directive for optional, build-local example assets.'''

import html
from pathlib import Path
import posixpath

from docutils import nodes
from docutils.parsers.rst import Directive
from docutils.parsers.rst import directives


class ExamplePlot(Directive):
  '''Include a generated plot when it exists, otherwise explain its absence.'''

  required_arguments = 1
  option_spec = {
      'alt': directives.unchanged,
      'width': directives.length_or_percentage_or_unitless,
  }

  def run(self):
    env = self.state.document.settings.env
    build_directory = Path(env.app.outdir).parent
    asset = build_directory / self.arguments[0]
    if not asset.is_file():
      paragraph = nodes.paragraph()
      paragraph += nodes.emphasis(
          text='Plot asset not generated; run Example Experiment 0 with the '
               '--plot-dir option to include it in this build.'
      )
      return [paragraph]
    uri = posixpath.relpath(
        asset,
        Path(env.app.outdir) / Path(env.docname).parent,
    )
    attributes = [
        'src="{}"'.format(html.escape(uri, quote=True)),
        'alt="{}"'.format(
            html.escape(self.options.get('alt', ''), quote=True)
        ),
    ]
    if 'width' in self.options:
      attributes.append(
          'width="{}"'.format(
              html.escape(self.options['width'], quote=True)
          )
      )
    return [
        nodes.raw(
            '',
            '<img {} />'.format(' '.join(attributes)),
            format='html',
        )
    ]


def setup(app):
  '''Register the optional example-plot directive.'''
  app.add_directive('example-plot', ExamplePlot)
  return {'version': '1.0', 'parallel_read_safe': True}
