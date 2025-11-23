import pygame
import sys
import math

# Инициализация Pygame
pygame.init()

# Константы
WIDTH, HEIGHT = 1000, 600
FPS = 60
BACKGROUND_COLOR = (240, 240, 245)
GROUND_COLOR = (100, 150, 100)
GROUND_HEIGHT = 100
TEXT_COLOR = (30, 30, 30)
INPUT_BG_COLOR = (255, 255, 255)
INPUT_BORDER_COLOR = (180, 180, 180)
BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER_COLOR = (90, 150, 200)
RESULT_COLOR = (40, 100, 40)
FORMULA_COLOR = (120, 80, 160)
GRAVITY = 9.8  # м/с²

# Коэффициенты трения для разных поверхностей
SURFACES = {
    "Лёд": {"friction": 0.01, "color": (200, 230, 255), "name": "Лёд"},
    "Стекло": {"friction": 0.03, "color": (220, 220, 220), "name": "Стекло"},
    "Дерево": {"friction": 0.1, "color": (139, 69, 19), "name": "Дерево"},
    "Железо": {"friction": 0.2, "color": (120, 120, 120), "name": "Железо"},
    "Бетон": {"friction": 0.3, "color": (150, 150, 150), "name": "Бетон"},
    "Песок": {"friction": 0.4, "color": (194, 178, 128), "name": "Песок"}
}

# Материалы для тела (цвета и плотности)
MATERIALS = {
    "Лёд": {"color": (200, 230, 255), "density": 900},
    "Стекло": {"color": (220, 220, 220), "density": 2500},
    "Дерево": {"color": (139, 69, 19), "density": 700},
    "Железо": {"color": (120, 120, 120), "density": 7800},
    "Бетон": {"color": (150, 150, 150), "density": 2400},
    "Песок": {"color": (194, 178, 128), "density": 1600}
}

# Параметры воздуха
AIR_DENSITY = 1.2  # кг/м³ (плотность воздуха)
DRAG_COEFFICIENT = 0.3  # Коэффициент сопротивления для прямоугольного тела

# Создание окна
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Виртуальная лаборатория: Закон Ньютона")
clock = pygame.time.Clock()

# Шрифты
font_large = pygame.font.SysFont("Arial", 32, bold=True)
font_medium = pygame.font.SysFont("Arial", 24)
font_small = pygame.font.SysFont("Arial", 18)
font_formula = pygame.font.SysFont("Arial", 20, bold=True)


class SelectionScreen:
    def __init__(self):
        self.visible = True
        self.current_screen = "surface"  # "surface", "material"
        self.selected_surface = "Дерево"
        self.selected_material = "Дерево"
        self.surface_buttons = []
        self.material_buttons = []
        self.confirm_rect = None
        self.back_button_rect = None
        self.create_buttons()

    def create_buttons(self):
        button_width = 150
        button_height = 60
        start_x = WIDTH // 2 - 250
        start_y = HEIGHT // 2 - 100

        # Кнопки для поверхностей
        surfaces = list(SURFACES.keys())
        for i, surface in enumerate(surfaces):
            x = start_x + (i % 3) * (button_width + 20)
            y = start_y + (i // 3) * (button_height + 15)
            rect = pygame.Rect(x, y, button_width, button_height)
            self.surface_buttons.append({"rect": rect, "surface": surface})

        # Кнопки для материалов
        materials = list(MATERIALS.keys())
        for i, material in enumerate(materials):
            x = start_x + (i % 3) * (button_width + 20)
            y = start_y + (i // 3) * (button_height + 15)
            rect = pygame.Rect(x, y, button_width, button_height)
            self.material_buttons.append({"rect": rect, "material": material})

    def draw(self, screen):
        if not self.visible:
            return

        # Полупрозрачный фон
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        screen.blit(overlay, (0, 0))

        # Панель выбора
        panel_rect = pygame.Rect(WIDTH // 2 - 300, HEIGHT // 2 - 200, 600, 400)
        pygame.draw.rect(screen, (255, 255, 255), panel_rect, border_radius=20)
        pygame.draw.rect(screen, (70, 130, 180), panel_rect, 3, border_radius=20)

        # Заголовок
        if self.current_screen == "surface":
            title_text = "Выберите поверхность"
        else:
            title_text = "Выберите материал тела"

        title = font_large.render(title_text, True, TEXT_COLOR)
        screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_rect.y + 30))

        # Кнопки возврата (только не на первом экране)
        self.back_button_rect = None
        if self.current_screen == "material":
            self.back_button_rect = pygame.Rect(panel_rect.x + 20, panel_rect.y + 20, 40, 40)
            pygame.draw.rect(screen, (150, 150, 150), self.back_button_rect, border_radius=5)
            back_text = font_medium.render("←", True, TEXT_COLOR)
            screen.blit(back_text, (self.back_button_rect.centerx - back_text.get_width() // 2,
                                    self.back_button_rect.centery - back_text.get_height() // 2))

        # Кнопки поверхностей или материалов
        buttons = self.surface_buttons if self.current_screen == "surface" else self.material_buttons

        for button in buttons:
            if self.current_screen == "surface":
                color = SURFACES[button["surface"]]["color"]
                is_selected = button["surface"] == self.selected_surface
                text = button["surface"]
                info_text = f"μ = {SURFACES[button['surface']]['friction']}"
            else:
                color = MATERIALS[button["material"]]["color"]
                is_selected = button["material"] == self.selected_material
                text = button["material"]
                info_text = f"ρ = {MATERIALS[button['material']]['density']} кг/м³"

            if is_selected:
                pygame.draw.rect(screen, color, button["rect"], border_radius=10)
                pygame.draw.rect(screen, (255, 0, 0), button["rect"], 3, border_radius=10)
            else:
                pygame.draw.rect(screen, color, button["rect"], border_radius=10)
                pygame.draw.rect(screen, (100, 100, 100), button["rect"], 2, border_radius=10)

            button_text = font_medium.render(text, True, TEXT_COLOR)
            text_rect = button_text.get_rect(center=button["rect"].center)
            screen.blit(button_text, text_rect)

            # Дополнительная информация
            info_surface = font_small.render(info_text, True, TEXT_COLOR)
            screen.blit(info_surface, (button["rect"].x + 10, button["rect"].y + 40))

        # Кнопка подтверждения/продолжения
        if self.current_screen == "surface":
            confirm_text = "Далее →"
        else:
            confirm_text = "Начать эксперимент"

        self.confirm_rect = pygame.Rect(panel_rect.centerx - 75, panel_rect.bottom - 60, 150, 40)
        pygame.draw.rect(screen, BUTTON_COLOR, self.confirm_rect, border_radius=10)
        pygame.draw.rect(screen, (50, 50, 50), self.confirm_rect, 2, border_radius=10)
        confirm_button_text = font_medium.render(confirm_text, True, (255, 255, 255))
        screen.blit(confirm_button_text, (self.confirm_rect.centerx - confirm_button_text.get_width() // 2,
                                          self.confirm_rect.centery - confirm_button_text.get_height() // 2))

    def handle_event(self, event):
        if not self.visible:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos

            # Проверка кнопки возврата
            if self.back_button_rect and self.back_button_rect.collidepoint(pos):
                self.current_screen = "surface"
                return False

            # Проверка кнопок выбора
            buttons = self.surface_buttons if self.current_screen == "surface" else self.material_buttons
            for button in buttons:
                if button["rect"].collidepoint(pos):
                    if self.current_screen == "surface":
                        self.selected_surface = button["surface"]
                    else:
                        self.selected_material = button["material"]
                    return False

            # Проверка кнопки подтверждения
            if self.confirm_rect and self.confirm_rect.collidepoint(pos):
                if self.current_screen == "surface":
                    self.current_screen = "material"
                else:
                    self.visible = False  # Завершение выбора
                return False

        return False


class InputBox:
    def __init__(self, x, y, width, height, text='', label=''):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = INPUT_BORDER_COLOR
        self.text = text
        self.label = label
        self.txt_surface = font_medium.render(text, True, TEXT_COLOR)
        self.active = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = True
            else:
                self.active = False
            self.color = (100, 160, 210) if self.active else INPUT_BORDER_COLOR
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    self.active = False
                    self.color = INPUT_BORDER_COLOR
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                else:
                    if event.unicode.isdigit() or event.unicode == '.':
                        self.text += event.unicode
                self.txt_surface = font_medium.render(self.text, True, TEXT_COLOR)

    def update(self):
        width = max(200, self.txt_surface.get_width() + 10)
        self.rect.w = width

    def draw(self, screen):
        label_surface = font_medium.render(self.label, True, TEXT_COLOR)
        screen.blit(label_surface, (self.rect.x, self.rect.y - 30))

        pygame.draw.rect(screen, INPUT_BG_COLOR, self.rect)
        pygame.draw.rect(screen, self.color, self.rect, 2)
        screen.blit(self.txt_surface, (self.rect.x + 5, self.rect.y + 5))

    def get_value(self):
        try:
            return float(self.text) if self.text else 0
        except ValueError:
            return 0


class Button:
    def __init__(self, x, y, width, height, text, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = BUTTON_COLOR
        self.text = text
        self.action = action
        self.hovered = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
            self.color = BUTTON_HOVER_COLOR if self.hovered else BUTTON_COLOR
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.hovered and self.action:
                self.action()

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=10)
        pygame.draw.rect(screen, (50, 50, 50), self.rect, 2, border_radius=10)
        text_surface = font_medium.render(self.text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class PhysicsBox:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.velocity = 0
        self.acceleration = 0
        self.moving = False
        self.force_applied = False
        self.max_velocity = 0
        self.initial_force = 0
        self.initial_mass = 0
        self.show_results = False
        self.friction_force = 0
        self.drag_force = 0
        self.current_surface = "Дерево"
        self.current_material = "Дерево"
        self.force_duration = 0.1  # Длительность приложения силы в секундах
        self.force_timer = 0
        self.distance_traveled = 0

        # Площадь поперечного сечения для расчета сопротивления воздуха (м²)
        self.cross_section_area = (width / 100) * (height / 100)

    def apply_force(self, force, mass, surface, material):
        if mass > 0:
            self.x = 100  # Сбрасываем позицию
            self.velocity = 0
            self.moving = True
            self.force_applied = True
            self.initial_force = force
            self.initial_mass = mass
            self.max_velocity = 0
            self.show_results = False
            self.current_surface = surface
            self.current_material = material
            self.force_timer = self.force_duration
            self.distance_traveled = 0

            # Сила трения (Fтр = μ * N = μ * m * g)
            friction_coef = SURFACES[surface]["friction"]
            self.friction_force = friction_coef * mass * GRAVITY

            # Начальное ускорение от приложенной силы
            self.acceleration = force / mass

    def update(self):
        if self.moving:
            dt = 1.0 / FPS

            # Если таймер силы активен, применяем силу, иначе только трение и сопротивление
            if self.force_timer > 0:
                self.force_timer -= dt
                # Применяем полную силу
                applied_force = self.initial_force
            else:
                # Сила больше не применяется
                applied_force = 0

            # Сила сопротивления воздуха (Fвозд = 0.5 * ρ * v² * C * A)
            self.drag_force = 0.5 * AIR_DENSITY * (self.velocity ** 2) * DRAG_COEFFICIENT * self.cross_section_area

            # Рассчитываем результирующую силу
            # Трение всегда действует против движения
            friction_direction = -1 if self.velocity >= 0 else 1
            net_force = applied_force + friction_direction * self.friction_force - self.drag_force

            # Ускорение по второму закону Ньютона
            if self.initial_mass > 0:
                self.acceleration = net_force / self.initial_mass

            # Обновляем скорость и позицию
            self.velocity += self.acceleration * dt
            old_x = self.x
            self.x += self.velocity * dt * 50
            self.distance_traveled += abs(self.x - old_x) / 50  # Переводим пиксели в метры

            # Обновляем максимальную скорость
            if abs(self.velocity) > abs(self.max_velocity):
                self.max_velocity = self.velocity

            # Останавливаем объект когда скорость становится очень малой
            if abs(self.velocity) < 0.01:
                self.velocity = 0
                self.acceleration = 0
                self.moving = False
                self.show_results = True

    def draw(self, screen):
        # Рисуем тень
        shadow_rect = pygame.Rect(self.x + 5, self.y + 5, self.width, self.height)
        pygame.draw.rect(screen, (100, 100, 100, 100), shadow_rect, border_radius=10)

        # Рисуем основной прямоугольник цветом выбранного материала
        material_color = MATERIALS[self.current_material]["color"]
        main_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(screen, material_color, main_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), main_rect, 2, border_radius=10)

        # Подпись материала на теле (только если текст помещается)
        if self.width > 60:
            material_text = font_small.render(self.current_material, True, TEXT_COLOR)
            text_rect = material_text.get_rect(center=main_rect.center)
            screen.blit(material_text, text_rect)

        # Рисуем стрелку приложенной силы (только пока сила применяется)
        if self.force_applied and self.moving and self.force_timer > 0:
            arrow_length = min(100, self.initial_force * 3)
            start_x = self.x + self.width
            end_x = start_x + arrow_length

            pygame.draw.line(screen, (255, 0, 0), (start_x, self.y + self.height / 2),
                             (end_x, self.y + self.height / 2), 3)

            arrow_head = [(end_x, self.y + self.height / 2),
                          (end_x - 10, self.y + self.height / 2 - 5),
                          (end_x - 10, self.y + self.height / 2 + 5)]
            pygame.draw.polygon(screen, (255, 0, 0), arrow_head)

            force_text = font_small.render(f"F = {self.initial_force:.1f} Н", True, (255, 0, 0))
            screen.blit(force_text, (end_x - 25, self.y - 20))

        # Рисуем стрелку силы трения (только когда тело движется)
        if self.moving and abs(self.velocity) > 0.1:
            arrow_length = min(80, self.friction_force * 3)
            start_x = self.x
            end_x = start_x - arrow_length

            pygame.draw.line(screen, (150, 75, 0), (start_x, self.y + self.height / 2),
                             (end_x, self.y + self.height / 2), 3)

            arrow_head = [(end_x, self.y + self.height / 2),
                          (end_x + 10, self.y + self.height / 2 - 5),
                          (end_x + 10, self.y + self.height / 2 + 5)]
            pygame.draw.polygon(screen, (150, 75, 0), arrow_head)

            friction_text = font_small.render(f"Fтр = {self.friction_force:.1f} Н", True, (150, 75, 0))
            screen.blit(friction_text, (end_x - 40, self.y - 20))

        # Рисуем стрелку силы сопротивления воздуха
        if self.moving and abs(self.velocity) > 1.0 and self.drag_force > 0.1:
            arrow_length = min(60, self.drag_force * 8)
            start_x = self.x + self.width
            end_x = start_x - arrow_length

            pygame.draw.line(screen, (0, 100, 200), (start_x, self.y + self.height / 4),
                             (end_x, self.y + self.height / 4), 3)

            arrow_head = [(end_x, self.y + self.height / 4),
                          (end_x + 10, self.y + self.height / 4 - 5),
                          (end_x + 10, self.y + self.height / 4 + 5)]
            pygame.draw.polygon(screen, (0, 100, 200), arrow_head)

            drag_text = font_small.render(f"Fвозд = {self.drag_force:.2f} Н", True, (0, 100, 200))
            screen.blit(drag_text, (end_x - 50, self.y - 40))


def start_simulation():
    mass = mass_input.get_value()
    force = force_input.get_value()

    if mass <= 0:
        return

    physics_box.apply_force(force, mass, selector.selected_surface, selector.selected_material)


def reset_simulation():
    physics_box.x = 100
    physics_box.y = HEIGHT - GROUND_HEIGHT - 100
    physics_box.velocity = 0
    physics_box.acceleration = 0
    physics_box.moving = False
    physics_box.force_applied = False
    physics_box.show_results = False
    physics_box.force_timer = 0


def show_selection_screen():
    selector.visible = True
    selector.current_screen = "surface"
    reset_simulation()


# Переменные для управления слайдами
current_slide = 1
total_slides = 3


def draw_fullscreen_results():
    global current_slide

    if not physics_box.show_results or physics_box.initial_mass <= 0:
        return None

    # Полноэкранный полупрозрачный фон
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    screen.blit(overlay, (0, 0))

    # Основная панель результатов
    panel_rect = pygame.Rect(50, 50, WIDTH - 100, HEIGHT - 100)
    pygame.draw.rect(screen, (255, 255, 255), panel_rect, border_radius=20)
    pygame.draw.rect(screen, (70, 130, 180), panel_rect, 4, border_radius=20)

    # Заголовок слайда
    slide_titles = {
        1: "СЛАЙД 1: ИСХОДНЫЕ ДАННЫЕ ЭКСПЕРИМЕНТА",
        2: "СЛАЙД 2: ФИЗИЧЕСКИЕ ФОРМУЛЫ И РАСЧЕТЫ",
        3: "СЛАЙД 3: РЕЗУЛЬТАТЫ ЭКСПЕРИМЕНТА"
    }

    title = font_large.render(slide_titles[current_slide], True, RESULT_COLOR)
    screen.blit(title, (panel_rect.centerx - title.get_width() // 2, panel_rect.y + 20))

    # Индикатор слайдов
    slide_indicator = font_small.render(f"Слайд {current_slide} из {total_slides}", True, (100, 100, 100))
    screen.blit(slide_indicator, (panel_rect.centerx - slide_indicator.get_width() // 2, panel_rect.y + 60))

    buttons = []

    # Отрисовка содержимого в зависимости от текущего слайда
    if current_slide == 1:
        buttons = draw_slide1(panel_rect)
    elif current_slide == 2:
        buttons = draw_slide2(panel_rect)
    elif current_slide == 3:
        buttons = draw_slide3(panel_rect)

    # Кнопки навигации
    nav_buttons = draw_navigation_buttons(panel_rect)
    buttons.extend(nav_buttons)

    return buttons


def draw_slide1(panel_rect):
    buttons = []
    y_offset = panel_rect.y + 100

    # Блок: Исходные данные эксперимента
    section_title = font_medium.render("ПАРАМЕТРЫ ЭКСПЕРИМЕНТА", True, TEXT_COLOR)
    screen.blit(section_title, (panel_rect.centerx - section_title.get_width() // 2, y_offset))
    y_offset += 50

    # Данные в два столбца
    left_column = [
        f"Масса тела: {physics_box.initial_mass:.2f} кг",
        f"Приложенная сила: {physics_box.initial_force:.2f} Н",
        f"Поверхность: {physics_box.current_surface}",
        f"Коэффициент трения: {SURFACES[physics_box.current_surface]['friction']}"
    ]

    right_column = [
        f"Материал тела: {physics_box.current_material}",
        f"Плотность материала: {MATERIALS[physics_box.current_material]['density']} кг/м³",
        f"Ускорение свободного падения: {GRAVITY} м/с²",
        f"Площадь сечения: {physics_box.cross_section_area:.4f} м²"
    ]

    # Левая колонка
    left_x = panel_rect.x + 80
    for i, item in enumerate(left_column):
        text = font_medium.render(item, True, TEXT_COLOR)
        screen.blit(text, (left_x, y_offset + i * 40))

    # Правая колонка
    right_x = panel_rect.centerx + 50
    for i, item in enumerate(right_column):
        text = font_medium.render(item, True, TEXT_COLOR)
        screen.blit(text, (right_x, y_offset + i * 40))

    y_offset += 180

    # Визуализация эксперимента (смещена ниже)
    viz_title = font_medium.render("СХЕМА ЭКСПЕРИМЕНТА", True, TEXT_COLOR)
    screen.blit(viz_title, (panel_rect.centerx - viz_title.get_width() // 2, y_offset))
    y_offset += 40

    # Рисуем упрощенную схему
    surface_color = SURFACES[physics_box.current_surface]["color"]
    surface_rect = pygame.Rect(panel_rect.centerx - 150, y_offset, 300, 30)
    pygame.draw.rect(screen, surface_color, surface_rect, border_radius=5)

    # Тело
    body_color = MATERIALS[physics_box.current_material]["color"]
    body_rect = pygame.Rect(panel_rect.centerx - 25, y_offset - 40, 50, 50)
    pygame.draw.rect(screen, body_color, body_rect, border_radius=8)
    pygame.draw.rect(screen, (50, 50, 50), body_rect, 2, border_radius=8)

    # Стрелка силы
    pygame.draw.line(screen, (255, 0, 0),
                     (body_rect.right + 10, body_rect.centery),
                     (body_rect.right + 60, body_rect.centery), 4)
    arrow_head = [
        (body_rect.right + 60, body_rect.centery),
        (body_rect.right + 50, body_rect.centery - 6),
        (body_rect.right + 50, body_rect.centery + 6)
    ]
    pygame.draw.polygon(screen, (255, 0, 0), arrow_head)

    force_text = font_small.render(f"F = {physics_box.initial_force:.1f} Н", True, (255, 0, 0))
    screen.blit(force_text, (body_rect.right + 65, body_rect.centery - 15))

    return buttons


def draw_slide2(panel_rect):
    buttons = []
    y_offset = panel_rect.y + 100

    # Блок: Основные формулы в два столбца
    section_title = font_medium.render("ФИЗИЧЕСКИЕ ФОРМУЛЫ", True, TEXT_COLOR)
    screen.blit(section_title, (panel_rect.centerx - section_title.get_width() // 2, y_offset))
    y_offset += 50

    # Разделительная линия между колонками
    column_divider = panel_rect.x + panel_rect.width // 2
    pygame.draw.line(screen, (200, 200, 200),
                     (column_divider, y_offset),
                     (column_divider, panel_rect.bottom - 80), 2)

    # ЛЕВАЯ КОЛОНКА - Основные формулы
    left_column_x = panel_rect.x + 50
    left_formulas = [
        ("Второй закон Ньютона:", "F = m × a"),
        ("Сила трения:", "Fтр = μ × N"),
        ("Сила реакции опоры:", "N = m × g"),
        ("Результирующая сила:", "Fₚₑₛ = F - Fтр")
    ]

    for i, (description, formula) in enumerate(left_formulas):
        desc_text = font_small.render(description, True, TEXT_COLOR)
        formula_text = font_formula.render(formula, True, FORMULA_COLOR)

        screen.blit(desc_text, (left_column_x, y_offset + i * 45))
        screen.blit(formula_text, (left_column_x + 250, y_offset + i * 45))

    # ПРАВАЯ КОЛОНКА - Дополнительные формулы
    right_column_x = column_divider + 30
    right_formulas = [
        ("Сопротивление воздуха:", "Fвозд = ½ × ρ × v² × C × A"),
        ("Ускорение:", "a = Fₚₑₛ / m"),
        ("Скорость:", "v = a × t"),
        ("Путь:", "s = v × t")
    ]

    for i, (description, formula) in enumerate(right_formulas):
        desc_text = font_small.render(description, True, TEXT_COLOR)
        formula_text = font_formula.render(formula, True, FORMULA_COLOR)

        screen.blit(desc_text, (right_column_x, y_offset + i * 45))
        screen.blit(formula_text, (right_column_x + 250, y_offset + i * 45))

    y_offset += 200

    # Блок: Расчеты для данного эксперимента
    section_title = font_medium.render("РАСЧЕТЫ ДЛЯ ЭКСПЕРИМЕНТА", True, TEXT_COLOR)
    screen.blit(section_title, (panel_rect.centerx - section_title.get_width() // 2, y_offset))
    y_offset += 40

    calculations = [
        f"Сила тяжести: N = {physics_box.initial_mass:.2f} × {GRAVITY} = {physics_box.initial_mass * GRAVITY:.2f} Н",
        f"Сила трения: Fтр = {SURFACES[physics_box.current_surface]['friction']} × {physics_box.initial_mass * GRAVITY:.2f} = {physics_box.friction_force:.2f} Н",
        f"Начальное ускорение: a = {physics_box.initial_force:.2f} / {physics_box.initial_mass:.2f} = {physics_box.initial_force / physics_box.initial_mass:.2f} м/с²"
    ]

    for i, calc in enumerate(calculations):
        text = font_small.render(calc, True, TEXT_COLOR)
        screen.blit(text, (panel_rect.centerx - text.get_width() // 2, y_offset + i * 30))

    return buttons


def draw_slide3(panel_rect):
    buttons = []
    y_offset = panel_rect.y + 100

    # Блок: Результаты движения
    section_title = font_medium.render("РЕЗУЛЬТАТЫ ДВИЖЕНИЯ", True, TEXT_COLOR)
    screen.blit(section_title, (panel_rect.centerx - section_title.get_width() // 2, y_offset))
    y_offset += 50

    # Разделительная линия между колонками
    column_divider = panel_rect.x + panel_rect.width // 2
    pygame.draw.line(screen, (200, 200, 200),
                     (column_divider, y_offset),
                     (column_divider, panel_rect.bottom - 80), 2)

    # ЛЕВАЯ КОЛОНКА - Основные результаты
    left_column_x = panel_rect.x + 80
    left_results = [
        f"Максимальная скорость: {physics_box.max_velocity:.2f} м/с",
        f"Пройденный путь: {physics_box.distance_traveled:.2f} м",
        f"Время движения: {calculate_movement_time():.2f} с",
        f"Сила трения: {physics_box.friction_force:.2f} Н"
    ]

    for i, result in enumerate(left_results):
        text = font_medium.render(result, True, TEXT_COLOR)
        screen.blit(text, (left_column_x, y_offset + i * 40))

    # ПРАВАЯ КОЛОНКА - Дополнительные результаты
    right_column_x = column_divider + 30
    right_results = [
        f"Результирующая сила: {physics_box.initial_force - physics_box.friction_force:.2f} Н",
        f"Эффективность: {calculate_efficiency():.1f}%",
        f"Сопротивление воздуха: {physics_box.drag_force:.2f} Н",
        f"Коэффициент трения: {SURFACES[physics_box.current_surface]['friction']}"
    ]

    for i, result in enumerate(right_results):
        text = font_medium.render(result, True, TEXT_COLOR)
        screen.blit(text, (right_column_x, y_offset + i * 40))

    y_offset += 200

    # Блок: Анализ эффективности
    section_title = font_medium.render("АНАЛИЗ ЭФФЕКТИВНОСТИ", True, TEXT_COLOR)
    screen.blit(section_title, (panel_rect.centerx - section_title.get_width() // 2, y_offset))
    y_offset += 40

    efficiency_analysis = [
        f"Приложенная сила: {physics_box.initial_force:.1f} Н",
        f"Полезная работа: {physics_box.distance_traveled * (physics_box.initial_force - physics_box.friction_force):.1f} Дж",
        f"Затраченная работа: {physics_box.distance_traveled * physics_box.initial_force:.1f} Дж"
    ]

    for i, analysis in enumerate(efficiency_analysis):
        text = font_small.render(analysis, True, TEXT_COLOR)
        screen.blit(text, (panel_rect.centerx - text.get_width() // 2, y_offset + i * 25))

    return buttons


def draw_navigation_buttons(panel_rect):
    buttons = []

    # Кнопка "Назад"
    if current_slide > 1:
        back_rect = pygame.Rect(panel_rect.x + 30, panel_rect.bottom - 50, 120, 40)
        pygame.draw.rect(screen, (150, 150, 150), back_rect, border_radius=10)
        pygame.draw.rect(screen, (100, 100, 100), back_rect, 2, border_radius=10)
        back_text = font_medium.render("← Назад", True, TEXT_COLOR)
        screen.blit(back_text, (back_rect.centerx - back_text.get_width() // 2,
                                back_rect.centery - back_text.get_height() // 2))
        buttons.append(("back", back_rect))

    # Кнопка "Далее"
    if current_slide < total_slides:
        next_rect = pygame.Rect(panel_rect.right - 150, panel_rect.bottom - 50, 120, 40)
        pygame.draw.rect(screen, BUTTON_COLOR, next_rect, border_radius=10)
        pygame.draw.rect(screen, (50, 50, 50), next_rect, 2, border_radius=10)
        next_text = font_medium.render("Далее →", True, (255, 255, 255))
        screen.blit(next_text, (next_rect.centerx - next_text.get_width() // 2,
                                next_rect.centery - next_text.get_height() // 2))
        buttons.append(("next", next_rect))
    else:
        # На последнем слайде - кнопка "Закрыть"
        close_rect = pygame.Rect(panel_rect.right - 150, panel_rect.bottom - 50, 120, 40)
        pygame.draw.rect(screen, (200, 100, 100), close_rect, border_radius=10)
        pygame.draw.rect(screen, (150, 50, 50), close_rect, 2, border_radius=10)
        close_text = font_medium.render("Закрыть", True, (255, 255, 255))
        screen.blit(close_text, (close_rect.centerx - close_text.get_width() // 2,
                                 close_rect.centery - close_text.get_height() // 2))
        buttons.append(("close", close_rect))

    return buttons


def calculate_movement_time():
    if physics_box.max_velocity > 0:
        return physics_box.distance_traveled / (physics_box.max_velocity / 2)
    return 0


def calculate_efficiency():
    if physics_box.initial_force > 0:
        useful_work = physics_box.distance_traveled * (physics_box.initial_force - physics_box.friction_force)
        total_work = physics_box.distance_traveled * physics_box.initial_force
        if total_work > 0:
            return (useful_work / total_work) * 100
    return 0


# Создание объектов
selector = SelectionScreen()
mass_input = InputBox(50, 50, 140, 40, '5', 'Масса (кг):')
force_input = InputBox(50, 130, 140, 40, '50', 'Сила (Н):')
start_button = Button(50, 190, 140, 40, 'Запуск', start_simulation)
reset_button = Button(50, 250, 140, 40, 'Сброс', reset_simulation)
back_button = Button(50, 310, 140, 40, 'Настройки', show_selection_screen)
physics_box = PhysicsBox(100, HEIGHT - GROUND_HEIGHT - 100, 80, 80)

# Основной цикл
running = True
close_button_rect = None

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if selector.visible:
            selector.handle_event(event)
        else:
            if not physics_box.show_results:  # Обрабатываем события только если не показываются результаты
                mass_input.handle_event(event)
                force_input.handle_event(event)
                start_button.handle_event(event)
                reset_button.handle_event(event)
                back_button.handle_event(event)
            else:
                # Обработка событий для слайдов
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pos = event.pos
                    buttons = draw_fullscreen_results()

                    for button_type, button_rect in buttons:
                        if button_rect.collidepoint(pos):
                            if button_type == "next":
                                current_slide += 1
                            elif button_type == "back":
                                current_slide -= 1
                            elif button_type == "close":
                                physics_box.show_results = False
                                current_slide = 1  # Сброс на первый слайд

    # Обновление
    if not selector.visible and not physics_box.show_results:
        mass_input.update()
        force_input.update()
        physics_box.update()

    # Отрисовка
    screen.fill(BACKGROUND_COLOR)

    if selector.visible:
        selector.draw(screen)
    else:
        if physics_box.show_results:
            # Показываем слайды
            draw_fullscreen_results()
        else:
            # Обычный интерфейс симуляции
            # Рисуем поверхность с выбранным цветом
            surface_color = SURFACES[selector.selected_surface]["color"]
            pygame.draw.rect(screen, surface_color, (0, HEIGHT - GROUND_HEIGHT, WIDTH, GROUND_HEIGHT))

            # Текстура поверхности
            for i in range(0, WIDTH, 20):
                darker_color = tuple(max(0, c - 20) for c in surface_color)
                pygame.draw.line(screen, darker_color, (i, HEIGHT - GROUND_HEIGHT), (i, HEIGHT), 1)

            # Элементы интерфейса
            mass_input.draw(screen)
            force_input.draw(screen)
            start_button.draw(screen)
            reset_button.draw(screen)
            back_button.draw(screen)

            # Физический объект
            physics_box.draw(screen)

            # Информация
            title = font_large.render("Виртуальная лаборатория: Закон Ньютона", True, TEXT_COLOR)
            screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 10))

            # Текущие значения
            if physics_box.moving:
                # Рассчитываем текущее ускорение
                if physics_box.force_timer > 0:
                    applied_force = physics_box.initial_force
                else:
                    applied_force = 0

                friction_direction = -1 if physics_box.velocity >= 0 else 1
                net_force = applied_force + friction_direction * physics_box.friction_force - physics_box.drag_force
                acceleration = net_force / physics_box.initial_mass if physics_box.initial_mass > 0 else 0

                status = "УСКОРЕНИЕ" if physics_box.force_timer > 0 else "ТОРМОЖЕНИЕ"
                info_text = f"{status} | Ускорение: {acceleration:.2f} м/с² | Скорость: {physics_box.velocity:.2f} м/с | Путь: {physics_box.distance_traveled:.1f} м"
                info_surface = font_medium.render(info_text, True, TEXT_COLOR)
                screen.blit(info_surface, (WIDTH // 2 - info_surface.get_width() // 2, HEIGHT - 40))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()