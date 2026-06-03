#!/usr/bin/python
# -*- coding: utf-8 -*-

#    _cached_property.py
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

'''修改版 cached_property / Modified cached_property'''

from functools import cached_property as original_cached_property
from typing import Callable, Any
type Value = Any
type Instance = Any

class cached_property(original_cached_property):
    '''Modified cached_property'''
    def __init__(self, func):
        super().__init__(func)
        self.funcs_before_set = []
        self.funcs_after_set = []

    def run_before_set(self, func: Callable[[Instance, Value], None]):
        self.funcs_before_set.append(func)
        return self
    
    def run_after_set(self, func: Callable[[Instance, Value], None]):
        self.funcs_after_set.append(func)
        return self
    
    #def __get__(self, instance, owner=None):
    #    if instance is not None:
    #        self.instance = instance
    #    return super().__get__(instance, owner)

    def __set__(self, instance, value):
        for func in self.funcs_before_set:
            func(instance, value)
        instance.__dict__[self.attrname] = value
        for func in self.funcs_after_set:
            func(instance, value)
        return None
    
    def refresh(self, instance, *args):
        value = self.func(instance)
        self.__set__(instance, value)
        return value