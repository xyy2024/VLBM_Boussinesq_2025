#!/usr/bin/python
# -*- coding: utf-8 -*-

#    D2Q9&D2Q5 Double Distribution Function LBM Program for Boussinesq Equations
#    Copyright (C) 2026 Xu Yuyang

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

from tools import rankfig
import numpy as np
import math
from d2q9__tools import *
from d2q9_exact import u1_exact, u2_exact, p_exact, T_exact

class basic_iteration:
    '''用于基本迭代的基类，提供了迭代到指定步数或指定时间的功能，并且在迭代过程中检查数值溢出。
    要求子类实现iter方法，使得执行一次iter方法即为执行一次迭代步骤。'''
    overflowed = False

    @check_overflow
    @default_error_setting
    def until_step(self, step:int, show_progress:bool = True, catch_ctrl_c: bool = False):
        if show_progress:
            printPercent(0, step, prefix='Iteration: ')
        for step_count in range(step):
            try:
                self.iter()
                if show_progress:
                    printPercent(step_count, step, prefix='\rIteration: ')
            except FloatingPointError as e:
                printPercent(step_count, step, prefix='\rIteration: ', suffix=' stopped with error: ')
                print(e, f'. Now at {self.t}', sep='')
                self.overflowed = True
                return False
            except KeyboardInterrupt as e:
                if catch_ctrl_c:
                    print(f'\rIteration... stopped because user aborted. Now at {self.t}')
                    return True
                raise
        if show_progress:
            print(f'\rIteration: 100.00% complete, the solver time is now {self.t}.')
        return True

    @check_overflow
    @default_error_setting
    def until_time(self, time, show_progress:bool = True, catch_ctrl_c: bool = False):
        if time < self.t:
            print(f'The solver time cannot decrease. Current solver time is {self.t}.')
            return True
        if time == self.t:
            print(f'The solver time is already {self.t}, no need for iteration.')
            return True
        start = self.t
        if show_progress:
            printPercent(self.t-start, time-start, prefix='Iteration: ')
        while self.t < time:
            try:
                self.iter()
                if show_progress:
                    printPercent(self.t-start, time-start, prefix='\rIteration: ')
            except FloatingPointError as e:
                printPercent(self.t-start, time-start, prefix='\rIteration: ', suffix=' stopped with error: ')
                print(e, f'. Now at {self.t}', sep='')
                self.overflowed = True
                return False
            except KeyboardInterrupt as e:
                if catch_ctrl_c:
                    print(f'\rIteration... stopped because user aborted. Now at {self.t}')
                    return True
                raise
        if show_progress:
            print(f'\rIteration: 100.00% complete, the solver time is now {self.t}.')
        return True

class d2q9(basic_iteration):
    '''按顺序实现论文中的内容'''
    def iter(self):
        '''对应论文 (2.1) 式和 (2.2) 式'''
        feq, geq = self.get_eq()
        F = self.get_F()

        f_collision = self.f + (feq - self.f)/self.tau1 + F # (2.1) collision step
        g_collision = self.g + (geq - self.g)/self.tau2     # (2.2) collision step
        
        f_transport = np.zeros(self.f.shape)
        g_transport = np.zeros(self.g.shape)
        for i in range(9):
            f_transport[:,:,i] = circshift(f_collision[:,:,i], shift=self.xi[i])   # (2.1) transport step
        for j in range(5):
            g_transport[:,:,j] = circshift(g_collision[:,:,j], shift=self.zeta[j]) # (2.2) transport step
        
        self.f = f_transport
        self.g = g_transport
        self.iter_count += 1
    
    xi = np.array([(0, 0),                                 # 对应论文 (2.2) 式下面关于 $\xi^\tr$ 的定义
                   (1, 0), (0, 1), (-1, 0), (0, -1), 
                   (1, 1), (-1, 1), (-1, -1), (1, -1)])
    ibar = (0, 3, 4, 1, 2, 7, 8, 5, 6)
    zeta = np.array([(0, 0),                               # 对应论文 (2.2) 式下面关于 $\zeta^\tr$ 的定义
                     (1, 0), (0, 1), (-1, 0), (0, -1)])
    
    def get_eq(self):
        '''对应论文 (2.3) 式'''
        rho = self.get_rho()
        u = self.get_u()
        xi_u = (self.xi[None,None,:,:]*u[:,:,None,:]).sum(axis=(3,))
        u_u = (u[:,:,None,:]*u[:,:,None,:]).sum(axis=(3,))
        feq = self.f_star[None,None,:]*(rho[:,:,None]+3*xi_u+4.5*xi_u**2-1.5*u_u)
        
        T = self.get_T()
        zeta_u = (self.zeta[None,None,:,:]*u[:,:,None,:]).sum(axis=(3,))
        geq = self.g_star[None,None,:]*T[:,:,None]*(1+3*zeta_u)
        return feq, geq
    
    f_star = np.array([4/9] + [1/9]*4 + [1/36]*4)  # 对应论文 (2.3) 式下面关于 $f_i^*$ 的定义
    g_star = np.array([1/3] + [1/6]*4)             # 对应论文 (2.3) 式下面关于 $g_j^*$ 的定义

    # 对应论文 (2.4) 式
    def get_rho(self): return self.f.sum(axis=(2,))
    def get_u(self): return (self.f[:,:,:,None]*self.xi[None,None,:,:]).sum(axis=(2,))
    def get_u1(self): return (self.f[:,:,:]*self.xi[None,None,:,0]).sum(axis=(2,))
    def get_u2(self): return (self.f[:,:,:]*self.xi[None,None,:,1]).sum(axis=(2,))
    def get_T(self): return self.g.sum(axis=(2,))

    # Stability Structure 章节并没有需要实现的内容

    def __init__(self, h = 1/40, nu = 0.01, kappa = 0.01):
        self.h = h
        # self.nu = nu
        # self.kappa = kappa
        self.dx = h
        self.iter_count = 0
        self.get_init()

    @cached_property
    def dt(self): return self.h**2 # (4.3)
    def get_F(self):               # (4.4)
        G = self.get_G()
        L = self.get_L()
        return 3*self.h**2*self.f_star[None,None,:]*(self.xi[None,None,:,:]*(self.h*G + L)[:,:,None,:]).sum(axis=(3,))
    def get_G(self):
        k = np.array([0, 1])
        T0 = self.get_T_reference()
        return self.gravity*self.alpha*k[None,None,:]*T0[:,:,None]
    def get_L(self):
        k = np.array([0, 1])
        T = self.get_T()
        return self.gravity*self.alpha*k[None,None,:]*T[:,:,None]
    def get_uLB(self): return (self.f[:,:,:,None]*self.xi[None,None,:,:]).sum(axis=(2,))/self.h # (5.20)
    def get_pLB(self): return (self.f.sum(axis=(2,))-1)/(3*self.h**2)                           # (5.20)
    def get_TLB(self): return self.g.sum(axis=(2,))/self.h                                      # (5.20)
    def get_init(self):
        from d2q9_init_condition import f_init, g_init
        self.f = f_init(self.X, self.Y, self.t, self.tau1, self.h, self.nu)
        self.g = g_init(self.X, self.Y, self.t, self.tau2, self.h, self.nu)
    @cached_property
    def tau1(self): return 3*self.nu + 0.5
    @cached_property
    def tau2(self): return 3*self.kappa + 0.5
    @cached_property
    def Nx(self): return math.ceil((self.xmax - self.xmin)/self.dx)
    @cached_property
    def Ny(self): return math.ceil((self.ymax - self.ymin)/self.dx)
    @cached_property
    def x(self): return np.arange(self.Nx)*self.h + 0.5*self.h
    @cached_property
    def y(self): return np.arange(self.Ny)*self.h + 0.5*self.h
    @cached_property
    def _node(self): return np.meshgrid(self.x, self.y, indexing='ij')
    @property
    def X(self): return self._node[0]
    @property
    def Y(self): return self._node[1]
    @property
    def t(self): return self.iter_count*self.dt

    # numerical experiments analytical solution and conditions
    def exact(self):
        p = p_exact(self.X, self.Y, self.t, self.nu, self.kappa)
        u1 = u1_exact(self.X, self.Y, self.t, self.nu, self.kappa)
        u2 = u2_exact(self.X, self.Y, self.t, self.nu, self.kappa)
        T = T_exact(self.X, self.Y, self.t, self.nu, self.kappa)
        if not isinstance(p, np.ndarray): p = np.ones(self.X.shape)*p
        if not isinstance(u1, np.ndarray): u1 = np.ones(self.X.shape)*u1
        if not isinstance(u2, np.ndarray): u2 = np.ones(self.X.shape)*u2
        if not isinstance(T, np.ndarray): T = np.ones(self.X.shape)*T
        return p, u1, u2, T
    xmin, xmax = 0, 1
    ymin, ymax = 0, 1
    nu = 0.01
    kappa = 0.01
    U = 0.1
    gravity = 10
    alpha = 0.001
    def get_T_reference(self):
        return np.cos(2*np.pi*self.Y)

    def get_error(self): # (6.1)
        if self.overflowed:
            L2_P = float('nan')
            L2_V = float('nan')
            L2_T = float('nan')
        else:
            exact = self.exact()
            uLB = self.get_uLB()
            numer = self.get_pLB(), uLB[:,:,0], uLB[:,:,1], self.get_TLB()
            
            error = [(exact[i] - numer[i]) for i in range(4)]
            
            L2_P = math.sqrt((error[0]**2).sum()/(exact[0]**2).sum())
            L2_V = math.sqrt((error[1]**2+error[2]**2).sum()/(exact[1]**2+exact[2]**2).sum())
            L2_T = math.sqrt((error[3]**2).sum()/(exact[3]**2).sum())

            # if L2_P > 1: L2_P = float('nan')
            # if L2_V > 1: L2_V = float('nan')
            # if L2_T > 1: L2_T = float('nan')
        
        print(f"Error_P = {L2_P}\tError_U = {L2_V}\tError_T = {L2_T}")
        return L2_P, L2_V, L2_T

h_list = [1/40, 1/80, 1/160, 1/200]
EP, EV, ET = [], [], []
for h in h_list:
    solver = d2q9(h = h)
    # solver.get_error()
    solver.until_time(0.1)
    L2_P, L2_V, L2_T = solver.get_error()
    EP.append(L2_P)
    EV.append(L2_V)
    ET.append(L2_T)

rank_graph = rankfig(1, 1, file_name='NE01_d2q9_200', supxlabel="", supylabel="")

rank_graph[0].add_line(h = np.array(h_list), err = np.array(EP), label = '$E_p$')
rank_graph[0].add_line(h = np.array(h_list), err = np.array(EV), label = '$E_u$')
rank_graph[0].add_line(h = np.array(h_list), err = np.array(ET), label = '$E_\\theta$')
rank_graph.fig.tight_layout()
rank_graph.save()
rank_graph.show(False)
del rank_graph