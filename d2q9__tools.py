#!/usr/bin/python
# -*- coding: utf-8 -*-

#    Tools for D2Q9&D2Q5 Double Distribution Function LBM Program for Boussinesq Equations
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
import numpy as np
from typing import Sequence, Callable
from functools import update_wrapper, cached_property

def printPercent(progress, total, decimals = 2, prefix:str = '', suffix:str = ''):
    '''Print the progress in percent.'''
    percent = (f"{{0:{decimals+4}.{decimals}f}}").format(100 * (progress / float(total)))
    print(f'{prefix}{percent}%', end=suffix)

def circshift(array:np.ndarray, shift:Sequence[int]):
    '''Circularly shift the array by shift.'''
    if isinstance(shift, int):
        shift = (shift, )
    result = array.copy()
    NoneSliceTuple = (slice(None),)
    for i in range(len(shift)):
        sub_shift = shift[i]
        if sub_shift == 0:
            continue
        else:
            (result[NoneSliceTuple*i+(slice(sub_shift, None),)],
             result[NoneSliceTuple*i+(slice(None, sub_shift),)]
             ) = (
             result[NoneSliceTuple*i+(slice(None, -sub_shift),)].copy(),
             result[NoneSliceTuple*i+(slice(-sub_shift, None),)].copy())
    return result

def check_overflow(func):
    def modified_func(self, *args, **kwargs):
        if self.overflowed:
            return False
        return func(self, *args, **kwargs)
    update_wrapper(modified_func, func)
    return modified_func

errors = [
    'divide', # ZeroDivision
    'over',   # Overflow
    'under',  # Underflow
    'invalid' # Invalid floating-point operation
]

class error_behavior:
    '''用于简单设置 numpy 的错误处理方式'''
    def __init__(self, arg:dict|str|None = None, **kwargs):
        self.old_setting = np.geterr()
        
        # Dealing with new_setting
        if arg is None:
            self.new_setting = kwargs
        elif isinstance(arg, dict):
            self.new_setting = arg
            arg.update(kwargs)
        elif isinstance(arg, str):
            if kwargs:
                for error in errors:
                    if error not in kwargs.keys():
                        kwargs[error] = arg
                self.new_setting = kwargs
            else:
                self.new_setting = {'all': arg}
        return None
    
    def __enter__(self):
        np.seterr(**self.new_setting)
        return self
    
    def __exit__(self, *args):
        np.seterr(**self.old_setting)
        if args:
            return False
        return True

def error_setting(error_setting_arg:dict|str|None = None, **error_setting_kwargs):
    def wrapper(func):
        def modified_func(*args, **kwargs):
            with error_behavior(error_setting_arg, **error_setting_kwargs):
                return func(*args, **kwargs)
        update_wrapper(modified_func, func)
        return modified_func
    return wrapper

default_error_setting = error_setting(divide = 'raise', over = 'raise', invalid = 'raise', under = 'ignore')
