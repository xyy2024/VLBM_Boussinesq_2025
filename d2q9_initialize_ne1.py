#!/usr/bin/python
# -*- coding: utf-8 -*-

#!/usr/bin/python
# -*- coding: utf-8 -*-

#    D2Q9&D2Q5 Double Distribution Function LBM Program for Boussinesq Equations - Initialization and Exact Solution Generator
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

import sympy as sp
from sympy.printing.numpy import NumPyPrinter
from math import factorial as fact

'''I Refuse to write the initial condition in a hard-coded way, so I use SymPy to generate the code for me.'''

printer = NumPyPrinter()

def dump():
    with open('d2q9_init_condition.py', mode='w', encoding='utf-8') as file:
        file.write(
            '#!/usr/bin/python\n'
            '# -*- coding: utf-8 -*-\n'
            '\n'
            'import numpy as np'
            '\n'
            "# x, y : ndarray with shape (Nx, Ny)\n"
            "# resulting shape:\n"
            "# f_init.shape = (Nx, Ny, 9)\n"
            "# g_init.shape = (Nx, Ny, 5)\n"
            "\n"
            "def f_init(x, y, t, tau1, h, nu):\n"
            "    return np.stack([\n"
            )

        for i in range(9):
            file.write(
                "        "
                + printer.doprint(initial_f(i)).replace('numpy', 'np')
                + ",\n"
            )

        file.write("    ], axis=-1)\n"
                '\n'
                "def g_init(x, y, t, tau2, h, nu):\n"
                "    return np.stack([\n")

        for j in range(5):
            file.write(
                "        "
                + printer.doprint(initial_g(j)).replace('numpy', 'np')
                + ",\n"
            )

        file.write("    ], axis=-1)\n")
    with open('d2q9_exact.py', mode='w', encoding='utf-8') as file:
        file.write('#!/usr/bin/python\n'
            '# -*- coding: utf-8 -*-\n'
            '\n'
            'import numpy as np'
            "\n"
            "def u1_exact(x, y, t, nu, kappa):\n"
            f"    return {printer.doprint(u1(x, y, t)).replace('numpy', 'np')}\n"
            "\n"
            "def u2_exact(x, y, t, nu, kappa):\n"
            f"    return {printer.doprint(u2(x, y, t)).replace('numpy', 'np')}\n"
            "\n"
            "def p_exact(x, y, t, nu, kappa):\n"
            f"    return {printer.doprint(p(x, y, t)).replace('numpy', 'np')}\n"
            "\n"
            "def T_exact(x, y, t, nu, kappa):\n"
            f"    return {printer.doprint(T(x, y, t)).replace('numpy', 'np')}\n"
            "\n"
            "def u_exact(x, y, t, nu, kappa):\n"
            "    return np.stack([u1_exact(x, y, t, nu, kappa),\n" \
            "                     u2_exact(x, y, t, nu, kappa)], axis=-1)")

x, y, t = sp.symbols('x y t')
tau1, tau2 = sp.symbols('tau1 tau2')
nu, kappa = sp.symbols('nu kappa')
h = sp.symbols('h')

if True:
    f_star = [sp.Rational(4, 9)] + [sp.Rational(1, 9)]*4 + [sp.Rational(1, 36)]*4
    g_star = [sp.Rational(1, 3)] + [sp.Rational(1, 6)]*4

    xi = [sp.Matrix([0, 0]),
        sp.Matrix([1, 0]),
        sp.Matrix([0, 1]),
        sp.Matrix([-1, 0]),
        sp.Matrix([0, -1]),
        sp.Matrix([1, 1]),
        sp.Matrix([-1, 1]),
        sp.Matrix([-1, -1]),
        sp.Matrix([1, -1]),]

    zeta = xi[0:5]

    def nabla(func):
        return sp.Matrix([sp.diff(func, x), sp.diff(func, y)])

    xi_cdot_nabla = [
        lambda func: xi[0].dot(nabla(func)),
        lambda func: xi[1].dot(nabla(func)),
        lambda func: xi[2].dot(nabla(func)),
        lambda func: xi[3].dot(nabla(func)),
        lambda func: xi[4].dot(nabla(func)),
        lambda func: xi[5].dot(nabla(func)),
        lambda func: xi[6].dot(nabla(func)),
        lambda func: xi[7].dot(nabla(func)),
        lambda func: xi[8].dot(nabla(func))
    ]

    zeta_cdot_nabla = xi_cdot_nabla[0:5]

    def fQ(i, u, v):    # (4.2)
        return f_star[i]*(sp.Rational(9, 2) * u.dot(xi[i]) * v.dot(xi[i]) - sp.Rational(3, 2) * u.dot(v))
    def gQ(j, u, T):    # (4.2)
        return 3*g_star[j]*zeta[j].dot(u)*T

    def D(i, l, func):  # (4.10)
        r"""
        D^f_{i,l} = \sum_{2a+b=l} \frac{\partial_t^a (e_i \cdot \nabla)^b}{a! b!}
        """
        result = 0
        
        a = 0
        while a*2 <= l:
            b = l - a*2
            diff_f = sp.diff(func, t, a)*sp.Rational(1, fact(a)*fact(b))
            for _ in range(b):
                diff_f = xi_cdot_nabla[i](diff_f)
            result += diff_f
            a += 1
        return sp.expand(result)

    def L(u, T):
        return gravity*alpha*sp.Matrix([0, 1])*T
    
    def G(u, T):
        return gravity*alpha*sp.Matrix([0, 1])*T_reference

    def initial_f(i):
        # print(f"Generating f_{i} ...")
        # m=2, 2m-1=3
        f0 = f_star[i]
        f1 = 3*f_star[i]*xi[i].dot(u0(x, y))
        f2 = 3*f_star[i]*p(x, y, 0) + fQ(i, u0(x, y), u0(x, y)) - tau1*xi_cdot_nabla[i](f1)
        f3 = 3*f_star[i]*tau1*xi[i].dot(G(u, T)) + 3*f_star[i]*tau1*xi[i].dot(L(u0(x, y), T0(x, y))) - tau1*(D(i, 1, f2) + D(i, 2, f1))
        return f0 + h * f1 + h**2 * f2 + h**3 * f3

    def initial_g(j):
        # print(f"Generating g_{j} ...")
        g0 = 0
        g1 = g_star[j]*T0(x, y)
        g2 = gQ(j, u0(x, y), T0(x, y)) - tau2*D(j, 1, g1)
        g3 = - tau2*(D(j, 1, g2) + D(j, 2, g1))
        return g0 + h * g1 + h**2 * g2 + h**3 * g3
    
    def u(x, y, t): return sp.Matrix([u1(x, y, t), u2(x, y, t)])
    def u0(x, y): return u(x, y, 0)
    def T0(x, y): return T(x, y, 0)

gravity = 10
alpha = sp.Rational(1, 1000)
T_reference = sp.cos(2*sp.pi*y)
U = sp.Rational(1, 10)
def p(x, y, t):
    return sp.Rational(1,200)/sp.pi*(sp.sin(2*sp.pi*y) + U*sp.cos(2*sp.pi*y)*sp.exp(-nu*4*sp.pi**2*t))
def u1(x, y, t):
    return -U*sp.sin(2*sp.pi*y)*sp.exp(-nu*4*sp.pi**2*t)
def u2(x, y, t):
    return sp.Integer(0)
def T(x, y, t):
    return -U*sp.sin(2*sp.pi*y)*sp.exp(-nu*4*sp.pi**2*t)

dump()
