import sys
import math

class ObjWriter:
    def __init__(self, filename, object_name="Object"):
        self.filename = filename
        self.object_name = object_name
        self.vertices = []
        self.faces = []  
        self.lines = []  

    def add_vertex(self, x, y, z):
        self.vertices.append((x, y, z))
        return len(self.vertices)

    def add_face(self, indices):
        self.faces.append(indices)

    def add_line(self, indices):
        self.lines.append(indices)

    def save(self):
        try:
            with open(self.filename, 'w') as f:
                f.write(f"# Sozdano skriptom\n")
                f.write(f"o {self.object_name}\n")
                
                for v in self.vertices:
                    f.write(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
                
                if self.lines:
                    f.write(f"g {self.object_name}_Linii\n")
                    for line in self.lines:
                        indices_str = " ".join(str(idx) for idx in line)
                        f.write(f"l {indices_str}\n")

                if self.faces:
                    f.write(f"g {self.object_name}_Poverhnost\n")
                    for face in self.faces:
                        indices_str = " ".join(str(idx) for idx in face)
                        f.write(f"f {indices_str}\n")
            
            print(f"Файл сохранен: {self.filename}")
            return True
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
            return False

class Mesh11:
    def __init__(self):
        self.vertices = []
        self.edges = []
        self.faces_indices = []

class Hexahedron(Mesh11):
    def __init__(self):
        super().__init__()
        for x in [-1, 1]:
            for y in [-1, 1]:
                for z in [-1, 1]:
                    self.vertices.append([x, y, z])
        
        self.faces_indices = [
            [0, 2, 6, 4],
            [1, 5, 7, 3],
            [0, 4, 5, 1],
            [2, 3, 7, 6],
            [0, 1, 3, 2],
            [4, 6, 7, 5]
        ]

class Dodecahedron(Mesh11):
    def __init__(self):
        super().__init__()
        phi = (1 + math.sqrt(5)) / 2
        inv_phi = 1 / phi
        
        verts = []
        for x in [-1, 1]:
            for y in [-1, 1]:
                for z in [-1, 1]:
                    verts.append([x, y, z])
        for i in [-1, 1]:
            for j in [-1, 1]:
                verts.append([0, i*inv_phi, j*phi])
        for i in [-1, 1]:
            for j in [-1, 1]:
                verts.append([i*inv_phi, j*phi, 0])
        for i in [-1, 1]:
            for j in [-1, 1]:
                verts.append([i*phi, 0, j*inv_phi])
        
        self.vertices = verts
        
        edge_len = 2.0 / phi
        epsilon = 0.1
        count = len(self.vertices)
        for i in range(count):
            for j in range(i + 1, count):
                v1 = self.vertices[i]
                v2 = self.vertices[j]
                dist = math.sqrt((v1[0]-v2[0])**2 + (v1[1]-v2[1])**2 + (v1[2]-v2[2])**2)
                if abs(dist - edge_len) < epsilon:
                    self.edges.append((i, j))

def run_lab11():
    print("\n--- Лабораторная 11 ---")
    objects = [("kub", Hexahedron()), ("dodekaedr", Dodecahedron())]
    
    for name, mesh in objects:
        writer = ObjWriter(f"lab11_{name}.obj", name)
        
        for v in mesh.vertices:
            writer.add_vertex(v[0], v[1], v[2])
            
        if mesh.faces_indices:
            for face in mesh.faces_indices:
                writer.add_face([idx + 1 for idx in face])
        else:
            for edge in mesh.edges:
                writer.add_line([edge[0] + 1, edge[1] + 1])
        writer.save()

class Lab12Logic:
    @staticmethod
    def bernstein(n, i, t):
        if i < 0 or i > n: return 0.0
        return math.comb(n, i) * (t ** i) * ((1 - t) ** (n - i))

    @staticmethod
    def evaluate_bezier_curve(points, t):
        n = len(points) - 1
        x, y = 0.0, 0.0
        for i in range(n + 1):
            b = Lab12Logic.bernstein(n, i, t)
            x += b * points[i][0]
            y += b * points[i][1]
        return (x, y, 0.0)

    @staticmethod
    def bezier_surface_point(grid, u, v):
        n = len(grid) - 1
        m = len(grid[0]) - 1
        x, y, z = 0.0, 0.0, 0.0
        for i in range(n + 1):
            for j in range(m + 1):
                bu = Lab12Logic.bernstein(n, i, u)
                bv = Lab12Logic.bernstein(m, j, v)
                weight = bu * bv
                x += weight * grid[i][j][0]
                y += weight * grid[i][j][1]
                z += weight * grid[i][j][2]
        return (x, y, z)

def run_lab12():
    print("\n--- Лабораторная 12 ---")
    print("1. Кривая Безье")
    print("2. Поверхность Безье")
    choice = input("Выбор: ")

    if choice == '1':
        writer = ObjWriter("lab12_krivaya.obj", "KrivayaBezye")
        points = [(0,0), (2,5), (5,-2), (8,3)]
        steps = 50
        prev_idx = None
        for i in range(steps + 1):
            t = i / steps
            pt = Lab12Logic.evaluate_bezier_curve(points, t)
            idx = writer.add_vertex(pt[0], pt[1], pt[2])
            if prev_idx: writer.add_line([prev_idx, idx])
            prev_idx = idx
        writer.save()
        
    elif choice == '2':
        writer = ObjWriter("lab12_poverhnost.obj", "PoverhnostBezye")
        grid = [
            [(0, 0, 0), (1, 0, 1), (2, 0, 1), (3, 0, 0)],
            [(0, 1, 0), (1, 1, 3), (2, 1, 3), (3, 1, 0)],
            [(0, 2, 0), (1, 2, 3), (2, 2, 3), (3, 2, 0)],
            [(0, 3, 0), (1, 3, 1), (2, 3, 1), (3, 3, 0)]
        ]
        u_steps, v_steps = 20, 20
        grid_indices = []
        for i in range(u_steps + 1):
            row = []
            u = i / u_steps
            for j in range(v_steps + 1):
                v = j / v_steps
                pt = Lab12Logic.bezier_surface_point(grid, u, v)
                row.append(writer.add_vertex(pt[0], pt[1], pt[2]))
            grid_indices.append(row)
            
        for i in range(u_steps):
            for j in range(v_steps):
                p1, p2 = grid_indices[i][j], grid_indices[i][j+1]
                p3, p4 = grid_indices[i+1][j+1], grid_indices[i+1][j]
                writer.add_face([p1, p2, p3, p4])
        writer.save()

class Lab14Logic:
    @staticmethod
    def surface_function(x, z):
        try:
            exp_part = math.exp(2 * (5 * x - 3 * math.pi / 2))
            z_norm = z * 0.5
            z3_part = 10 * (z_norm ** 3) * (math.sin(x) ** 2)
            result = (exp_part + z3_part) * 0.01
            return max(-10, min(10, result))
        except:
            return 0

def run_lab14():
    print("\n--- Лабораторная 14 ---")
    print("Генерация комбинированного OBJ файла...")
    
    params = {
        'x_min': 0, 'x_max': 0.7,
        'z_min': -0.5, 'z_max': 0.5,
        'num_planes': 30,
        'width_points': 50,
        'line_offset_y': 0.2
    }
    
    writer = ObjWriter("lab14_kombinirovanniy.obj", "Gorizont")
    
    dz = (params['z_max'] - params['z_min']) / (params['num_planes'] - 1)
    dx = (params['x_max'] - params['x_min']) / (params['width_points'] - 1)
    
    mesh_indices = []
    
    for i in range(params['num_planes']):
        z = params['z_min'] + i * dz
        row_indices = []
        for j in range(params['width_points']):
            x = params['x_min'] + j * dx
            y = Lab14Logic.surface_function(x, z)
            idx = writer.add_vertex(x, y, z)
            row_indices.append(idx)
        mesh_indices.append(row_indices)
        
    for i in range(params['num_planes'] - 1):
        for j in range(params['width_points'] - 1):
            p1 = mesh_indices[i][j]
            p2 = mesh_indices[i][j+1]
            p3 = mesh_indices[i+1][j+1]
            p4 = mesh_indices[i+1][j]
            writer.add_face([p1, p2, p3, p4])
            
    offset = params['line_offset_y']
    
    for i in range(params['num_planes']):
        z = params['z_min'] + i * dz
        prev_idx = None
        for j in range(params['width_points']):
            x = params['x_min'] + j * dx
            y = Lab14Logic.surface_function(x, z)
            
            idx = writer.add_vertex(x, y + offset, z)
            
            if prev_idx is not None:
                writer.add_line([prev_idx, idx])
            
            prev_idx = idx

    writer.save()

def main():
    while True:
        print("\n=== ГЕНЕРАТОР 3D ОБЪЕКТОВ ===")
        print("1. Лаб 11: Куб и Додекаэдр")
        print("2. Лаб 12: Кривые и поверхности")
        print("3. Лаб 14: Поверхность и линии горизонта")
        print("0. Выход")
        
        choice = input("Ваш выбор: ").strip()
        
        if choice == '1':
            run_lab11()
        elif choice == '2':
            run_lab12()
        elif choice == '3':
            run_lab14()
        elif choice == '0':
            print("Выход.")
            break
        else:
            print("Неверная команда.")

if __name__ == "__main__":
    main()