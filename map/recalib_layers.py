"""
"Recalib" layers: COSMOS re-reductions by David Schlegel, Dec 2026.

  dr11-recalib       DECam images of DR11, new astrometric + PSF calibrations (grz)
  rubin-recalib      Rubin DP2, same treatment, ~30 visits per filter (grz)
  rubin-recalib-ugr  the same Rubin files, shown as u+g+r

Each also has -model and -resid. Everything is read from data/dr11-recalib and
data/rubin-recalib, including the zoomed-out images (in their scaled/ folders).
"""
import math
import os

from viewer import settings

# layer: (menu label, data directory, bands shown, arcsec/pixel, native zoom)
LAYERS = {
    'dr11-recalib': ('DR11 recalib', 'dr11-recalib', ['g', 'r', 'z'], 0.262, 14),
    'rubin-recalib': ('Rubin recalib', 'rubin-recalib', ['g', 'r', 'z'], 0.200, 15),
    'rubin-recalib-ugr': ('Rubin recalib u+g+r', 'rubin-recalib', ['u', 'g', 'r'], 0.200, 15),
}
# Color stretch, used alike for images, models and residuals. The Rubin coadds
# are 3-5x deeper than DR11, so the DR11 stretch hides their noise. These are
# ~4x steeper at the sky level (2.8x the DR11 scales, and Q=40 rather than 20),
# and saturate at about the same surface brightness as DR11.
#   scales: band=(color plane: 0 red, 1 green, 2 blue; factor on nanomaggies/pixel)
#   m: sky level; Q: larger compresses bright sources more
STRETCH = {
    'rubin-recalib': dict(
        scales=dict(g=(2, 16.8), r=(1, 9.5), z=(0, 6.2)), m=0.025, Q=40),
    'rubin-recalib-ugr': dict(
        scales=dict(u=(2, 22.4), g=(1, 16.8), r=(0, 9.5)), m=0.03, Q=40),
}
KINDS = [('', 'image', 'images'), ('-model', 'model', 'models'),
         ('-resid', 'resid', 'residuals')]

# (name, label) pairs for the menu, and the deepest zoom with real pixels
menu = [(n + suff, '%s %s' % (L[0], plural))
        for n, L in LAYERS.items() for suff, _, plural in KINDS]
native_zoom = dict((n + suff, L[4]) for n, L in LAYERS.items() for suff, _, _ in KINDS)


def get_recalib_layer(name, bands=None):
    """The map layer for one of the names above, or None."""
    base, kind = name, 'image'
    for suff, k, _ in KINDS[1:]:
        if name.endswith(suff):
            base, kind = name[:-len(suff)], k
    if base not in LAYERS:
        return None
    label, dirname, showbands, pixscale, _ = LAYERS[base]
    bands = bands or showbands

    from legacypipe.survey import LegacySurveyData
    from map import views

    class RecalibMixin(object):
        def get_pixel_size_for_scale(self, scale):
            # Same sky area as the 3600-pixel, 0.262-arcsec bricks
            size = 3800 if (scale or 0) >= 6 else 3600
            return int(math.ceil(size * 0.262 / self.pixscale / 4.)) * 4

        def get_rgb(self, imgs, bands, **kwargs):
            st = STRETCH.get(base)
            if st is not None:
                return views.sdss_rgb(imgs, bands, **st)
            return super().get_rgb(imgs, bands, **kwargs)

    parents = {'image': (views.LsDr10Layer,),
               'model': (views.LsDr10ModelLayer,),
               'resid': (views.LsDr10ResidLayer,)}[kind]
    cls = type('Recalib%sLayer' % kind.title(), (RecalibMixin,) + parents, {})
    survey = LegacySurveyData(survey_dir=os.path.join(settings.DATA_DIR, dirname))
    survey.drname = label
    survey.drurl = ''
    args = ()
    if kind == 'resid':
        args = (get_recalib_layer(base, bands), get_recalib_layer(base + '-model', bands))
    layer = cls(*args, name, kind, survey, bands=bands, drname=dirname)
    layer.pixscale = pixscale
    layer.scaleddir = os.path.join(settings.DATA_DIR, dirname, 'scaled')
    return layer
