#!/usr/bin/python
# -*- coding: utf-8 -*-

#    D2N5 VLBM for Boussinesq Equations (Numerical Experiments 4)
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
from tools import gridfig, prt_2d, prt_mask_2d
import os

# RB

class d2n5_bous(_d2n5_bous):
    g1 = 0
    g2 = -10 # Point down
    lam = 0.001

    def __init__(self, h=0.1, nu=1 / 6, kappa=1 / 12, max_temprature = 1):
        self.max_temprature = max_temprature
        return super().__init__(h, nu, kappa)

    def init_exact(self):
        p = np.zeros(self.X.shape)
        u = np.zeros(self.X.shape)
        v = 0.0001*np.sin(2*math.pi*self.X) #*(1-self.Y)*self.Y
        theta = self.max_temprature*(1 - 2*self.Y)
        return p, u, v, theta

    def exact(self, x:np.ndarray|None = None, y:np.ndarray|None = None):
        if x is None: x = self.X
        if y is None: y = self.Y

        p = np.zeros(x.shape)
        u = np.zeros(x.shape)
        v = np.zeros(x.shape)
        theta = self.max_temprature*(1 - 2*y)
        return p, u, v, theta
    
    def border_func(self, x, y):
        areay = np.abs(y-0.5)
        return areay - 0.5

def fig_setting(self, numer):
    log = self.save.prefix + "_log.py"
    fig, axs = gridfig(1, 3, log = log)
    prt_2d(self.x, self.y, numer[0], fig=fig, ax=axs[0], title="$p$")
    prt_2d(self.x, self.y, numer[1], numer[2], fig=fig, ax=axs[1], title="$u$")
    prt_2d(self.x, self.y, numer[3], fig=fig, ax=axs[2], title="$\\theta$")
    for i in range(len(axs)):
        prt_mask_2d(axs[i], (self.xmin, self.xmax), (self.ymin, self.ymax), lambda x, y: self.border_func(x, y))
    return fig, axs

if __name__ == '__main__':
    nu_list = [0.1, 0.01, 0.001]
    kappa_list = [0.1, 0.01, 0.001]
    temp_list = [0.5, 1, 2.5, 5, 10, 25, 50, 100, 250]
    done_list = os.listdir('graphic\\NE04')
    for nu_index in range(0, 3):
        for kappa_index in range(0, 4):
            for temp in temp_list:
                Ra = round(temp*0.02/nu_list[nu_index]/kappa_list[kappa_index])
                folder_name = f'NE06_Ra{Ra}_nu{nu_index}_kappa{kappa_index}_dt{temp}'
                tested = False
                for done in done_list:
                    if folder_name in done:
                        tested = True
                        break
                if not tested:
                    solver = d2n5_bous(h = 1/80, nu = nu_list[nu_index], kappa = kappa_list[kappa_index], max_temprature = temp)
                    solver.save.dir = "graphic\\NE04\\" + folder_name
                    solver.animation(time = 80)
