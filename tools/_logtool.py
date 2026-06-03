#!/usr/bin/python
# -*- coding: utf-8 -*-

#    _logtool.py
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

'''# 用于创建log的工具模块 / A tool module for writing logs

对 matplotlib 所输出的图片进行版面上的修改是一件复杂的事情。在多次修改中，如果
我不存储计算结果（比如 streamplot 的 x, y, u, v 参数等），那么每次修改图片版面
我都需要重新跑一遍计算。而我不想手动存储这些信息，所以写了这个模块。

Modifying the layout of the images output by matplotlib is a complex task. 
During multiple revisions, if I don't store the calculation results (such 
as the x, y, u, v arguments of streamplot, etc.), I have to recalculate 
every time I modify the layout of the picture. Since I don't want to manu-
ally store calculation results, I wrote this module.

这个模块可能是某种重复造轮子，但是这个模块实际上很好写。所以比起在互联网上搜索
有没有轮子，我更倾向于直接造一个。

It's possible that someone has implemented exactly the same functionality in 
other open-source modules. But this module is actually quite easy to write, 
so rather than spending time searching for other people's modules on the 
Internet, I prefer to write one myself.
'''

import os
import datetime as DT
import numpy as np
from typing import Callable
from matplotlib.colors import Colormap
from time import sleep

def get_timestamp(latency = 0):
    sleep(latency)
    return DT.datetime.today().isoformat('T', timespec='microseconds').replace(":", "_").replace("-", "_")

def arg2repr(obj):
    if isinstance(obj, np.ndarray):
        return 'np.array(' + str(obj.tolist()) + ')'
    if isinstance(obj, Colormap):
        # This should be the qualname of Colormap. If not, 
        # I might make a mistake when setting a custom cmap.
        return obj.name
    if isinstance(obj, str):
        return '"' + obj.replace("\\", "\\\\").replace('"', '\\"') + '"'
    try:
        return repr(obj)
    except:
        return str(obj)

class logged_object:
    obj: object
    qualname: str
    log: os.PathLike | str | bytes
    #log_file: os.PathLike | str | bytes
    #log_dir: os.PathLike | str | bytes

    def __init__(self, log, qualname, obj):
        object.__setattr__(self, 'obj', obj)
        object.__setattr__(self, 'qualname', qualname)
        log = os.path.abspath(log)
        #log_dir, log_file = os.path.split(log)
        object.__setattr__(self, 'log', log)
        #object.__setattr__(self, 'log_file', log_file)
        #object.__setattr__(self, 'log_dir', log_dir)
    
    def __getattr__(self, name):
        result = getattr(self.obj, name)
        if isinstance(result, Callable):
            return self._log_method(result, f'{self.qualname}.{name}')
        return result

    def __setattr__(self, name, value):
        with open(self.log, encoding='utf-8', mode='a') as file:
            file.write(f'{self.qualname}.{name}={arg2repr(value)}\n')
        setattr(self.obj, name, value)

    #def __delattr__(self, name):
    #    with open(self.log, encoding='utf-8', mode='a') as file:
    #        file.write(f'del {self.qualname}.{name}\n')
    #    delattr(self.obj, name)
    
    def __getitem__(self, index):
        result = self.obj[index]
        if isinstance(result, Callable):
            return self._log_method(result, f'{self.qualname}[{arg2repr(index)}]')
        return result
    
    def __setitem__(self, index, value):
        with open(self.log, encoding='utf-8', mode='a') as file:
            file.write(f'{self.qualname}[{arg2repr(index)}]={arg2repr(value)}\n')
        self.obj[index] = value
    
    def __delitem__(self, index):
        with open(self.log, encoding='utf-8', mode='a') as file:
            file.write(f'del {self.qualname}[{arg2repr(index)}]\n')
        del self.obj[index]

    def _log_method(self, result, method_qualname):
        def logged_method(*args, **kwargs):
            with open(self.log, encoding='utf-8', mode='a') as file:
                file.write(f'{method_qualname}(')
                file.write(", ".join(map(arg2repr, args)))
                if kwargs:
                    file.write(", **{")
                    file.write(", ".join([(arg2repr(key) + ":" + arg2repr(kwargs[key])) for key in kwargs.keys()]))
                    file.write("}")
                file.write(')\n')
            return result(*args, **kwargs)
        logged_method.__name__ = result.__name__
        return logged_method
                    