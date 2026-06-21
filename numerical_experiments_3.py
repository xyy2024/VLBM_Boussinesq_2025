#!/usr/bin/python
# -*- coding: utf-8 -*-

import numpy as np
from d2n5_boussinesq import d2n5_bous as _SolverBaseClass
from tools import *

class Solver(_SolverBaseClass):
    U = 0.1

    P0 = 0.1

    def exact(self, X:np.ndarray|None = None, Y:np.ndarray|None = None):
        if X is None: X = self.X
        if Y is None: Y = self.Y

        P = self.P0*np.exp(-self.t)*np.sin(2*np.pi*X)*np.sin(2*np.pi*Y)
        u1 = self.U*np.exp(-self.t)*np.sin(2*np.pi*X)*np.cos(2*np.pi*Y)
        u2 = -self.U*np.exp(-self.t)*np.sin(2*np.pi*Y)*np.cos(2*np.pi*X)
        theta = self.U*np.exp(-self.t)*np.sin(2*np.pi*X)*np.sin(2*np.pi*Y)

        return P, u1, u2, theta

    def get_outerforce(self, X:np.ndarray|None = None, Y:np.ndarray|None = None):
        if X is None: X = self.X
        if Y is None: Y = self.Y

        F1 = 2*np.pi*self.P0*np.exp(-self.t)*np.sin(2*np.pi*Y)*np.cos(2*np.pi*X) + 2*np.pi*self.U**2*np.exp(-2*self.t)*np.sin(2*np.pi*X)*np.sin(2*np.pi*Y)**2*np.cos(2*np.pi*X) + 2*np.pi*self.U**2*np.exp(-2*self.t)*np.sin(2*np.pi*X)*np.cos(2*np.pi*X)*np.cos(2*np.pi*Y)**2 + self.U*self.g1*self.lam*np.exp(-self.t)*np.sin(2*np.pi*X)*np.sin(2*np.pi*Y) + 8*np.pi**2*self.U*self.nu*np.exp(-self.t)*np.sin(2*np.pi*X)*np.cos(2*np.pi*Y) - self.U*np.exp(-self.t)*np.sin(2*np.pi*X)*np.cos(2*np.pi*Y)
        F2 = 2*np.pi*self.P0*np.exp(-self.t)*np.sin(2*np.pi*X)*np.cos(2*np.pi*Y) + 2*np.pi*self.U**2*np.exp(-2*self.t)*np.sin(2*np.pi*X)**2*np.sin(2*np.pi*Y)*np.cos(2*np.pi*Y) + 2*np.pi*self.U**2*np.exp(-2*self.t)*np.sin(2*np.pi*Y)*np.cos(2*np.pi*X)**2*np.cos(2*np.pi*Y) + self.U*self.g2*self.lam*np.exp(-self.t)*np.sin(2*np.pi*X)*np.sin(2*np.pi*Y) - 8*np.pi**2*self.U*self.nu*np.exp(-self.t)*np.sin(2*np.pi*Y)*np.cos(2*np.pi*X) + self.U*np.exp(-self.t)*np.sin(2*np.pi*Y)*np.cos(2*np.pi*X)
        F = np.stack([F1, F2], axis=-1)

        return F

    def get_heatsource(self, X:np.ndarray|None = None, Y:np.ndarray|None = None):
        if X is None: X = self.X
        if Y is None: Y = self.Y

        J = 8*np.pi**2*self.U*self.kappa*np.exp(-self.t)*np.sin(2*np.pi*X)*np.sin(2*np.pi*Y) - self.U*np.exp(-self.t)*np.sin(2*np.pi*X)*np.sin(2*np.pi*Y)

        return J

if __name__ == '__main__':
    rank_graph = rankfig(1, 1, file_name='NE11')
    
    h_list = [1/40, 1/80, 1/160, 1/320]
    EP, EV, ET = [], [], []
    for h in h_list:
        solver = Solver(h = h, nu = 0.01, kappa = 0.01)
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