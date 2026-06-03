#!/usr/bin/python
# -*- coding: utf-8 -*-

#    _error_behavior.py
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
from typing import Callable
from functools import update_wrapper

errors = [
    'divide', # ZeroDivision
    'over',   # Overflow
    'under',  # Underflow
    'invalid' # Invalid floating-point operation
]
behaviors = [
    'ignore', 
    'warn', 
    'raise', 
    'call', 
    'print', 
    'log'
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

type Func = Callable
type Modified_Func = Callable
type Wrapper = Callable[[Func], Modified_Func]

def error_setting(error_setting_arg:dict|str|None = None, **error_setting_kwargs) -> Wrapper:
    def wrapper(func:Func) -> Modified_Func:
        def modified_func(*args, **kwargs):
            with error_behavior(error_setting_arg, **error_setting_kwargs):
                return func(*args, **kwargs)
        update_wrapper(modified_func, func)
        return modified_func
    return wrapper
