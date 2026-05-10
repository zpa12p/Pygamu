import pygame
import typing
import dataclasses
from abc import ABC, abstractmethod

cached_fonts = {}

@dataclasses.dataclass
class UObject:
    """
    UObject: Utils Object
    The base class for all objects in the game.
    Blit mode: all
    Pygamu α0.0.0
    """
    surface: pygame.Surface
    rect: pygame.Rect
    visible: bool = True
    _original_surface: typing.Optional[pygame.Surface] = None
    z: int = 0

    def blit(self, surface: pygame.Surface, pos: typing.Optional[typing.Tuple[int, int]]=None):
        if pos is None:
            surface.blit(self.surface, self.rect)
        else:
            surface.blit(self.surface, self.rect.move(*pos))
    
    def rotate(self, angle: float, pivot: typing.Optional[typing.Tuple[int, int]] = None):
        if self._original_surface is None:
            self._original_surface = self.surface.copy()

        if pivot is None:
            pivot = (self.rect.width // 2, self.rect.height // 2)

        rotated_surf = pygame.transform.rotate(self._original_surface, angle)
        self.surface = rotated_surf

        offset_x = pivot[0] - rotated_surf.get_width() / 2
        offset_y = pivot[1] - rotated_surf.get_height() / 2
        self.rect = rotated_surf.get_rect(
            center=(self.rect.centerx - offset_x, self.rect.centery - offset_y)
        )
    
    def scale(self, scale: typing.Tuple[float, float]):
        if self._original_surface is None:
            self._original_surface = self.surface.copy()

        self.surface = pygame.transform.scale(
            self._original_surface,
            (int(self.rect.width * scale[0]), int(self.rect.height * scale[1]))
        )
        self.rect = self.surface.get_rect(center=self.rect.center)
    
    def flip(self, x: bool=False, y: bool=False):
        if self._original_surface is None:
            self._original_surface = self.surface.copy()

        self.surface = pygame.transform.flip(self._original_surface, x, y)
    
    def move(self, dx: int, dy: int):
        self.rect = self.rect.move(dx, dy)
    
    def set_pos(self, pos: typing.Tuple[int, int]):
        self.rect.topleft = pos
    
    def get_pos(self) -> typing.Tuple[int, int]:
        return self.rect.topleft

class UMainWindow:
    def __init__(self, size: typing.Tuple[int, int], title: str="Pygamu Window", fps: int = 60):
        self.title = title
        self.size = size
        self.surface = pygame.display.set_mode(size)
        self.clock = pygame.time.Clock()

        self.running = True
        self.paused = False
        self.fps = fps
        self.event_handlers = {}
        self.loop_func = None

        self.dt = 0
        self.dt_factor = 1.0

        self.pressed_keys = pygame.key.get_pressed()
        self.mouse_pos = (0, 0)
        self.mouse_pressed = (False, False, False)

        self.interactables: typing.List[UInteractable] = []

        pygame.display.set_caption(self.title)
    
    def add_interactable(self, obj: UInteractable) -> None:
        if obj not in self.interactables:
            self.interactables.append(obj)

    def remove_interactable(self, obj: UInteractable) -> None:
        if obj in self.interactables:
            self.interactables.remove(obj)

    def bind(self, event_type: int, handler: typing.Callable[[pygame.event.Event], None]):
        self.event_handlers[event_type] = handler

    def unbind(self, event_type: int):
        if event_type in self.event_handlers:
            del self.event_handlers[event_type]

    def loop(self, loop_func):
        self.loop_func = loop_func

    
    def on_mouse_right_click(self, func):
        def handler(event):
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                func()
        self.bind(pygame.MOUSEBUTTONDOWN, handler)
    
    def on_key_down(self, key, func):
        def handler(event):
            if event.type == pygame.KEYDOWN and event.key == key:
                func()
        self.bind(pygame.KEYDOWN, handler)
    
    def on_key_up(self, key, func):
        def handler(event):
            if event.type == pygame.KEYUP and event.key == key:
                func()
        self.bind(pygame.KEYUP, handler)
    
    def on_mouse_move(self, func):
        def handler(event):
            if event.type == pygame.MOUSEMOTION:
                func(event.pos)
        self.bind(pygame.MOUSEMOTION, handler)
    
    def on_mouse_down(self, button, func):
        def handler(event):
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == button:
                func(event.pos)
        self.bind(pygame.MOUSEBUTTONDOWN, handler)
    
    def on_mouse_up(self, button, func):
        def handler(event):
            if event.type == pygame.MOUSEBUTTONUP and event.button == button:
                func(event.pos)
        self.bind(pygame.MOUSEBUTTONUP, handler)



    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type in self.event_handlers:
                    print(event)
                    self.event_handlers[event.type](event)
            
            self.pressed_keys = pygame.key.get_pressed()
            self.mouse_pos = pygame.mouse.get_pos()
            self.mouse_pressed = pygame.mouse.get_pressed()

            
            for item in self.interactables:
                item.update_interact(self.mouse_pos, self.mouse_pressed[0])

            
            if not self.paused and self.loop_func:
                self.loop_func()

            
            pygame.display.flip()
            self.surface.fill((0, 0, 0))

            
            self.dt = self.clock.tick(self.fps)
            self.dt_factor = self.dt / (1000 / self.fps)

class UGrid:
    """
    UGrid: Utils Grid
    A grid of cells.
    If you need to control pixels, set the cell size to 1x1.
    """
    
    @dataclasses.dataclass
    class UCell:
        """
        UCell: Utils Cell
        A cell in the grid.
        It's just for the UGrid object. ;)
        """
        pos: typing.Tuple[int, int]
        obj: typing.Optional[UObject] = None
    
    def __init__(self, cell_size: typing.Tuple[int, int], rcnum: typing.Tuple[int, int], auto_resize: bool=True):
        self.cell_size = cell_size
        self.rcnum = rcnum
        self.cells = []
        self.auto_resize = auto_resize
        for i in range(rcnum[0]):
            row = []
            for j in range(rcnum[1]):
                row.append(UGrid.UCell((i, j)))
            self.cells.append(row)
    
    def blit(self, surface: pygame.Surface, pos: typing.Tuple[int, int]=(0, 0)):
        ox, oy = pos
        cx, cy = self.cell_size

        if self.auto_resize:
            for row in self.cells:
                for cell in row:
                    obj = cell.obj
                    if obj is not None and obj.visible:
                        x = ox + cell.pos[0] * cx
                        y = oy + cell.pos[1] * cy
                        obj.blit(surface, (x, y))
        else:
            render_list = []
            for row in self.cells:
                for cell in row:
                    obj = cell.obj
                    if obj is not None and obj.visible:
                        x = ox + cell.pos[0] * cx
                        y = oy + cell.pos[1] * cy
                        render_list.append((obj.z, x, y, obj))
            
            render_list.sort(key=lambda item: item[0])
            for z, x, y, obj in render_list:
                obj.blit(surface, (x, y))

    def set_obj(self, gridpos: typing.Tuple[int, int], obj: UObject):
        if not self.validate(gridpos):
            raise ValueError("Grid position out of range.")
        
        if self.auto_resize:
            obj.surface = pygame.transform.scale(obj.surface, self.cell_size)
            obj.rect.size = self.cell_size

        self.cells[gridpos[0]][gridpos[1]].obj = obj
    
    def get_obj(self, grid_pos: typing.Tuple[int, int]) -> typing.Optional[UObject]:
        if not self.validate(grid_pos):
            raise ValueError("Grid position out of range.")
        return self.cells[grid_pos[0]][grid_pos[1]].obj
    
    def clear_obj(self, grid_pos: typing.Tuple[int, int]):
        if self.validate(grid_pos):
            self.cells[grid_pos[0]][grid_pos[1]].obj = None
    
    def screen_to_grid(self, pos: typing.Tuple[int, int], offset: typing.Tuple[int, int] = (0, 0)) -> typing.Tuple[int, int]:
        x = (pos[0] - offset[0]) // self.cell_size[0]
        y = (pos[1] - offset[1]) // self.cell_size[1]
        return (x, y)

    def grid_to_screen(self, grid_pos: typing.Tuple[int, int], offset: typing.Tuple[int, int] = (0, 0)) -> typing.Tuple[int, int]:
        x = grid_pos[0] * self.cell_size[0] + offset[0]
        y = grid_pos[1] * self.cell_size[1] + offset[1]
        return (x, y)

    def clear(self):
        for row in self.cells:
            for cell in row:
                cell.obj = None
    
    def validate(self, grid_pos: typing.Tuple[int, int]) -> bool:
        gx, gy = grid_pos
        cols, rows = self.rcnum
        return 0 <= gx < cols and 0 <= gy < rows
    
    def get_cell_size(self) -> typing.Tuple[int, int]:
        return self.cell_size
    
    def row(self, row_num: int) -> typing.List[typing.Optional[UObject]]:
        if not self.validate((row_num, 0)):
            raise ValueError("Row number out of range.")
        return [cell.obj for cell in self.cells[row_num]]
    
    def col(self, col_num: int) -> typing.List[typing.Optional[UObject]]:
        if not self.validate((0, col_num)):
            raise ValueError("Column number out of range.")
        return [self.cells[i][col_num].obj for i in range(self.rcnum[0])]
    
    def get_neighbours(self, grid_pos: typing.Tuple[int, int], diagonals: bool = True) -> typing.List[typing.Optional[UObject]]:
        x, y = grid_pos
        neighbours = []
        directions = [
            (0, -1), (0, 1), (-1, 0), (1, 0)
        ]
        if diagonals:
            directions += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if self.validate((nx, ny)):
                neighbours.append(self.get_obj((nx, ny)))
        return neighbours
    
    def get_all_objects(self) -> typing.List[UObject]:
        objects = []
        for row in self.cells:
            for cell in row:
                if cell.obj is not None:
                    objects.append(cell.obj)
        return objects
    
    def get_all_cells(self) -> typing.List[UCell]:
        cells = []
        for row in self.cells:
            for cell in row:
                cells.append(cell)
        return cells
    
    def get_all_grid_positions(self) -> typing.List[typing.Tuple[int, int]]:
        positions = []
        for i in range(self.rcnum[0]):
            for j in range(self.rcnum[1]):
                positions.append((i, j))
        return positions
    
    def get_all_grid_positions_in_rect(self, rect: pygame.Rect) -> typing.List[typing.Tuple[int, int]]:
        positions = []
        for i in range(self.rcnum[0]):
            for j in range(self.rcnum[1]):
                sx, sy = self.grid_to_screen((i, j))
                if rect.collidepoint(sx, sy):
                    positions.append((i, j))
        return positions
    
    def get_all_cells_in_circle(self, center: typing.Tuple[int, int], radius: int) -> typing.List[UCell]:
        cells = []
        cx, cy = center
        r_sq = radius * radius
        for row in self.cells:
            for cell in row:
                x, y = self.grid_to_screen(cell.pos)
                dx = x - cx
                dy = y - cy
                if dx*dx + dy*dy <= r_sq:
                    cells.append(cell)
        return cells
    
    def get_empty_cells(self) -> typing.List[UCell]:
        cells = []
        for row in self.cells:
            for cell in row:
                if cell.obj is None:
                    cells.append(cell)
        return cells
    
    def safe_exec(self, func, *param):
        try:
            return func(*param)
        except:
            return None

class UMusicFile:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.music = pygame.mixer.Sound(file_path)
    
    def play(self, loops: int=0):
        self.music.play(loops)
    
    def bgm(self, loops:int=-1):
        self.music.set_volume(0.5)
        self.music.play(loops)
    
    def stop(self):
        self.music.stop()
    
    def set_volume(self, volume: float):
        self.music.set_volume(volume)

    def fadeout(self, time: int):
        self.music.fadeout(time)

class UMusicFolder:
    def __init__(self, musics: typing.Dict[str, UMusicFile]):
        self.musics = musics
    
    def play(self, name: str, loops: int=0):
        if name in self.musics:
            self.musics[name].play(loops)
    
    def bgm(self, name: str, loops:int=-1):
        if name in self.musics:
            self.musics[name].bgm(loops)
    
    def stop(self, name: str):
        if name in self.musics:
            self.musics[name].stop()
    
    def set_volume(self, name: str, volume: float):
        if name in self.musics:
            self.musics[name].set_volume(volume)
    
    def fadeout(self, name: str, time: int):
        if name in self.musics:
            self.musics[name].fadeout(time)

class UPreSets:
    @classmethod
    def text(cls, text: str, font_path: str="arial.ttf", font_size: int=24, pos: typing.Tuple[int, int]=(0, 0), color: typing.Tuple[int, int, int]=(255, 255, 255)):
        font = cached_fonts.get(font_path, None)
        if font is None:
            font = pygame.font.Font(font_path, font_size)
            cached_fonts[font_path] = font
        surface = font.render(text, True, color)
        return UObject(surface, surface.get_rect().move(pos[0], pos[1]))
    
    @classmethod
    def image(cls, image_path: str, pos: typing.Tuple[int, int]=(0, 0)):
        surface = pygame.image.load(image_path)
        return UObject(surface, surface.get_rect().move(pos[0], pos[1]))
    
    @classmethod
    def rect(cls, size: typing.Tuple[int, int], pos: typing.Tuple[int, int]=(0, 0), color: typing.Tuple[int, int, int]=(255, 255, 255)):
        surface = pygame.Surface(size)
        pygame.draw.rect(surface, color, (pos[0], pos[1], size[0], size[1]))
        return UObject(surface, surface.get_rect())
    
    @classmethod
    def circle(cls, radius: int, pos: typing.Tuple[int, int]=(0, 0), color: typing.Tuple[int, int, int]=(255, 255, 255)):
        surface = pygame.Surface((radius*2, radius*2)).convert_alpha()
        pygame.draw.circle(surface, color, (radius+pos[0], radius+pos[1]), radius)
        return UObject(surface, surface.get_rect().move(pos[0], pos[1]))
    
    @classmethod
    def pixel(cls, width:int, height:int):
        grid = UGrid((1, 1), (width, height), auto_resize=False)
        return grid
    
    @classmethod
    def load_image(cls, image_path: str):
        image = pygame.image.load(image_path)
        rect = image.get_rect()
        return UObject(image, rect)
    
    @classmethod
    def line(cls, start: typing.Tuple[int, int], end: typing.Tuple[int, int], width: int, color: typing.Tuple[int, int, int]=(255, 255, 255)):
        start, end = (end, start) if start[0] < end[0] else (start, end)
        surface = pygame.Surface((end[0] + start[0], end[1] + start[1]))
        pygame.draw.line(surface, color, start, end, width)
        return UObject(surface, surface.get_rect())
    
    @classmethod
    def pixel_obj(cls, color: typing.Tuple[int, int, int]=(255, 255, 255)) -> UObject:
        surface = pygame.Surface((1, 1))
        surface.fill(color)
        return UObject(surface, surface.get_rect())

    

class USprite(UObject):
    frames: typing.List[pygame.Surface]
    frame_interval: int
    current_frame: int = 0
    timer: int = 0
    loop: bool = True
    playing: bool = True
    reverse: bool = False

    def __init__(self, frames: typing.List[pygame.Surface]|None=None, frame_interval: int=100, loop: bool=True, reverse: bool=False):
        self.frames = frames if frames is not None else [].copy()
        self.frame_interval = frame_interval
        self.loop = loop
        self.reverse = reverse


    def __post_init__(self):
        if self.frames is None:
            self.frames = []
        if self.frames and len(self.frames) > 0:
            self.surface = self.frames[0]
            self.rect.size = self.surface.get_size()

    def add_frame(self, surf: pygame.Surface) -> None:
        self.frames.append(surf)

    def add_frames(self, surfs: typing.List[pygame.Surface]) -> None:
        self.frames.extend(surfs)

    def play(self) -> None:
        self.playing = True

    def pause(self) -> None:
        self.playing = False

    def reset(self) -> None:
        self.current_frame = 0
        self.timer = 0
        if self.frames:
            self.surface = self.frames[0]

    def update(self, dt: int) -> None:
        if not self.playing or not self.frames:
            return
        self.timer += dt
        if self.timer >= self.frame_interval:
            self.timer = 0
            frame_count = len(self.frames)
            if not self.reverse:
                self.current_frame += 1
                if self.current_frame >= frame_count:
                    if self.loop:
                        self.current_frame = 0
                    else:
                        self.current_frame = frame_count - 1
                        self.playing = False
            else:
                self.current_frame -= 1
                if self.current_frame < 0:
                    if self.loop:
                        self.current_frame = frame_count - 1
                    else:
                        self.current_frame = 0
                        self.playing = False
            self.surface = self.frames[self.current_frame]

    def blit(self, surface: pygame.Surface, pos: typing.Tuple[int, int]|None = None) -> None:
        if not self.visible:
            return
        if pos is None:
            surface.blit(self.surface, self.rect)
        else:
            surface.blit(self.surface, pos)

    def move(self, dx: int, dy: int) -> None:
        self.rect.x += dx
        self.rect.y += dy

    def set_pos(self, pos: typing.Tuple[int, int]) -> None:
        self.rect.topleft = pos

    def get_pos(self) -> typing.Tuple[int, int]:
        return (self.rect.x, self.rect.y)

class UInteractable(UObject, ABC):
    @abstractmethod
    def update_interact(self, mouse_pos: tuple[int, int], mouse_down: bool) -> None:
        pass

@dataclasses.dataclass
class UButton(UInteractable):
    surface: pygame.Surface
    rect: pygame.Rect
    surf_normal: pygame.Surface = dataclasses.field(default_factory=lambda: pygame.Surface((0, 0)))
    surf_hover: pygame.Surface = dataclasses.field(default_factory=lambda: pygame.Surface((0, 0)))
    surf_press: pygame.Surface = dataclasses.field(default_factory=lambda: pygame.Surface((0, 0)))

    is_hover: bool = False
    is_press: bool = False
    click_callback: typing.Callable[[], None] | None = None
    visible: bool = True
    z: int = 0

    def __post_init__(self):
        self.surface = self.surf_normal

    def set_callback(self, func: typing.Callable[[], None]) -> None:
        self.click_callback = func

    def update_interact(self, mouse_pos: tuple[int, int], mouse_down: bool) -> None:
        if not self.visible:
            return
        self.is_hover = self.rect.collidepoint(mouse_pos)
        if self.is_hover:
            if mouse_down:
                self.is_press = True
                self.surface = self.surf_press
            else:
                if self.is_press:
                    self.is_press = False
                    if self.click_callback:
                        self.click_callback()
                self.surface = self.surf_hover
        else:
            self.is_press = False
            self.surface = self.surf_normal

    def blit(self, surface: pygame.Surface, pos: tuple[int, int]|None = None) -> None:
        if not self.visible:
            return
        surface.blit(self.surface, pos if pos is not None else self.rect)

    def move(self, dx: int, dy: int) -> None:
        self.rect.x += dx
        self.rect.y += dy

    def set_pos(self, pos: tuple[int, int]) -> None:
        self.rect.topleft = pos

    def get_pos(self) -> tuple[int, int]:
        return self.rect.x, self.rect.y

class UHelpers:

    @staticmethod
    def safe_exec(func, *param):
        try:
            return func(*param)
        except:
            return None

pygame.font.init()
pygame.mixer.init()
pygame.init()