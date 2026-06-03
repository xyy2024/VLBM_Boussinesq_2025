#!/usr/bin/python
# -*- coding: utf-8 -*-
import numpy as np
from d2n5_boussinesq import d2n5_bous
from tools import rankfig

# Flow from W.Yong and W.Zhao's paper

if __name__ == '__main__':
    rank_graph = rankfig(1, 1, file_name='NE01')
    rank_graph[0].set_title('Error')
    
    h_list = [1/40, 1/80, 1/160, 1/320]
    EP, EV, ET = [], [], []
    for h in h_list:
        solver = d2n5_bous(h = h, nu = 0.01, kappa = 0.01)
        solver.until_time(0.125)
        Ep, Ev, Et = solver.get_error()
        EP.append(Ep)
        EV.append(Ev)
        ET.append(Et)
    rank_graph[0].add_line(h = np.array(h_list), err = np.array(EP), label = '$E_p$')
    rank_graph[0].add_line(h = np.array(h_list), err = np.array(EV), label = '$E_u$')
    rank_graph[0].add_line(h = np.array(h_list), err = np.array(ET), label = '$E_\\theta$')
    rank_graph.fig.tight_layout()
    rank_graph.save()
    rank_graph.show(False)
    del rank_graph