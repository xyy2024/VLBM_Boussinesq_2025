#!/usr/bin/python
# -*- coding: utf-8 -*-

#    _plottools.py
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

'''# 用于简单使用 matplotlib 而设计的工具模块
Tool Module for easily using matplotlib

### 关于动画输出 About Animation Figure
如果要输出动画，请安装 FFmpeg 和 openh264。其中 openh264 是可选的。
If you want to output animation figures, please install FFmpeg and openh264. Among them, openh264 is optional.

如果不想安装 FFmpeg 和 openh264，你可以从源代码自行设置相关的内容，以绕开这一限制。
If you don't want to install FFmpeg and openh264, you can set up the relevant content from the source code yourself to bypass this restriction.
'''

import numpy as np
from matplotlib import pyplot as plt

plt.rcParams["axes.labelsize"] = 'xx-large'
plt.rcParams["axes.titlesize"] = 'xx-large'
plt.rcParams["figure.labelsize"] = 'xx-large'
plt.rcParams["figure.titlesize"] = 'xx-large'
# plt.rcParams["font.size"] = 'xx-large'
plt.rcParams["legend.fontsize"] = 'xx-large'
plt.rcParams["legend.title_fontsize"] = 'xx-large'
plt.rcParams["xtick.labelsize"] = 'xx-large'
# plt.rcParams["xtick.major.size"] = 'xx-large'
# plt.rcParams["xtick.minor.size"] = 'xx-large'
plt.rcParams["ytick.labelsize"] = 'xx-large'
# plt.rcParams["ytick.major.size"] = 'xx-large'
# plt.rcParams["ytick.minor.size"] = 'xx-large'

# plt.rcParams['lines.markersize'] = 20

# Rank figure
from numpy.polynomial import Polynomial as poly

# Animation figure
import os
import subprocess

# Typing
from matplotlib.colors import LinearSegmentedColormap, Colormap
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from numbers import Real
from typing import Callable, Literal, Sequence

from ._logtool import get_timestamp, logged_object, arg2repr

def gridfig(
    nrows:int = 1, ncols:int = 1, 
    sharex:Literal['none', 'all', 'row', 'col']="all", 
    sharey:Literal['none', 'all', 'row', 'col']="all",
    suptitle:str = "",
    supxlabel:str = "",
    supylabel:str = "",
    log:None|str|bytes|os.PathLike|bool=None):
    ''' ### 网格图像
    返回 matplotlib.figure.Figure 和一个由 matplotlib.Axes.ax 组成的序列 axs。
    序列 axs 中的 matplotlib.Axes.ax 被排列成网格。
    
    :params: nrows: 网格的行数
    :params: ncols: 网格的列数
    :params: sharex: 是否让所有 ax 使用同一个 x 坐标轴，默认为 'all'，可选为 'none', 'all', 'row', 'col'
    :params: sharey: 是否让所有 ax 使用同一个 y 坐标轴，默认为 'all'，可选为 'none', 'all', 'row', 'col'
    :params: suptitle / supxlabel / supylabel
    :params: log: 如果为 None，则不记录日志；如果为 bool，则当 log 为 True 时，日志会被记录到 'Figure_{timestamp}.py' 中；如果为 str|bytes|os.PathLike，则日志会被记录到 log 指定的文件中。
    
    :return: matplotlib.figure.Figure 和一个由 matplotlib.Axes.ax 组成的序列 axs。
    位于左上角的 matplotlib.Axes.ax 可以被 axs[0] 所指定。
    而位于第 x 行、第 y 列的 matplotlib.Axes.ax 可以被 axs[x*cols+y] 所指定。
    '''
    if isinstance(log, bool): # log is bool
        if log:
            log = "Figure_" + get_timestamp() + ".py"
        else: 
            log = None

    fig, _axs = plt.subplots(nrows, ncols, sharex=sharex, sharey=sharey, squeeze=False)
    fig.set_figheight(nrows*7)
    fig.set_figwidth(ncols*7)

    if suptitle != "": fig.suptitle(suptitle)
    if supxlabel != "": fig.supxlabel(supxlabel)
    if supylabel != "": fig.supylabel(supylabel)

    if log is None:
        return fig, _axs.flatten()
    
    with open(log, encoding='utf-8', mode=('w' if os.path.exists(log) else 'x')) as file:
        file.write(
            '#!/usr/bin/python\n'
            '# -*- coding: utf-8 -*-\n'
            '\n'
            'from tools import *\n'
            'fig, axs = gridfig(\n'
           f'    {nrows}, {ncols},\n'
           f'    sharex = {sharex!r},\n'
           f'    sharey = {sharey!r},\n'
           f'    suptitle = {suptitle!r},\n'
           f'    supxlabel = {supxlabel!r},\n'
           f'    supylabel = {supylabel!r})\n'
        )
    axs = _axs.flatten()
    return logged_object(log, 'fig', fig), tuple(logged_object(log, f'axs[{i}]', axs[i]) for i in range(axs.size))

def show(fig:Figure|logged_object, show_fig:bool = True):
    ''' ### 释放 fig 的内容
    
    参数：
    * fig：一个 matplotlib.figure.Figure 实例，本函数会释放该实例的内容。
    * show_fig：一个布尔值。如果为 True，则在释放时会新建一个窗口、并在窗口中显示该实例的内容。
    '''
    if isinstance(fig, logged_object):
        with open(fig.log, encoding='utf-8', mode='a') as file:
            file.write(f"show({fig.qualname}, {show_fig})\n")
        if show_fig:
            plt.show()
            return None
        plt.close(fig.obj)
        return None
    if show_fig:
        plt.show()
        return None
    plt.close(fig)

class Save:
    '''### 用于自动处理存储 matplotlib 图像时的设置。
    
    #### 基本使用方式：
    >>> save = Save()
    >>> save(fig)

    对于该类型的实例 save ，图像会被存储到：
    * f'{save.dir}/{save.prefix}_{self.file_id:0=5}.png'
    的位置。其中 {self.file_id:0=5} 是一个五位自增十进制数字，
    用于避免在存储时遇到的文件名冲突。
    
    你可以通过以下方式来自定义其 dir 属性和 prefix 属性：

    >>> save = Save('test001', 'test_graphic')

    >>> save = Save(prefix = 'test001', dir = 'test_graphic')

    >>> save = Save()
    >>> save.prefix = 'test001'
    >>> save.dir = 'test_graphic'

    此时，prefix 为 'test001'，dir 为相对路径 'test_graphic'。
    需要注意的是，在每次为 prefix 或 dir 属性赋值时，file_id 都会
    被重置为0。

    #### 存储动画
    在已经存储了一些图像之后，读者可以把之前存储的图像用 Save.animation() 方法将其组合成动画。
    具体内容参见 Save.animation() 的文档。该功能依赖 FFmpeg（必须）和 openh264（可选）。
    '''
    file_id = 0

    def __init__(self, prefix:str = "test_result", dir:str = "graphic"):
        self._prefix = prefix
        self._dir = os.path.abspath(dir)
        self.cwd = os.getcwd()

    @property
    def prefix(self):
        return self._prefix
    @prefix.setter
    def prefix(self, prefix):
        self._prefix = prefix
        self.file_id = 0
    
    @property
    def dir(self):
        return self._dir
    @dir.setter
    def dir(self, dir):
        self._dir = os.path.abspath(dir)
        self.file_id = 0

    def __call__(self, fig:Figure|logged_object, save_fig:bool = True):
        if not save_fig:
            return None
        
        if isinstance(fig, logged_object):
            with open(fig.log, encoding='utf-8', mode='a') as file:
                file.write('\n'
                    f'save.prefix = {arg2repr(self.prefix)}\n'
                    f'save.dir = {arg2repr(self.dir)}\n'
                    f'save.file_id = {self.file_id}\n'
                    f'save({fig.qualname}, True)\n'
                    )
            fig = fig.obj
        
        if os.path.exists(self.dir):
            if not os.path.isdir(self.dir):
                raise FileExistsError(f"Cannot make directory: {self.dir}")
        else:
            os.makedirs(self.dir)
        
        os.chdir(self.dir)
        while True:
            try:
                fig.savefig(f"{self.prefix}_{self.file_id:0=5}.png")
                break
            except:
                self.file_id += 1
        os.chdir(self.cwd)
        self.file_id += 1
        return None

    def animation(self, fps:float, file_name:str = 'output.mp4'):
        '''### 将之前存储的图像组合成动画。
        
        #### 参数：
        * fps：每秒的图像数
        * file_name：存储动画的文件名，默认为 'output.mp4'

        该动画会被存储到和图像同一文件夹下。
        '''
        if self.file_id == 0: return None
        os.chdir(self.dir)
        file_id = self.file_id
        while True:
            try:
                os.remove(f"{self.prefix}_{file_id:0=5}.png")
                file_id += 1
            except FileNotFoundError:
                break
        cmd = [
            'ffmpeg',
            '-y',                            # Overwrite output files without warning
            '-framerate', str(fps),
            '-i', f'{self.prefix}_%05d.png', # Input from files
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-loglevel', 'fatal',            # Default output is too many
            file_name]
        subprocess.run(cmd, check=True)
        os.chdir(self.cwd)

save = Save()

# Flow Fig
cmap_positive_ignorezero = LinearSegmentedColormap.from_list(
    name = 'cmap_positive_ignorezero', 
    colors = [(1, 1, 1), (0.25, 0.75, 0.75), (0, 0, 0.5)], 
    N = 10000)
cmap_positive_focuszero = "copper"
cmap_ignorezero = "bwr"
cmap_focuszero = LinearSegmentedColormap.from_list(
    name = 'cmap_focuszero', 
    colors = [(0.5, 0.8, 1), (0, 0.5, 1), (0, 0, 0), (1, 0.5, 0), (1, 0.8, 0.5)], 
    N = 10000)
cmap = "coolwarm"
unbroken_streamline = dict(broken_streamlines = False, linewidth = 0.3, density = (1, 0.5))

def prt_2d(
    x:np.ndarray, y:np.ndarray, 
    u:np.ndarray, v:np.ndarray|None = None, 
    fig:Figure|None|logged_object = None, ax:Axes|None|logged_object = None, 
    xlabel:str="", ylabel:str="", title:str="",
    cmap:str|Colormap=cmap_positive_ignorezero,
    **kwargs
    ) -> None:
    '''在给定的 ax 中绘制二维图像。'''
    if isinstance(fig, logged_object):
        with open(fig.log, mode='a', encoding='utf-8') as file:
            file.write('\n'
               f'x = {arg2repr(x)}\n'
               f'y = {arg2repr(y)}\n'
               f'u = {arg2repr(u)}\n'
               f'v = {arg2repr(v)}\n'
               f'prt_2d(\n'
                '    x, y, u, v,\n'
               f'    {fig.qualname}, {ax.qualname},\n'
               f'    xlabel = {xlabel!r},\n'
               f'    ylabel = {ylabel!r},\n'
               f'    title = {title!r},\n'
               f'    cmap = {arg2repr(cmap)}'
            )
            if kwargs:
                    file.write(",\n**{")
                    file.write(", ".join([(arg2repr(key) + ":" + arg2repr(kwargs[key])) for key in kwargs.keys()]))
                    file.write("}\n")
            file.write(")\n")
        fig = fig.obj
        ax = ax.obj
    if v is None:
        return _prt_dens_2d(x, y, u, fig, ax, xlabel, ylabel, title, cmap, **kwargs)
    else:
        return _prt_flow_2d(x, y, u, v, fig, ax, xlabel, ylabel, title, cmap, **kwargs)

def _prt_flow_2d(
    x:np.ndarray, y:np.ndarray, 
    u:np.ndarray, v:np.ndarray, 
    fig:Figure|None = None, ax:Axes|None = None, 
    xlabel:str="", ylabel:str="", title:str="",
    cmap:str|Colormap=cmap_positive_ignorezero, 
    **kwargs
    ):
    '''在给定的 ax 中绘制二维 streamplot 图像。'''
    if fig is None or ax is None:
        fig, ax = plt.subplots()
    s = np.sqrt(u**2+v**2)
    #lines = ax.streamplot(x,y,u,v,color=s,cmap=cmap)
    lines = ax.streamplot(x,y,u.T,v.T,color=s.T,cmap=cmap,**kwargs)
    ax.set_xlabel(xlabel = xlabel)#, fontsize = 'xx-large')
    ax.set_ylabel(ylabel = ylabel)#, fontsize = 'xx-large')
    ax.set_title(label = title)#, fontsize = 'xx-large')
    # ax.tick_params(labelsize = 'xx-large')
    cbar = fig.colorbar(lines.lines)
    # cbar.ax.tick_params(labelsize = 'xx-large')
    return None

def _prt_dens_2d(
    x:np.ndarray, y:np.ndarray, 
    u:np.ndarray,
    fig:Figure|None = None, ax:Axes|None = None, 
    xlabel:str="", ylabel:str="", title:str="",
    cmap:str|Colormap=cmap_positive_ignorezero, 
    **kwargs
    ):
    '''在给定的 ax 中绘制二维 contourf 图像。'''
    if fig is None or ax is None:
        fig, ax = plt.subplots()
    surf = ax.contourf(x, y, u.T, cmap=cmap, **kwargs)
    ax.set_xlabel(xlabel = xlabel)#, fontsize = 'xx-large')
    ax.set_ylabel(ylabel = ylabel)#, fontsize = 'xx-large')
    ax.set_title(label = title)#, fontsize = 'xx-large')
    # ax.tick_params(labelsize = 'xx-large')
    cbar = fig.colorbar(surf)
    # cbar.ax.tick_params(labelsize = 'xx-large')
    return None

def prt_mask_2d(
    ax:Axes|logged_object,
    xRange:tuple[Real, Real],
    yRange:tuple[Real, Real],
    mask_func:Callable[[Real, Real], Real]):
    '''绘制遮罩
    该函数会在 mask_func(x,y) > 0 的部分绘制一个遮罩。'''
    Nx = 1000
    Ny = 1000
    x = np.linspace(xRange[0], xRange[1], Nx)
    y = np.linspace(yRange[0], yRange[1], Ny)
    X, Y = np.meshgrid(x, y)
    try:
        Z:np.ndarray = mask_func(X, Y)
        if Z.shape != X.shape:
            raise Exception
    except:
        Z = np.vectorize(mask_func)(X, Y)
    
    if isinstance(ax, logged_object):
        with open(ax.log, mode='a', encoding='utf-8') as file:
            file.write(
                'if True:    # prt_mask\n'
               f'    x = np.linspace({xRange[0]}, {xRange[1]}, {Nx})\n'
               f'    y = np.linspace({yRange[0]}, {yRange[1]}, {Ny})\n'
                '    X, Y = np.meshgrid(x, y)\n'
               f'    Z = {arg2repr(Z)}\n'
               f'    {ax.qualname}.contourf(X, Y, Z, levels=[0, np.inf], colors=[(0.5,0.5,0.5,1)])\n'
               f'    {ax.qualname}.contour(X, Y, Z, levels=[0], colors="black")\n'
            )
        ax = ax.obj
    ax.contourf(X, Y, Z, levels=[0, np.inf], colors=[(0.5,0.5,0.5,1)])
    ax.contour(X, Y, Z, levels=[0], colors="black")
    return None

# Rank Fig

DEFAULT = object()

class rankfig:
    '''### 用于绘制误差阶图的类型
    
    #### 参数：
    * rows： 参见 gridfig
    * cols：参见 gridfig
    * sharex：参见 gridfig
    * sharey：参见 gridfig
    * title：参见 gridfig
    * file_name：参见 Save
    * dir：参见 Save
    * supxlabel:str = "h",
    * supylabel:str = "L2 Relative Error",
    * log: os.PathLike|str|bytes|None = DEFAULT,
    * refline_rank:tuple[int, ...]|int|None = 2,
    * legend_type:Literal['on_ax']|int = 'on_ax'

    #### 使用示例
    >>> r = rankfig()
    ##### 参考线 #####
    参考线将在调用 `save` 方法时加入。
    设置参考线阶
    >>> r[0].refline_rank = 1
    设置不画参考线
    >>> r[0].refline_rank = None
    设置画多条不同阶的参考线，目前仅支持两条不同颜色
    >>> r[0].refline_rank = (1, 2)
    ##### 添加线条 #####
    >>> r[0].add_line(h, err, label, line_style)
    具体参见 rankax.add_line
    ##### 保存图像 #####
    >>> r.save()
    '''
    def __init__(self,
        rows:int = 1, 
        cols:int = 1, 
        sharex:str = "all", 
        sharey:str = "all",
        suptitle:str = "",
        file_name:str = f"Rankfig_{get_timestamp(0.1)}",
        dir:str = "graphic", 
        supxlabel:str = "h",
        supylabel:str = "L2 Relative Error",
        log: os.PathLike|str|bytes|None = DEFAULT,
        refline_rank:tuple[int, ...]|int|None = 2,
        legend_type:Literal['on_ax']|int = 'on_ax'
        ):
        self.dir = dir
        self.file_name = file_name
        if log is not None:
            if log is DEFAULT:
                log = dir + os.sep + file_name + "_log.py"
                if os.path.exists(self.dir):
                    if not os.path.isdir(self.dir):
                        raise FileExistsError(f"Cannot make directory: {self.dir}")
                else:
                    os.makedirs(self.dir)
            self.log = log
            with open(self.log, mode=('w' if os.path.exists(self.log) else 'x'), encoding='utf-8') as file:
                file.write(
                    '#!/usr/bin/python\n'
                    '# -*- coding: utf-8 -*-\n\n'
                    'from tools import rankfig\n'
                    'import numpy as np\n\n'
                    'nan = float("nan")\n'
                    f'fig = rankfig({rows}, {cols}, {sharex!r}, {sharey!r}, {suptitle!r}, {file_name!r}, {dir!r}, {supxlabel!r}, {supylabel!r}, None, {refline_rank!r}, {legend_type!r})\n')
        else:
            self.log = None
        self.fig, axs = gridfig(rows, cols, sharex, sharey, suptitle)
        if supxlabel != "":
            self.fig.supxlabel(supxlabel) #, x=0.9, horizontalalignment = "right")
        if supylabel != "":
            self.fig.supylabel(supylabel, x=0.0, horizontalalignment = "left", y=0.9, verticalalignment = "top")
        self.data:list[rankax] = []
        for i in range(len(axs)):
            self.data.append(rankax(axs[i], log = self.log, index = i, refline_rank=refline_rank, legend_type=legend_type))
        self.refline_style = {}
        self.legend_type = legend_type
    
    def _before_show(self):
        for ax in self.data:
            ax.add_refline(**self.refline_style)
        if isinstance(self.legend_type, int):
            handles, labels = self[0].ax.get_legend_handles_labels()
            self.fig.legend(handles, labels, loc='upper center', ncol=self.legend_type, bbox_to_anchor=(0.5, 0), frameon=False)
            # self.fig.legend(handles, labels, loc='lower center', ncol=self.legend_type)#, bbox_to_anchor=(0.5, -0.05))

    def save(self):
        self._before_show()
        
        if self.log is not None:
            with open(self.log, mode='a', encoding='utf-8') as file:
                file.write('fig.save()\n')
        if os.path.exists(self.dir):
            if not os.path.isdir(self.dir):
                raise FileExistsError(f"Cannot make directory: {self.dir}")
        else:
            os.makedirs(self.dir)
        cwd = os.getcwd()
        os.chdir(self.dir)
        self.fig.tight_layout()
        if self.file_name.endswith('.png'):
            self.fig.savefig(self.file_name, bbox_inches='tight')
        else:
            self.fig.savefig(self.file_name + '.png', bbox_inches='tight')
        os.chdir(cwd)

    def show(self, show_fig:bool = True):
        '''释放图像内容，并删除该对象。
        
        如果 show_fig 为 True，则在删除对象前，会在新窗口展示图片内容。'''
        self._before_show()

        if self.log is not None:
            with open(self.log, mode='a') as file:
                file.write(f'fig.show({show_fig})')
        show(self.fig, show_fig)
        del self
    
    def __len__(self):
        return len(self.data)

    def __getitem__(self, i) -> "rankax":
        return self.data[i]
  
class rankax:
    '''用于具体绘制图表的类型'''
    def __init__(self, ax:Axes, log:os.PathLike|str|bytes|None, index:int, 
                 refline_rank:tuple[int, ...]|int|None = 2, legend_type:Literal['on_fig', 'on_ax'] = 'on_ax'):
        self.ax = ax
        self.log = log
        self.index = index
        self.ax.set_xscale('log')
        self.ax.set_yscale('log')
        self.ax.tick_params(axis='y')
        self.ax.tick_params(axis='x', which = 'both', rotation=30)
        # self.ax.xaxis.set_major_formatter('%f')
        # self.ax.set(xlabel=xlabel,ylabel=ylabel)

        self.line_color = -1
        self.refline_color = -1

        self.refline_rank = refline_rank
        self.h = None
        self.err_base_max = None
        self.err_base_min = None
        self.legend_type = legend_type

    color = ['tab:blue', 'tab:orange', 'tab:green', 'tab:red', 'tab:purple', 
             'tab:brown', 'tab:pink', 'tab:gray', 'tab:olive', 'tab:cyan',
             'mediumblue', 'greenyellow', 'black', 'magenta', 'deeppink']

    marker = ['o', 'v', '^', '<', '>',
              '8', 's', 'p', '*', 'h',
              'H', 'D', 'd', 'P', 'X']

    refcolor = ['dimgray', 'rosybrown']

    def set_title(self, text:str = "", *args, **kwargs):
        if self.log is not None:
            with open(self.log, mode='a') as file:
                file.write(f'fig[{self.index}].set_title({text!r}')
                if args:
                    file.write(f',\n    *{args}')
                if kwargs:
                    file.write(f',\n    **{kwargs}')
                file.write(')\n')
        self.ax.set_title(label=text, *args, **kwargs)

    def set_xlabel(self, text:str = "", *args, **kwargs):
        if self.log is not None:
            with open(self.log, mode='a') as file:
                file.write(f'fig[{self.index}].set_xlabel({text!r}')
                if args:
                    file.write(f',\n    *{args}')
                if kwargs:
                    file.write(f',\n    **{kwargs}')
                file.write(')\n')
        self.ax.set_xlabel(xlabel=text, *args, **kwargs)

    def set_ylabel(self, text:str = "", *args, **kwargs):
        if self.log is not None:
            with open(self.log, mode='a') as file:
                file.write(f'fig[{self.index}].set_ylabel({text!r}')
                if args:
                    file.write(f',\n    *{args}')
                if kwargs:
                    file.write(f',\n    **{kwargs}')
                file.write(')\n')
        self.ax.set_ylabel(ylabel=text, *args, **kwargs)
        # self.ax.set_ylabel(ylabel=text)#, fontsize="xx-large")

    def add_line(self, h:np.ndarray, err:np.ndarray, label:str = '', line_style:str|tuple[int, tuple[int, ...]]|None = 'solid') -> float:
        '''### 在误差图上加入关于步长 h 和误差 err 的线条，并返回误差阶。
        #### 参数：
        * h：步长数组
        * err：误差数组
        * label：线条在右下角会以 label 作为图例说明
        * * 特别的，label 会被 label.format(rank, rank = rank) 处理
        * line_style：线条格式设置

        #### 关于 line_style
        line_style 参数会设置线条的类型，常用：
        * 'solid'：（默认）实心线条。
        * 'dotted'：······ 形状的虚线。
        * 'dashed'：------ 形状的虚线。
        * 'dashdot'：·-·-· 形状的虚线。
        特别的，如果 line_style 为 None，则不会画出 line。
        更多设置参见：
        * https://matplotlib.org/stable/gallery/lines_bars_and_markers/linestyles.html
        '''
        if self.log is not None:
            with open(self.log, mode='a') as file:
                file.write(
                   f'fig[{self.index}].add_line(\n'
                   f'    h = {arg2repr(h)},\n'
                   f'    err = {arg2repr(err)},\n'
                   f'    label = {label!r},\n'
                   f'    line_style = {arg2repr(line_style)},\n'
                    ')\n')
        
        if self.h is None:
            self.h = h
            self.err_base_min = err.min()
            self.err_base_max = err.max()
        else:
            if self.err_base_min > (newbase:=np.nanmin(err)) and np.isfinite(newbase): self.err_base_min = newbase
            if self.err_base_max < (newbase:=np.nanmax(err)) and np.isfinite(newbase): self.err_base_max = newbase
        
        if np.isnan(err).any():
            print("[rankax] Caution: FOUND NAN in the error array.")

        try:
            lnh = np.log(h)
            lne = np.log(err)
            p2 = poly.fit(lnh, lne, deg=(0, 1))

            rank = p2(1) - p2(0)
        except:
            if self.log is not None:
                print(f'rankax.add_line failed, data has been stored to {self.log}')
            else:
                print(f'rankax.add_line failed. If you want to retry, here is the data:\n    {h=}\n    {err=}')
            return 0

        try:
            label = label.format(rank, rank = rank)
        except:
            pass

        self.line_color += 1
        self.line_color %= len(self.color)
        
        if line_style is not None:
            self.ax.scatter(h, err, c = self.color[self.line_color], marker = self.marker[self.line_color], label=label)
            self.ax.plot(h, err, linestyle=line_style, color=self.color[self.line_color])
            #self.ax.plot(h, np.exp(p2(lnh)), linestyle=line_style, color=self.color[self.line_color])
        else:
            self.ax.scatter(h, err, c = self.color[self.line_color], marker = self.marker[self.line_color], label=label)
        if self.legend_type == 'on_ax':
            self.ax.legend(loc='lower right') #, fontsize='xx-large')
        return rank
    
    def add_refline(self, **kwargs):
        if self.h is None:
            return None
        
        if self.refline_rank is not None:
            if isinstance(self.refline_rank, int):
                self.refline_rank = (self.refline_rank,)
            
            ragulized_h = self.h/self.h.min()
            for refline_rank in self.refline_rank:
                # In order to align the reference line with existed data
                # Instead of using err = self.h**2, we use:
                err = (ragulized_h)**refline_rank*self.err_base_min*(self.err_base_min/self.err_base_max)**0.05
                self.refline_color += 1
                self.refline_color %= len(self.refcolor)
                self.ax.plot(self.h, err, label=f'slope = {refline_rank}', linestyle='dashdot', color=self.refcolor[self.refline_color], **kwargs)
                if self.legend_type == 'on_ax':
                    self.ax.legend(loc='lower right')
            self.refline_rank = None

def get_rank(
    h:np.ndarray, 
    err:np.ndarray, 
    ax:Axes = None,
    label:str = '') -> float:
    'Return the rank.'
    lnh = np.log(h)
    lne = np.log(err)
    p2 = poly.fit(lnh, lne, deg=(0, 1))

    rank = p2(1) - p2(0)
    return rank
