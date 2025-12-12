import subprocess
import sys
import random
import math
import numpy as np

# --- Configurações Físicas Padrão ---
LINK_1 = 10.0
LINK_2 = 10.0
EXECUTABLE_PATH = "./main" if sys.platform != "win32" else "main.exe"

class RobotSolver:
    def __init__(self, exe_path=EXECUTABLE_PATH):
        self.exe_path = exe_path
        self.process = None
    
    @staticmethod
    def generate_valid_target_fk():
        """ 
        Gera coordenadas (x,y,z) garantidamente alcançáveis.
        Usa Rejection Sampling para garantir Z > 0.
        """
        z_max = LINK_1 + LINK_2
        while True:
            # Sorteia ângulos (Limites físicos)
            angle_base = random.uniform(-math.pi, math.pi)
            angle_shoulder = random.uniform(0, math.pi/2)     
            angle_elbow = random.uniform(0, math.pi)

            # Lógica FK (Idêntica ao C++)
            angle_abs = angle_shoulder - angle_elbow
            
            z1 = LINK_1 * math.sin(angle_shoulder)
            z2 = LINK_2 * math.sin(angle_abs)
            z_total = z1 + z2

            # Aceita apenas se estiver acima do chão (+ margem)
            if z_total > 0.1:
                r1 = LINK_1 * math.cos(angle_shoulder)
                r2 = LINK_2 * math.cos(angle_abs)
                r_total = r1 + r2

                x = r_total * math.cos(angle_base)
                y = r_total * math.sin(angle_base)
                return (x, y, z_total)

    @staticmethod
    def calculate_ik(target_x, target_y, target_z):
        """ 
        Calcula Inverse Kinematics para visualização (fantasmas/robô).
        Retorna (base, shoulder, elbow) em radianos.
        """
        theta_base = math.atan2(target_y, target_x)
        r_ground = math.sqrt(target_x**2 + target_y**2)
        dist_sq = r_ground**2 + target_z**2
        dist = math.sqrt(dist_sq)
        
        # Clamp distância máxima
        if dist > (LINK_1 + LINK_2 - 0.001): 
            dist = LINK_1 + LINK_2 - 0.001
            dist_sq = dist**2
            
        try:
            alpha = math.atan2(target_z, r_ground)
            
            # Lei dos Cossenos
            cos_sh = (LINK_1**2 + dist_sq - LINK_2**2) / (2 * LINK_1 * dist)
            cos_sh = max(min(cos_sh, 1.0), -1.0)
            theta_sh = alpha + math.acos(cos_sh)
            
            cos_el = (LINK_1**2 + LINK_2**2 - dist_sq) / (2 * LINK_1 * LINK_2)
            cos_el = max(min(cos_el, 1.0), -1.0)
            theta_el = math.acos(cos_el) - math.pi 
            
            return theta_base, theta_sh, theta_el
        except ValueError:
            return 0, 0, 0

    def start_simulation(self, target_pos):
        """ Inicia o subprocesso C++ com o alvo especificado """
        self.stop_simulation() # Garante limpeza anterior
        
        tx, ty, tz = target_pos
        try:
            self.process = subprocess.Popen(
                [self.exe_path, str(tx), str(ty), str(tz)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            return True
        except FileNotFoundError:
            print(f"ERRO: Executável '{self.exe_path}' não encontrado.")
            return False

    def stop_simulation(self):
        """ Mata o subprocesso se estiver rodando """
        if self.process:
            if self.process.poll() is None:
                self.process.terminate()
                try:
                    self.process.wait(timeout=0.2)
                except subprocess.TimeoutExpired:
                    self.process.kill()
            self.process = None

    def read_line(self):
        """ Lê uma linha bruta da saída do C++ """
        if self.process and self.process.stdout:
            return self.process.stdout.readline()
        return None

    def parse_output_line(self, line):
        """ 
        Interpreta a linha e retorna um dicionário estruturado.
        Tipos de retorno:
        - {'type': 'OBSTACLE', 'data': (x, y, z, r)}
        - {'type': 'STATS', 'gen': int, 'fit': float, 'avg': float, 'steps': int}
        - {'type': 'START_PATH'}
        - {'type': 'END_PATH'}
        - {'type': 'POINT', 'data': (x, y, z)}
        - None (linha vazia ou inválida)
        """
        if not line: return None
        line = line.strip()
        
        if line.startswith("OBSTACLE"):
            parts = line.split()
            if len(parts) == 5:
                return {
                    'type': 'OBSTACLE', 
                    'data': (float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4]))
                }
        
        elif line.startswith("STATS"):
            parts = line.split()
            if len(parts) == 5:
                return {
                    'type': 'STATS',
                    'gen': int(parts[1]),
                    'fit': float(parts[2]),
                    'avg': float(parts[3]),
                    'steps': int(parts[4])
                }
        
        elif line == "START_PATH":
            return {'type': 'START_PATH'}
            
        elif line == "END_PATH":
            return {'type': 'END_PATH'}
            
        else:
            # Tenta ler coordenada (X Y Z)
            try:
                parts = line.split()
                if len(parts) == 3:
                    return {
                        'type': 'POINT',
                        'data': (float(parts[0]), float(parts[1]), float(parts[2]))
                    }
            except ValueError:
                pass
        
        return None