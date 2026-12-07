import random
import pygame

pygame.font.init()

cell_size = 10

sand_colors = [
    (220, 200, 120),
    (215, 195, 115),
    (210, 190, 110)
]

water_colors = [
    (50, 130, 200),
    (55, 135, 205),
    (45, 125, 195)
]

stone_colors = [
    (50, 50, 50),
    (60, 60, 60),
    (70, 70, 70)
]

iron_colors = [
    (142, 142, 142),
    (150, 150, 150),
    (145, 145, 145)
]

rust_colors = [
    (155, 104, 82),
    (168, 79, 22),
    (187, 109, 56)
]

dirty_water_colors = [
    (60, 120, 70),
    (75, 140, 85),
    (90, 160, 100)
]

liquids=('water','dirty_water')

pixels = []                # список пікселів: [x_px, y_px, type, color]
occupied = {}              # {(gx, gy): type} — grid-координати

W, H = 800, 600
floor_height = 50
sc = pygame.display.set_mode(((W // cell_size) * cell_size, (H // cell_size) * cell_size))
clock = pygame.time.Clock()

# ------------------ УТИЛІТИ ------------------

def grid_size():
    return W // cell_size, H // cell_size

def floor_offset_cells():
    return floor_height // cell_size

def can_move(x, y):
    """Чи можна переміститися в grid-координати (x,y)"""
    gx_max, gy_max = grid_size()
    if x < 0 or x >= gx_max or y < 0 or y >= gy_max - floor_offset_cells():
        return False
    return (x, y) not in occupied

def add_pixel(x, y, typ):
    """Додати піксель у grid-координатах (x,y) якщо вільно"""
    if not can_move(x, y):
        return
    if typ == 'sand':
        color = random.choice(sand_colors)
    elif typ == 'water':
        color = random.choice(water_colors)
    elif typ == 'iron':
        color = random.choice(iron_colors)
    elif typ == 'stone':
        color = random.choice(stone_colors)
    elif typ == 'rust':
        color = random.choice(rust_colors)
    elif typ == 'dirty_water':
        color = random.choice(dirty_water_colors)
    elif typ == 'eraser':
        return
    else:
        color = (255, 255, 255)
    pixel = [x * cell_size, y * cell_size, typ, color]
    pixels.append(pixel)
    occupied[(x, y)] = typ

def get_pixel_at(x, y):
    """Повертає об'єкт пікселя в grid-координатах або None"""
    for p in pixels:
        if p[0] // cell_size == x and p[1] // cell_size == y:
            return p
    return None

def move_pixel(pix, dx, dy):
    """Перемістити піксель на (dx, dy) в grid-координатах.
       Викликається лише коли ціль вільна (can_move True)."""
    old_gx, old_gy = pix[0] // cell_size, pix[1] // cell_size
    new_gx, new_gy = old_gx + dx, old_gy + dy
    # Оновлюємо координати
    pix[0] += dx * cell_size
    pix[1] += dy * cell_size
    # Оновлюємо occupied: додаємо нову позицію, потім очищаємо стару
    occupied[(new_gx, new_gy)] = pix[2]
    if (old_gx, old_gy) in occupied:
        # безпечний поп: можливо вже змінено іншим процесом
        occupied.pop((old_gx, old_gy), None)

def swap_positions(p1, p2):
    """Безпечний обмін позиціями двох пікселів (для water<->water або sand<->water)"""
    x1, y1 = p1[0] // cell_size, p1[1] // cell_size
    x2, y2 = p2[0] // cell_size, p2[1] // cell_size
    # обмін координат (в пікселях)
    p1[0], p1[1], p2[0], p2[1] = p2[0], p2[1], p1[0], p1[1]
    # оновлення occupied
    occupied[(x1, y1)] = p2[2]
    occupied[(x2, y2)] = p1[2]

# ------------------ ЛОГІКА матерії ------------------

def update_sand(pix):
    x = pix[0] // cell_size
    y = pix[1] // cell_size

    below = (x, y + 1)
    bl = (x - 1, y + 1)
    br = (x + 1, y + 1)

    # міняємося з водою під собою (щоб вода піднімалась)
    if below in occupied and occupied[below] in liquids:
        water_pix = get_pixel_at(x, y + 1)
        if water_pix:
            swap_positions(pix, water_pix)
        return

    # падіння вниз
    if can_move(x, y + 1):
        move_pixel(pix, 0, 1)
        return

    # діагоналі вниз
    if can_move(x - 1, y + 1):
        move_pixel(pix, -1, 1)
    elif can_move(x + 1, y + 1):
        move_pixel(pix, 1, 1)
    else:
        # якщо вода по діагоналі — обмінятися (щоб пісок "посунув" воду)
        if bl in occupied and occupied[bl] in liquids:
            water_pix = get_pixel_at(x - 1, y + 1)
            if water_pix:
                swap_positions(pix, water_pix)
                return
        if br in occupied and occupied[br] in liquids:
            water_pix = get_pixel_at(x + 1, y + 1)
            if water_pix:
                swap_positions(pix, water_pix)
                return

def update_water(pix):
    x = pix[0] // cell_size
    y = pix[1] // cell_size

    # падіння вниз
    if can_move(x, y + 1):
        move_pixel(pix, 0, 1)
        return

    # діагоналі вниз
    if can_move(x - 1, y + 1):
        move_pixel(pix, -1, 1)
        return
    if can_move(x + 1, y + 1):
        move_pixel(pix, 1, 1)
        return

    # бокові рухи
    side_dirs = [-1, 1]
    random.shuffle(side_dirs)
    for dx in side_dirs:
        if can_move(x + dx, y):
            move_pixel(pix, dx, 0)
            return

    # вертикальне та бокове перемішування між водними пікселями
    MIX_CHANCE = 0.03
    if random.random() < MIX_CHANCE:
        neighbors = [(-1,0),(1,0),(0,-1),(0,1)]  # в т.ч. вгору та вниз
        random.shuffle(neighbors)
        for dx, dy in neighbors:
            nx, ny = x + dx, y + dy
            if (nx, ny) in occupied and occupied[(nx, ny)] in liquids:
                other = get_pixel_at(nx, ny)
                if other:
                    swap_positions(pix, other)
                    return

def update_stone(pix):
    x = pix[0] // cell_size
    y = pix[1] // cell_size

    below = (x, y + 1)
    if below in occupied and occupied[below] in liquids:
        water_pix = get_pixel_at(x, y + 1)
        if water_pix:
            swap_positions(pix, water_pix)
        return

    if can_move(x, y + 1):
        move_pixel(pix, 0, 1)
        return

def update_iron(pix, to_add, to_remove):
    x = pix[0] // cell_size
    y = pix[1] // cell_size

    for nx, ny in [(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]:
        if (nx, ny) in occupied and occupied[(nx, ny)] == 'water':
            if random.random()<0.05:
                # помічаємо пікселі на видалення
                to_remove.add((x, y))
                to_remove.add((nx, ny))
                # додаємо нові після циклу
                to_add.append(('rust', x, y))
                to_add.append(('dirty_water', nx, ny))
            return

# ------------------ ГОЛОВНИЙ ЦИКЛ ------------------

chosen_type = 'sand'
mouseButtonDown = False
chosen_type_font = pygame.font.Font(None, 30)
chosen_type_text = chosen_type_font.render('sand', 0, (215, 195, 115))
painting_range = 3

pygame.mouse.set_visible(False)

while True:
    # 1) Обробка подій
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            quit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouseButtonDown = True
            if event.button == 4 and painting_range < 30:
                painting_range += 2
            if event.button == 5 and painting_range > 2:
                painting_range -= 2
        if event.type == pygame.MOUSEBUTTONUP:
            mouseButtonDown = False

    mx, my = pygame.mouse.get_pos()

    # Малюємо на основі миші (додаємо пікселі)
    if mouseButtonDown:
        brush_coords = []
        for bx in range(painting_range):
            for by in range(painting_range):
                px = (mx // cell_size) + bx - painting_range // 2
                py = (my // cell_size) + by - painting_range // 2
                brush_coords.append((px, py))

        if chosen_type == 'eraser':
            to_remove = [pos for pos in brush_coords if pos in occupied]
            for pos in to_remove:
                p = get_pixel_at(*pos)
                if p:
                    try:
                        pixels.remove(p)
                    except ValueError:
                        pass
                occupied.pop(pos, None)
        else:
            for px, py in brush_coords:
                add_pixel(px, py, chosen_type)

    # клавіші вибору матеріалу
    key = pygame.key.get_pressed()
    if key[pygame.K_1]:
        chosen_type = 'sand'
        chosen_type_text = chosen_type_font.render('sand', 0, (215, 195, 115))
    if key[pygame.K_2]:
        chosen_type = 'water'
        chosen_type_text = chosen_type_font.render('water', 0, (50, 130, 200))
    if key[pygame.K_3]:
        chosen_type = 'stone'
        chosen_type_text = chosen_type_font.render('stone', 0, (150, 150, 150))
    if key[pygame.K_4]:
        chosen_type = 'iron'
        chosen_type_text = chosen_type_font.render('iron', 0, (150, 150, 150))
    if key[pygame.K_0]:
        chosen_type = 'eraser'
        chosen_type_text = chosen_type_font.render('eraser', 0, (150, 150, 150))

    # 2) ОЧИЩЕННЯ екрану
    sc.fill((0, 0, 0))

    # 3) ОНОВЛЕННЯ логіки
    to_add = []  # нові пікселі після реакцій
    to_remove = set()  # позиції для видалення

    # оптимізований порядок: знизу-вгору, випадковий порядок для частини
    pixels.sort(key=lambda p: p[1], reverse=True)
    random.shuffle(pixels[:len(pixels) // 2])

    for pix in pixels[:]:
        t = pix[2]
        if t == 'sand':
            update_sand(pix)
        elif t in ('water', 'dirty_water'):
            update_water(pix)
        elif t in ('stone', 'rust'):
            update_stone(pix)
        elif t == 'iron':
            update_iron(pix, to_add, to_remove)

    # видалення старих і додавання нових
    if to_remove:
        pixels[:] = [p for p in pixels if (p[0] // cell_size, p[1] // cell_size) not in to_remove]
        for pos in to_remove:
            occupied.pop(pos, None)

    for typ, x, y in to_add:
        add_pixel(x, y, typ)

    # 4) МАЛЮВАННЯ всіх пікселів (після оновлень)
    for pix in pixels:
        pygame.draw.rect(sc, pix[3], (pix[0], pix[1], cell_size, cell_size))

    # інтерфейс
    pygame.draw.rect(sc, (50, 50, 50), (0, H - floor_height, W, floor_height))
    sc.blit(chosen_type_text, (20, H - 40))

    # рамка пензля
    pygame.draw.rect(sc, (100, 100, 100),
                     pygame.Rect(
                         (mx // cell_size - painting_range // 2) * cell_size,
                         (my // cell_size - painting_range // 2) * cell_size,
                         painting_range * cell_size,
                         painting_range * cell_size
                     ), 1)

    pygame.display.update()
    clock.tick(60)
