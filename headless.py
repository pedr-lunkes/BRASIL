import sys
import numpy as np
import matplotlib.pyplot as plt
import time

from robot_solver import RobotSolver

# --- Configurações do Teste ---
MAX_GENERATIONS = 300   # Se passar disso, considera falha
POINTS_THRESHOLD = 95   # Se o trajeto for menor que isso, considera sucesso (chegou rápido)
MAX_TESTS = 200         # Número total de simulações a rodar

def run_simulation(sim_id, solver):
    """
    Executa uma única simulação headless usando o wrapper RobotSolver.
    Retorna um dicionário com estatísticas.
    """
    # Gera alvo válido 
    target = solver.generate_valid_target_fk()
    
    # Inicia o processo C++
    if not solver.start_simulation(target):
        print("Falha crítica ao iniciar executável C++.")
        sys.exit(1)

    max_fit_reached = -float('inf')
    gens = 0
    steps = 100 # Valor inicial alto (pior caso)
    success = False

    # Loop de leitura de dados
    while True:
        line = solver.read_line()
        if not line: 
            break # Processo morreu inesperadamente
        
        data = solver.parse_output_line(line)
        if not data: 
            continue
        
        # Monitora estatísticas enviadas pelo C++
        if data['type'] == 'STATS':
            gen = data['gen']
            fit = data['fit']
            # avg = data['avg'] # Disponível se quiser plotar média
            steps = data['steps']
            
            max_fit_reached = max(max_fit_reached, fit)
            gens = gen

            # Critério de Vitória: Trajeto curto (robô eficiente)
            if steps < POINTS_THRESHOLD:
                success = True
                break
            
            # Critério de Derrota: Estourou tempo limite
            if gen >= MAX_GENERATIONS:
                success = False
                break
    
    # Encerra o processo C++
    solver.stop_simulation()
    
    return {
        "id": sim_id,
        "generations": gens,
        "max_fitness": max_fit_reached,
        "speed": steps,
        "success": success,
        "target": target
    }

def main():
    print(f"--- Iniciando Benchmarking Headless (Modular) ---")
    print(f"Alvo de Sucesso: Trajeto < {POINTS_THRESHOLD} passos")
    print(f"Limite: {MAX_GENERATIONS} gerações")
    print(f"Bateria: {MAX_TESTS} testes")
    print("Pressione CTRL+C para parar prematuramente.\n")

    # Instancia o wrapper
    solver = RobotSolver()

    # Listas de Histórico para Plotagem
    h_gens = []    # Apenas sucessos
    h_fits = []    # Todos (máximo atingido)
    h_speeds = []  # Apenas sucessos
    h_hits = []    # Taxa acumulada (0.0 a 1.0)
    
    success_count = 0
    total_count = 0

    # --- Configuração do Matplotlib Interativo ---
    plt.ion()
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(11, 8))
    fig.canvas.manager.set_window_title('Estatísticas Evolutivas em Tempo Real')

    # Gráfico 1: Gerações (Eficiência Temporal)
    ax1.set_title("Gerações até o Sucesso")
    ax1.set_ylabel("Gerações")
    line_gens, = ax1.plot([], [], 'g-o', markersize=3, alpha=0.7)
    ax1.grid(True)

    # Gráfico 2: Fitness (Qualidade da Solução)
    ax2.set_title("Fitness Máximo Atingido")
    ax2.set_ylabel("Fitness")
    line_fits, = ax2.plot([], [], 'b-', alpha=0.5)
    ax2.grid(True)

    # Gráfico 3: Velocidade (Eficiência de Movimento)
    ax3.set_title("Tamanho do Trajeto (Passos)")
    ax3.set_ylabel("Passos")
    line_speeds, = ax3.plot([], [], 'r-o', markersize=3, alpha=0.7)
    ax3.grid(True)

    # Gráfico 4: Taxa de Sucesso (Confiabilidade)
    ax4.set_title("Taxa de Sucesso Acumulada")
    ax4.set_ylabel("Sucesso (%)")
    ax4.set_ylim(0, 105) # Fixo de 0 a 100%
    line_hits, = ax4.plot([], [], 'k-', linewidth=2)
    ax4.grid(True)

    plt.tight_layout()

    try:
        for i in range(1, MAX_TESTS + 1):
            total_count = i
            
            # --- Executa Simulação ---
            result = run_simulation(i, solver)
            
            # --- Processa Dados ---
            status = "SUCESSO" if result['success'] else "FALHA  "
            print(f"Sim {i:03d}: {status} | Gens: {result['generations']:03d} | Fit: {result['max_fitness']:.0f} | Speed: {result['speed']}")

            # Acumula dados globais
            h_fits.append(result['max_fitness'])

            if result['success']:
                success_count += 1
                h_gens.append(result['generations'])
                h_speeds.append(result['speed'])
            
            # Taxa de acerto acumulada (em %)
            hit_rate = (success_count / total_count) * 100
            h_hits.append(hit_rate)

            # --- Atualiza Gráficos (Real-time) ---
            # 1. Gerações (Apenas Sucessos)
            if h_gens:
                line_gens.set_data(range(len(h_gens)), h_gens)
                ax1.set_xlim(0, len(h_gens) + 1)
                ax1.set_ylim(0, max(h_gens) * 1.1)

            # 2. Fitness (Todos)
            line_fits.set_data(range(len(h_fits)), h_fits)
            ax2.set_xlim(0, len(h_fits) + 1)
            if h_fits:
                min_f, max_f = min(h_fits), max(h_fits)
                margin = (max_f - min_f) * 0.1 if max_f != min_f else 100
                ax2.set_ylim(min_f - margin, max_f + margin)

            # 3. Velocidade (Apenas Sucessos)
            if h_speeds:
                line_speeds.set_data(range(len(h_speeds)), h_speeds)
                ax3.set_xlim(0, len(h_speeds) + 1)
                min_s, max_s = min(h_speeds), max(h_speeds)
                margin_s = (max_s - min_s) * 0.1 if max_s != min_s else 10
                ax3.set_ylim(max(0, min_s - margin_s), max_s + margin_s)

            # 4. Taxa de Sucesso (Todos)
            line_hits.set_data(range(len(h_hits)), h_hits)
            ax4.set_xlim(0, len(h_hits) + 1)

            # Renderiza
            fig.canvas.flush_events()

    except KeyboardInterrupt:
        print("\n--- Interrompido pelo Usuário ---")
    
    # --- Relatório Final ---
    print("\n========= RESUMO ESTATÍSTICO =========")
    print(f"Total Simulações: {total_count}")
    print(f"Sucessos: {success_count} ({h_hits[-1]:.2f}%)" if h_hits else "Sucessos: 0")
    
    if h_gens:
        print(f"\n[Eficiência Temporal - Gerações]")
        print(f"  Média:   {np.mean(h_gens):.2f}")
        print(f"  Mediana: {np.median(h_gens):.2f}")
        print(f"  Melhor:  {min(h_gens)}")
        print(f"  Pior:    {max(h_gens)}")
        
        print(f"\n[Eficiência Motora - Passos]")
        print(f"  Média:   {np.mean(h_speeds):.2f}")
        print(f"  Melhor:  {min(h_speeds)}")
    
    print("\nGráfico mantido aberto. Feche a janela para sair.")
    plt.ioff()
    plt.show()

if __name__ == "__main__":
    main()