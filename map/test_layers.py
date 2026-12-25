test_layers = []
test_cats = []
test_ccds = []

test_layers.append(('mdw-halpha', 'MDW H-alpha Survey'))
test_layers.append(('niji', 'Niji quick-look'))
test_layers.append(('lsst', 'LSST DP1'))

from map.recalib_layers import menu as recalib_menu
test_layers.extend(recalib_menu)

# test_layers.append(('cfht-cosmos-cahk', "CFHT CaH+K images"))
# 
# test_layers.append(("suprime-L427", "Suprime IA-L427 filter images"))
# test_layers.append(("suprime-L464", "Suprime IA-L464 filter images"))
# test_layers.append(("suprime-L484", "Suprime IA-L484 filter images"))
# test_layers.append(("suprime-L505", "Suprime IA-L505 filter images"))
# test_layers.append(("suprime-L527", "Suprime IA-L527 filter images"))
