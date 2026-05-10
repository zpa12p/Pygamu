# Pygamu is pygame utils

这是一个辅助工具，用于帮助你更好地使用Pygame库。
其专为小型2D游戏开发。
原本Pygame需要100多行的代码，我们仅需40行代码即可实现一个简单的小游戏。

## 安装

你直接复制文件不就完了吗？还没有上架PyPI呢！

## 功能

- 精简代码：只需40行代码即可实现一个简单的小游戏。
- 精准控制：提供精准的碰撞检测，包括矩形、圆形。
- 并非精美的渲染

## 示例

```python
import pygamu

main = pygamu.UMainWindow((800, 600), "DrawPad")
main.fps = 1000
grid = pygamu.UGrid((10, 10), (80, 60))

text = pygamu.UPreSets.text("按h提供帮助", "C:/Windows/Fonts/simhei.ttf")
helpt = pygamu.UPreSets.text("左键绘制，中键清除，右键切换颜色，按h显示帮助", "C:/Windows/Fonts/simhei.ttf")
helpt.rect.center = (400, 300)

color = [
    pygamu.pygame.color.THECOLORS["red"],
    pygamu.pygame.color.THECOLORS["green"],
    pygamu.pygame.color.THECOLORS["blue"],
    pygamu.pygame.color.THECOLORS["yellow"],
    pygamu.pygame.color.THECOLORS["purple"],
    pygamu.pygame.color.THECOLORS["orange"],
    pygamu.pygame.color.THECOLORS["pink"],
    pygamu.pygame.color.THECOLORS["brown"],
]

id = 0
show = 0

def idadd():
    global id
    id += 1

def update():
    global show
    show = max(0, show - 1)

    # 绘画
    if main.mouse_pressed[0]:
        pos = grid.screen_to_grid(main.mouse_pos)
        obj = pygamu.UPreSets.pixel_obj(color[id % len(color)][:3])
        pygamu.UHelpers.safe_exec(grid.set_obj, pos, obj)

    # 清除
    if main.mouse_pressed[1]:
        pos = grid.screen_to_grid(main.mouse_pos)
        pygamu.UHelpers.safe_exec(grid.clear_obj, pos)

    # 渲染
    grid.blit(main.surface)
    text.blit(main.surface, (0, 0))
    if show > 0:
        helpt.blit(main.surface)

def on_key_down():
    global show
    show = 1000

# 绑定
main.on_mouse_right_click(idadd)
main.on_key_down(pygamu.pygame.K_h, on_key_down)

# 启动
main.loop(update)
main.run()
```

怎么样？是不是很简单？
注：现处于Alpha测试阶段，有bug概不追究（请给我提Issue，我会改的！）。
