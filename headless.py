import subprocess
import sys
import random
import math
import time
import numpy as np
import matplotlib.pyplot as plt
import signal

# --- Configurações ---
LINK_1 = 10.0
LINK_2 = 10.0
MAX_GENERATIONS = 300   # Se passar disso, considera falha
POINTS_THRESHOLD = 99
EXECUTABLE_PATH = "./main" if sys.platform != "win32" else "main.exe"

MAX_TESTS = 200

# --- Geração de Alvo (Matematicamente Válido) ---
def generate_valid_target_fk():
    """ 
    Gera coordenadas (x,y,z) garantidamente alcançáveis 
    simulando a postura do robô.
    """
    angle_base = random.uniform(-math.pi, math.pi)
    angle_shoulder = random.uniform(0, math.pi/2)     
    angle_elbow = random.uniform(0, math.pi)  

    angle_abs = angle_shoulder - angle_elbow

    r1 = LINK_1 * math.cos(angle_shoulder)
    z1 = LINK_1 * math.sin(angle_shoulder)
    
    r2 = LINK_2 * math.cos(angle_abs)
    z2 = LINK_2 * math.sin(angle_abs)
    
    r_total = r1 + r2
    z_total = z1 + z2

    x = r_total * math.cos(angle_base)
    y = r_total * math.sin(angle_base)
    
    return x, y, z_total

# --- Função de Simulação Única ---
def run_simulation(sim_id):
    tx, ty, tz = generate_valid_target_fk()
    
    try:
        process = subprocess.Popen(
            [EXECUTABLE_PATH, str(tx), str(ty), str(tz)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
    except FileNotFoundError:
        print("ERRO: Executável 'main' não encontrado. Compile o C++ primeiro!")
        sys.exit(1)

    max_fit_reached = -float('inf')
    generations_used = 0
    trajeto = 100
    success = False

    # Lê a saída linha por linha
    while True:
        line = process.stdout.readline()
        if not line:
            break
        
        line = line.strip()
        
        # Procura pela linha de estatísticas: STATS <gen> <melhor> <media> <tamanho>
        if line.startswith("STATS"):
            parts = line.split()
            if len(parts) >= 5:
                gen = int(parts[1])
                fit = float(parts[2])
                
                # O tamanho do trajeto está no índice 4
                trajeto = int(parts[4])
                
                max_fit_reached = max(max_fit_reached, fit)
                generations_used = gen

                # Critério de Vitória (Trajeto pequeno indica que chegou rápido/perto)
                if trajeto < POINTS_THRESHOLD:
                    success = True
                    break
                
                # Critério de Parada (Demorou demais)
                if gen >= MAX_GENERATIONS:
                    success = False
                    break
    
    process.terminate()
    try:
        process.wait(timeout=0.5)
    except subprocess.TimeoutExpired:
        process.kill()

    return {
        "id": sim_id,
        "generations": generations_used,
        "max_fitness": max_fit_reached,
        "speed": trajeto,
        "success": success,
        "target": (tx, ty, tz)
    }

# --- Main com Plotagem em Tempo Real ---
def main():
    print(f"--- Iniciando Benchmarking Headless ---")
    print(f"Alvo de Sucesso: Trajeto < {POINTS_THRESHOLD}")
    print(f"Limite de Gerações: {MAX_GENERATIONS}")

    # Dados acumulados
    history_gens = []
    history_fits = []
    history_speeds = []
    history_hit = []
    success_count = 0
    total_count = 0

    # Configuração do Matplotlib Interativo
    plt.ion()
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(10, 8))
    fig.canvas.manager.set_window_title('Estatísticas da Simulação Evolutiva')
    
    # Layout dos gráficos
    ax1.set_title("Gerações até o Sucesso")
    ax1.set_ylabel("Gerações")
    ax1.set_xlabel("Simulação ID")
    line_gens, = ax1.plot([], [], 'g-o', markersize=4, label='Gerações')
    ax1.grid(True)

    ax2.set_title("Fitness Máximo Atingido")
    ax2.set_ylabel("Fitness")
    ax2.set_xlabel("Simulação ID")
    line_fits, = ax2.plot([], [], 'b-', alpha=0.6, label='Max Fitness')
    # Linha de referência do threshold
    ax2.legend()
    ax2.grid(True)

    ax3.set_title("Número de passos utilizados")
    ax3.set_ylabel("Velocidade")
    ax3.set_xlabel("Simulação ID")
    line_speeds, = ax3.plot([], [], 'b-', alpha=0.6, label='Speed')
    ax3.legend()
    ax3.grid(True)

    ax4.set_title("Taxa de acerto")
    ax4.set_ylabel("Acerto (%)")
    ax4.set_xlabel("Simulação ID")
    line_hit, = ax4.plot([], [], 'b-', alpha=0.6, label='Acerto (%)')
    ax4.legend()
    ax4.grid(False)

    plt.tight_layout()

    try:
        while True:
            total_count += 1
            
            # Roda Simulação
            result = run_simulation(total_count)
            
            # Processa Resultados
            status = "SUCESSO" if result['success'] else "FALHA  "
            print(f"Sim {total_count:03d}: {status} | Gens: {result['generations']:03d} | Fit: {result['max_fitness']:.1f}")
            
            if result['success']:
                success_count += 1
                history_gens.append(result['generations'])
                history_fits.append(result['max_fitness'])
                history_speeds.append(result['speed'])

            history_hit.append(success_count/total_count)

            # Atualiza Gráficos a cada simulação
            line_gens.set_data(range(1, len(history_gens) + 1), history_gens)
            line_fits.set_data(range(1, len(history_fits) + 1), history_fits)
            line_speeds.set_data(range(1, len(history_speeds) + 1), history_speeds)
            line_hit.set_data(range(1, len(history_hit) + 1), history_hit)

            # Ajuste dinâmico dos eixos
            if history_gens:
                ax1.set_xlim(0, len(history_gens) + 1)
                ax1.set_ylim(0, max(history_gens) * 1.1)
            
            ax2.set_xlim(0, len(history_fits))
            ax3.set_xlim(0, len(history_speeds))

            ax4.set_xlim(0, len(history_hit))
            ax4.set_ylim(0, 1)

            if history_fits:
                min_f = min(history_fits)
                max_f = max(history_fits)
                # Expande margem para ver outliers negativos
                margin = (max_f - min_f) * 0.1 if max_f != min_f else 100
                ax2.set_ylim(min_f - margin, max_f + margin)

            if history_speeds:
                ax3.set_xlim(0, len(history_speeds) + 1)
                min_s = min(history_speeds)
                max_s = max(history_speeds)
                margin_s = (max_s - min_s) * 0.1 if max_s != min_s else 10
                # Ajusta o Y para caber os dados de velocidade
                ax3.set_ylim(max(0, min_s - margin_s), max_s + margin_s)

            # Redesenha e processa eventos da UI
            fig.canvas.draw()
            fig.canvas.flush_events()

            if(total_count == MAX_TESTS): 
                print(f"\n\n--- Simulação de {MAX_TESTS} testes finalizada ---")
                break
                


    except KeyboardInterrupt:
        print("\n\n--- Simulação Interrompida pelo Usuário ---")
    
    # Resumo Final
    print("\n========= RESUMO FINAL =========")
    print(f"Total Simulações: {total_count}")
    print(f"Sucessos: {success_count} ({(success_count/total_count)*100:.2f}%)" if total_count > 0 else "Sucessos: 0")
    
    if history_gens:
        print(f"Média de Gerações (Sucessos): {np.mean(history_gens):.2f}")
        print(f"Mediana de Gerações: {np.median(history_gens):.2f}")
        print(f"Melhor caso: {min(history_gens)} gerações")
        print(f"Pior caso (com sucesso): {max(history_gens)} gerações")
    
    print("Mantenha o gráfico aberto para análise...")
    plt.ioff() # Desliga modo interativo
    plt.show() # Mantém janela aberta

if __name__ == "__main__":
    main()