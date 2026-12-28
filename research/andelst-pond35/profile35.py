"""Reconstruct the deepest zero-pressure crossing for selected Andelst endpoints."""
import json
from pathlib import Path
import numpy as np


def describe(head, z, reported):
    negative = np.flatnonzero(head < 0)
    if not len(negative) or negative[-1] == len(head)-1:
        raise ValueError('Interior water table expected')
    i = int(negative[-1])
    g = z[i+1]+head[i+1]/(head[i+1]-head[i])*(z[i]-z[i+1])
    if abs(g-reported)>1e-8:
        raise ValueError(f'Interpolated level {g} differs from reported {reported}')
    return dict(gwl_cm=reported,reconstructed_gwl_cm=g,
                all_sign_changes_after_node=(np.flatnonzero(np.diff(head<0))+1).tolist(),
                bracket_nodes=[i+1,i+2],z_cm=z[i:i+2].tolist(),pressure_cm=head[i:i+2].tolist())


def profiles(directory, reference, records):
    result = {}
    daily = np.loadtxt(reference)
    for n in (104,297,298,299,300,301,302,303,410,438):
        a = daily[n]
        dz = a[256:368]
        z = -np.cumsum(dz)+dz/2
        raw = (directory/f'day{n}').read_bytes()
        v = np.frombuffer(raw[:-4],'<f8')
        h, t = a[32:144], a[144:256]
        g, u = v[26:138], v[138:250]
        dh = g-h
        dt = u-t
        result[n] = dict(reference=describe(h,z,a[2]),candidate=describe(g,z,v[25]),
                         difference_cm=v[25]-a[2],matrix_difference_cm=records[n-1]['stocks_cm'][0]-a[3],
                         max_abs_pressure_difference_cm=max(abs(dh)),pressure_node=int(np.argmax(abs(dh)))+1,
                         max_abs_theta_difference=max(abs(dt)),theta_node=int(np.argmax(abs(dt)))+1)
    return result
