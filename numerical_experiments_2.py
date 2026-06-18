#!/usr/bin/python
# -*- coding: utf-8 -*-

#    D2N5 VLBM for Boussinesq Equations (Numerical Experiments 2)
#    Copyright (C) 2025 Xu Yuyang

#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.

#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.

#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <https://www.gnu.org/licenses/>.
# 

import numpy as np
from d2n5_boussinesq import d2n5_bous as _d2n5_bous, math
from tools import rankfig, plt

# Self made solution

class d2n5_bous(_d2n5_bous):
    pressure_scale = 0.0

    g1 = 0
    g2 = -10 # Point down
    lam = 0.001

    def get_outerforce(self):
        F = np.zeros((self.Nx, self.Ny, 2))
        F[:,:,0] = np.sin(2*math.pi*self.X)*self.pressure_scale
        return F
    
    def exact(self, x:np.ndarray|None = None, y:np.ndarray|None = None):
        if x is None: x = self.X
        if y is None: y = self.Y

        A = 0.1
        k = 2*math.pi
        scale_v = math.exp(-self.nu*k**2*self.t)
        if self.nu != self.kappa:
            scale_t = math.exp(-self.kappa*k**2*self.t)
            C = A/(self.nu - self.kappa)*k**(-2)*self.g2*self.lam
            B = C*(scale_v-scale_t)
            theta = A*np.cos(k*x)*scale_t
        else:
            B = -A*self.t*self.g2*self.lam*scale_v
            theta = A*np.cos(k*x)*scale_v


        p = np.cos(k*x)/k*self.pressure_scale+A*np.sin(k*x)/k*self.pressure_scale
        u = np.zeros(x.shape)
        v = B*np.cos(k*x)

        return p, u, v, theta

plt.rcParams["font.size"] = 20
plt.rcParams["axes.labelsize"] = 'xx-large'
plt.rcParams["axes.titlesize"] = 'xx-large'
plt.rcParams["figure.labelsize"] = 'large'
plt.rcParams["figure.titlesize"] = 'large'
plt.rcParams["legend.fontsize"] = 'xx-large'
plt.rcParams["legend.title_fontsize"] = 'large'
plt.rcParams["xtick.labelsize"] = 'large'
plt.rcParams["ytick.labelsize"] = 'large'
plt.rcParams['lines.markersize'] = 20
plt.rcParams['lines.linewidth'] = 4

if __name__ == '__main__':
    index = -1
    rank_graph = rankfig(3, 3, file_name=f'NE02', suptitle='', supxlabel='', supylabel='', legend_type=3)
    rank_graph[0].set_ylabel('$\\nu = 0.1$')
    rank_graph[3].set_ylabel('$\\nu = 0.01$')
    rank_graph[6].set_ylabel('$\\nu = 0.001$')
    rank_graph[0].set_title('$\\kappa = 0.1$')
    rank_graph[1].set_title('$\\kappa = 0.01$')
    rank_graph[2].set_title('$\\kappa = 0.001$')
    for nu in [0.1, 0.01, 0.001]:
        for kappa in [0.1, 0.01, 0.001]:
            index += 1
            h_list = [1/40, 1/80, 1/160, 1/320]
            EV, ET = [], []
            for h in h_list:
                solver = d2n5_bous(h = h, nu = nu, kappa = kappa)
                solver.until_time(0.125)
                _, Ev, Et = solver.get_error()
                EV.append(Ev)
                ET.append(Et)
            rank_graph[index].add_line(h = np.array(h_list), err = np.array(EV), label = '$E_u$')
            rank_graph[index].add_line(h = np.array(h_list), err = np.array(ET), label = '$E_\\theta$')
    rank_graph.fig.tight_layout()
    rank_graph.save()
    rank_graph.show(False)
    del rank_graph