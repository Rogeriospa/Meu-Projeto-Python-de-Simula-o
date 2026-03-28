""" 
Representação visual do poço, usando texto (ASCII/emoji). 
Mostra a profundidade atual e o progresso em relação à profundidade máxima.
"""
import itertools
drill_animation = itertools.cycle(["🔻", "🔸", "🔹", "🔺"])

def get_well_visual(depth, max_depth):
    total = 20
    filled = int((depth / max_depth) * total)

    column = ["⬜"] * total

    if filled > 0:
        column[filled - 1 ] = next(drill_animation)  # animação da broca

    column.reverse()
    
    return "\n".join(column)