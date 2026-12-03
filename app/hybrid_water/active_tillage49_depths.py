"""Draft original compartment/horizon admission, pending canonical49 integration."""
import math

def depths(grid,events):
    cells=[];zbottom=0.;previous_horizon=0
    for row in grid:
        horizon=int(row['ISOILLAY']);count=int(row['NCOMP']);height=float(row['HSUBLAY'])
        if horizon not in (previous_horizon,previous_horizon+1) or horizon<1:
            raise ValueError('Tillage depth requires original contiguous soil horizons')
        if count<=0 or not math.isfinite(height) or height<=0:
            raise ValueError('Tillage depth requires positive finite original compartment geometry')
        width=height/count
        for _ in range(count):
            top=-zbottom;zbottom-=width
            cells.append((top,-zbottom,horizon))
        previous_horizon=horizon
    values=[float(v['Z_TILLAGE']) for v in events]
    if not values or any(not math.isfinite(z) or z<0 or z>cells[-1][1] for z in values):
        raise ValueError('Tillage event depth requires finite nonnegative depth inside the original soil grid')
    maximum=max(values)
    # Original det_MNSH starts at node2 and uses strict upper/inclusive lower bounds.
    selected=[(i,h) for i,(top,bottom,h) in enumerate(cells,1) if i>=2 and maximum>top and maximum<=bottom]
    if len(selected)!=1:
        raise ValueError('Original tillage maximum depth does not define a compartment in det_MNSH')
    node,horizon=selected[0]
    botcom={h:i for i,(_,_,h) in enumerate(cells,1)}
    if node!=botcom[horizon]:
        raise ValueError('Original tillage maximum depth must select the final compartment of a complete soil horizon')
    # Original Change_Bdens defaults NumSoilHo=1; zero event reaches that fallback.
    event_horizons=[1 if z==0 else next(h for top,bottom,h in cells if z>top and z<=bottom) for z in values]
    return dict(maximum_depth=maximum,maximum_compartment=node,maximum_horizon=horizon,event_horizons=event_horizons,cells=cells)
