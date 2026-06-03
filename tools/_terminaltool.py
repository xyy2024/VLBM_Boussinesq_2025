#!/usr/bin/python
# -*- coding: utf-8 -*-

#    _terminaltool.py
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

'''# 用于在命令行中输出信息的工具模块 / A tool module for showing message in the terminal'''

def printPercent(progress, total, decimals = 2, prefix:str = '', suffix:str = ''):
    '''打印命令行进度条'''
    percent = (f"{{0:{decimals+4}.{decimals}f}}").format(100 * (progress / float(total)))
    print(f'{prefix}{percent}%', end=suffix)