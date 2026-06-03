#!/usr/bin/python
# -*- coding: utf-8 -*-

#    D2N5 VLBM Base Program for Boussinesq Equations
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

class d2n5_bous_period(_d2n5_bous):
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

class d2n5_bous_050_2ord(d2n5_bous_period):
    border_gamma = 0.5

    def border_func(self, x, y):
        areax = np.abs(x-0.5)
        areay = np.abs(y-0.5)
        areax[areax < areay] = areay[areax < areay] # 取最大值 # Take the maximum
        return areax - 0.5 + (0.5 - self.border_gamma)*self.h

class d2n5_bous_025_2ord(d2n5_bous_050_2ord):
    border_gamma = 0.25

class d2n5_bous_075_2ord(d2n5_bous_050_2ord):
    border_gamma = 0.75

class d2n5_bous_050_vbb(d2n5_bous_050_2ord):
    @property
    def l(self): return np.zeros((self.Nx, self.Ny, len(self.E)), dtype=float)

    def border_condition(self, nextf) -> np.ndarray:
        '''Apply Dirichlet Border or Periodic Border which setted by method `border_func`
        视情况使用Dirichlet边界或周期边界'''
        pb, ub, vb, tb = self.exact(self.borderX, self.borderY)
        # For the rho, u, v term, see 
        # https://github.com/xyy2024/TRT_VLBM_Paper_2025
        delta_rho_border = np.zeros((self.Nx, self.Ny, 5))
        delta_rho_border[:,:,0] += ub[:,:,0]
        delta_rho_border[:,:,1] += vb[:,:,1]
        delta_rho_border[:,:,2] -= ub[:,:,2]
        delta_rho_border[:,:,3] -= vb[:,:,3]
        nextf[:,:,:,0] = (
            (1 - self.near_border_numtype)*nextf[:,:,:,0]
            + self.near_border_numtype*(
                self.fstar[:,:,self.opp,0]
                + self.h*self.alpha*delta_rho_border
            )/(1+self.l))
        nextf[:,:,:,1] = (
            (1 - self.near_border_numtype)*nextf[:,:,:,1]
            + self.near_border_numtype*(
                - self.fstar[:,:,self.opp,1]
                + 2*self.h*self.a*ub
            )/(1+self.l))
        nextf[:,:,:,2] = (
            (1 - self.near_border_numtype)*nextf[:,:,:,2]
            + self.near_border_numtype*(
                - self.fstar[:,:,self.opp,2]
                + 2*self.h*self.a*vb
            )/(1+self.l))
        # For the theta term, is (feq_ibar + feq_i)[3] = 2aw[3] = 2*a*tb
        nextf[:,:,:,3] = (
            (1 - self.near_border_numtype)*nextf[:,:,:,3]
            + self.near_border_numtype*(
                - self.fstar[:,:,self.opp,3]
                + 2*self.a*tb
            )/(1+self.l))
        return nextf

class d2n5_bous_025_vbb(d2n5_bous_050_vbb):
    border_gamma = 0.25

class d2n5_bous_075_vbb(d2n5_bous_050_vbb):
    border_gamma = 0.75

classes = [(d2n5_bous_050_vbb, d2n5_bous_025_vbb, d2n5_bous_075_vbb), 
           (d2n5_bous_050_2ord, d2n5_bous_025_2ord, d2n5_bous_075_2ord)]

plt.rcParams["font.size"] = 20
plt.rcParams["axes.labelsize"] = 'xx-large'
plt.rcParams["axes.titlesize"] = 'xx-large'
plt.rcParams["figure.labelsize"] = 'large'
plt.rcParams["figure.titlesize"] = 'large'
plt.rcParams["legend.fontsize"] = 27
plt.rcParams["legend.title_fontsize"] = 'large'
plt.rcParams["xtick.labelsize"] = 'large'
plt.rcParams["ytick.labelsize"] = 'large'
plt.rcParams['lines.markersize'] = 20
plt.rcParams['lines.linewidth'] = 4

if __name__ == '__main__':
    rank_graph = rankfig(9, 2, file_name=f'NE03', suptitle='', supxlabel='', supylabel='')
    
    row_id = -1
    for nu_string in ('$\\nu = 0.1,', '$\\nu = 0.01,', '$\\nu = 0.001,'):
        for ka_string in ('\\kappa = 0.1$', '\\kappa = 0.01$', '\\kappa = 0.001$'):
            row_id += 1
            rank_graph[row_id*2].set_ylabel(nu_string + ka_string)
    del nu_string, ka_string, row_id

    rank_graph[0].set_title("Vector-type Bounce Back")
    rank_graph[1].set_title("Local 2nd-order Boundary")

    row_id = -1
    for nu in [0.1, 0.01, 0.001]:
        for kappa in [0.1, 0.01, 0.001]:
            row_id += 1
            for solver_type_id, solver_type in enumerate(classes):
                for Solver in solver_type:
                    h_list = [1/40, 1/80, 1/160, 1/320]
                    EV, ET = [], []
                    for h in h_list:
                        solver:d2n5_bous_050_2ord = Solver(h = h, nu = nu, kappa = kappa)
                        solver.until_time(0.125)
                        _, Ev, Et = solver.get_error()
                        EV.append(Ev)
                        ET.append(Et)
                    rank_graph[row_id*2 + solver_type_id].add_line(h = np.array(h_list), err = np.array(EV), label = f'$E_u$ (\\gamma = {solver.border_gamma})')
                    rank_graph[row_id*2 + solver_type_id].add_line(h = np.array(h_list), err = np.array(ET), label = f'$E_\\theta$ (\\gamma = {solver.border_gamma})')
    rank_graph.fig.tight_layout()
    rank_graph.save()
    rank_graph.show(False)
    del rank_graph