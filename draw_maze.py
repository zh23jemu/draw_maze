from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import math
from collections import deque

# ========== 配置参数 ==========
CELL_SIZE = 100           # 每个格子像素大小
W, H = 50, 60             # 列数, 行数
OUTPUT_DIR = "maze_output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 字符网格（上面提供的草图，注意第一行修正：S后跟....等）
# 为了方便维护，直接复制之前的网格，但需要确保每行长度正确
GRID_STR = """
############################################################
S....#....#....#....#....#....#....#....#....#....#....#..
.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#..
.#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.#...#..
.#.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#
.#.#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.#...#
.#.#.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.###
.#.#.#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.#.
.#.#.#.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.
.#.#.#.#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.
.#.#.#.#.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.###.
.#.#.#.#.#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.#...
.#.#.#.#.#.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.#.
.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.#.
.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.###.#.###.#.###.#.
.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#...#.#...#.#...#.
.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.###.#.###.#.###.
.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#...#.#...#.#...
.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.###.#.###.#.#.
.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#...#.#...#.#.
.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.###.#.###.#.
.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#...#.#...#.
.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.###.#.###.
.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#...#.#...
.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.###.#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#...#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.###.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#...#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.###.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#...
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.###.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#...
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.###.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#...
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.###.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#...
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.
R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R#R.
#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#..
#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#..
#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.
.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#..
#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.
........#........#........#........#........#......EEEEEE
........#........#........#........#........#......EEEEEE
........#........#........#........#........#......EEEEEE
############################################################
"""

# 解析网格为二维列表
lines = [line.strip() for line in GRID_STR.strip().split('\n') if line.strip()]
grid = [list(line.ljust(W, '#'))[:W] for line in lines]  # 确保每行长度50
# 如果有行数不足60，补齐
while len(grid) < H:
    grid.append(['#'] * W)

# 定义图标映射（字符 -> (名称, 颜色, 绘制函数)）
# 为了简化，我们先定义颜色和文字，图标形状用简单几何+纹理模拟，实际可替换为预制图片
# 这里采用 Pillow 绘图基本形状，保证可运行

# 地面颜色
ROAD_COLOR = (80, 80, 90)      # 深灰沥青
LINE_COLOR = (255, 255, 255)   # 白色标线
WALL_COLOR = (50, 50, 55)      # 墙体深色
CRACK_COLOR = (30, 30, 35)

# 危险图标颜色基调
DANGER_COLORS = {
    'R': (100, 70, 60),   # 废墟 土褐
    'D': (120, 80, 70),   # 损坏房屋 砖红
    'G': (180, 200, 210), # 碎玻璃 浅蓝灰
    'W': (110, 100, 90),  # 危墙 灰褐
    'H': (200, 180, 50),  # 高压电线 黄黑
    'T': (70, 70, 90),    # 变电箱 深灰
    'B': (150, 100, 50),  # 广告牌 棕
    '#': WALL_COLOR,
    'S': (130, 100, 80),  # 起点建筑
    'E': (60, 120, 70),   # 终点广场绿色
}

def draw_crack(draw, x, y, size, color):
    """绘制地震裂缝（简单的折线）"""
    import random
    random.seed((x, y))  # 固定随机种子使裂缝一致
    points = []
    cx, cy = x + size//2, y + size//2
    for i in range(3):
        dx = random.randint(-size//3, size//3)
        dy = random.randint(-size//3, size//3)
        points.append((cx+dx, cy+dy))
    draw.line(points, fill=color, width=2)

def draw_icon(draw, cell_type, x, y, size):
    """根据格子类型绘制图标和文字标签"""
    # 先绘制背景（危险区统一用深色底，但为了真实感，保留不同颜色）
    bg_color = DANGER_COLORS.get(cell_type, ROAD_COLOR)
    draw.rectangle([x, y, x+size, y+size], fill=bg_color)
    # 添加纹理或简单图形
    if cell_type == 'R':  # 废墟：破碎石块
        for _ in range(8):
            x1 = x + random.randint(5, size-10)
            y1 = y + random.randint(5, size-10)
            r = random.randint(3, 8)
            draw.ellipse([x1-r, y1-r, x1+r, y1+r], fill=(60,50,40))
    elif cell_type == 'D':  # 损坏房屋：倾斜矩形
        draw.rectangle([x+10, y+10, x+size-10, y+size-10], outline=(80,50,40), width=3)
        draw.line([x+15, y+15, x+size-15, y+size-15], fill=(80,50,40), width=2)
    elif cell_type == 'G':  # 碎玻璃：多个三角形
        for i in range(5):
            cx = x + random.randint(10, size-10)
            cy = y + random.randint(10, size-10)
            points = [(cx, cy-5), (cx-5, cy+5), (cx+5, cy+5)]
            draw.polygon(points, fill=(200,220,230), outline=(100,120,130))
    elif cell_type == 'W':  # 危墙：红白斜纹
        draw.rectangle([x+5, y+5, x+size-5, y+size-5], fill=(150,140,130))
        for i in range(-size, size, 15):
            draw.line([x+i, y, x+i+size, y+size], fill=(200,50,50), width=4)
            draw.line([x, y+i, x+size, y+i+size], fill=(255,255,255), width=2)
    elif cell_type == 'H':  # 高压电线：电线杆+闪电
        draw.line([x+size//2, y+5, x+size//2, y+size-5], fill=(80,60,40), width=4)
        draw.polygon([(x+size//2-8, y+15), (x+size//2, y+25), (x+size//2-4, y+25),
                      (x+size//2+4, y+35), (x+size//2, y+35)], fill=(255,200,0))
    elif cell_type == 'T':  # 变电箱：矩形+警示标志
        draw.rectangle([x+15, y+20, x+size-15, y+size-20], fill=(60,60,80), outline=(0,0,0))
        draw.rectangle([x+size//2-10, y+size//2-8, x+size//2+10, y+size//2+8], fill=(200,0,0))
    elif cell_type == 'B':  # 广告牌：立牌+文字
        draw.rectangle([x+20, y+10, x+size-20, y+size-10], fill=(180,140,80))
        draw.text((x+size//2-10, y+size//2-5), "!", fill=(0,0,0), font=font_small)
    elif cell_type == '#':  # 墙体
        draw.rectangle([x, y, x+size, y+size], fill=WALL_COLOR)
        # 加砖缝
        for i in range(0, size, 20):
            draw.line([x, y+i, x+size, y+i], fill=(40,40,45), width=1)
            draw.line([x+i, y, x+i, y+size], fill=(40,40,45), width=1)
    elif cell_type == 'S':  # 起点：建筑+小人
        draw.rectangle([x+10, y+20, x+size-10, y+size-10], fill=(130,100,80))
        draw.line([x+size//2, y+5, x+size//2, y+20], fill=(0,0,0), width=3)  # 裂缝
        # 小人
        draw.ellipse([x+size//2-8, y+size-25, x+size//2+8, y+size-10], fill=(255,220,150))
        draw.ellipse([x+size//2-3, y+size-22, x+size//2+3, y+size-16], fill=(0,0,0))
    elif cell_type == 'E':  # 终点广场
        draw.rectangle([x, y, x+size, y+size], fill=(70,140,80))
        draw.rectangle([x+5, y+5, x+size-5, y+size-5], outline=(200,255,200), width=3)
    else:  # 空地 '.' 绘制街道
        draw.rectangle([x, y, x+size, y+size], fill=ROAD_COLOR)
        # 白色虚线标线（纵向）
        if (x // size) % 2 == 0:
            for yy in range(y, y+size, 20):
                draw.line([x+size//2, yy, x+size//2, yy+10], fill=LINE_COLOR, width=2)
    # 添加地震裂缝（所有不可通行区域加上）
    if cell_type in '#RDGWH TBS':
        draw_crack(draw, x, y, size, CRACK_COLOR)
    
    # 添加文字标签（小号，不盖过图标）
    if cell_type in 'RDGWH TBS':
        label = {'R':'废墟','D':'危房','G':'碎玻璃','W':'危墙','H':'高压线','T':'变电箱','B':'广告牌','#':'墙'}.get(cell_type, '')
        if label:
            draw.text((x+5, y+size-20), label, fill=(255,255,200), font=font_small, stroke_width=1, stroke_fill=(0,0,0))

# 字体（使用默认字体，大小根据格子调整）
try:
    font_large = ImageFont.truetype("arial.ttf", 24)
    font_small = ImageFont.truetype("arial.ttf", 16)
except:
    font_large = ImageFont.load_default()
    font_small = ImageFont.load_default()

# 生成主图
def create_maze(highlight_path=False, path_coords=None):
    img = Image.new('RGB', (W*CELL_SIZE, H*CELL_SIZE), color=(30,30,35))
    draw = ImageDraw.Draw(img)
    for row in range(H):
        for col in range(W):
            x = col * CELL_SIZE
            y = row * CELL_SIZE
            cell = grid[row][col]
            draw_icon(draw, cell, x, y, CELL_SIZE)
    # 绘制网格线
    for i in range(W+1):
        draw.line([i*CELL_SIZE, 0, i*CELL_SIZE, H*CELL_SIZE], fill=(200,200,200), width=1)
    for i in range(H+1):
        draw.line([0, i*CELL_SIZE, W*CELL_SIZE, i*CELL_SIZE], fill=(200,200,200), width=1)
    # 绘制图例区（右下角，不覆盖终点）
    legend_x = W * CELL_SIZE - 400
    legend_y = H * CELL_SIZE - 300
    draw.rectangle([legend_x, legend_y, legend_x+380, legend_y+280], fill=(50,50,60), outline=(255,255,255))
    draw.text((legend_x+10, legend_y+10), "图例", fill=(255,255,0), font=font_large)
    items = [('废墟','R'),('危房','D'),('碎玻璃','G'),('危墙','W'),('高压线','H'),('变电箱','T'),('广告牌','B'),('起点建筑','S'),('终点广场','E')]
    for i, (name, sym) in enumerate(items):
        yoff = legend_y + 50 + i*25
        draw.rectangle([legend_x+10, yoff-15, legend_x+40, yoff+5], fill=DANGER_COLORS.get(sym, (100,100,100)))
        draw.text((legend_x+50, yoff-10), name, fill=(255,255,255), font=font_small)
    # 如果是最短路径高亮
    if highlight_path and path_coords:
        for (r,c) in path_coords:
            x = c*CELL_SIZE
            y = r*CELL_SIZE
            draw.rectangle([x+2, y+2, x+CELL_SIZE-2, y+CELL_SIZE-2], outline=(255,0,0), width=6)
    return img

# 计算最短路径（BFS，忽略不可通行格子）
def bfs_shortest_path(start, end_region):
    """start: (r,c), end_region: 终点区域格子列表，只要到达其中任意一个即可"""
    queue = deque([start])
    visited = {start: None}
    while queue:
        r,c = queue.popleft()
        if (r,c) in end_region:
            # 重建路径
            path = []
            while (r,c) != start:
                path.append((r,c))
                r,c = visited[(r,c)]
            path.append(start)
            path.reverse()
            return path
        for dr,dc in [(1,0),(-1,0),(0,1),(0,-1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < H and 0 <= nc < W and (nr,nc) not in visited:
                cell = grid[nr][nc]
                if cell == '.' or cell == 'E' or (cell == 'S' and (nr,nc)==start):
                    visited[(nr,nc)] = (r,c)
                    queue.append((nr,nc))
    return None

# 获取终点区域所有格子
end_cells = []
for r in range(H):
    for c in range(W):
        if grid[r][c] == 'E':
            end_cells.append((r,c))
# 起点
start_cell = None
for r in range(H):
    for c in range(W):
        if grid[r][c] == 'S':
            start_cell = (r,c)
            break
    if start_cell: break

if start_cell and end_cells:
    path = bfs_shortest_path(start_cell, end_cells)
    print(f"最短路径步数: {len(path)-1 if path else '未找到'}")
    # 绘制学生版（无路径高亮）
    student_img = create_maze(highlight_path=False)
    student_img.save(os.path.join(OUTPUT_DIR, "maze_student.png"), dpi=(600,600))
    # 绘制教师版（有路径高亮）
    teacher_img = create_maze(highlight_path=True, path_coords=path)
    teacher_img.save(os.path.join(OUTPUT_DIR, "maze_teacher.png"), dpi=(600,600))
    print(f"图片已保存至 {OUTPUT_DIR} 文件夹")
else:
    print("未找到起点或终点")