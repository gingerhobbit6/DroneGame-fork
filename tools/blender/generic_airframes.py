"""Unmarked class representatives, derived from the project's original meshes.

The game classes do not identify a manufacturer. They reuse researched exterior
families, uniformly fitted to the class's nominal span, never to engineering CAD.
"""

import bpy

from cots_fpv import build_fpv7inch
from drone_studio import asset_bounds
from kvn_airframe import build_kvn
from orlan_airframe import build_orlan
from shahed_airframe import build_shahed


def _representative(m, root, builder, span):
    body = bpy.data.objects.new("Representative airframe", None)
    bpy.context.collection.objects.link(body)
    body.parent = root
    motions = builder(m, body)
    bounds = asset_bounds(root)
    factor = span / bounds["size"][0]
    body.scale = (factor,) * 3
    body.location = tuple(-value * factor for value in bounds["centre"])
    return motions


def build_spotter(m, root):
    return _representative(m, root, build_orlan, 3.0)


def build_fo(m, root):
    return _representative(m, root, build_kvn, .35)


def build_fpv(m, root):
    return _representative(m, root, build_fpv7inch, .35)


def build_fw(m, root):
    return _representative(m, root, build_shahed, 2.5)
