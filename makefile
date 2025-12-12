# ==========================================
# CONFIGURAÇÕES DE DIRETÓRIO
# ==========================================
SRC_DIR = AlgoritmoEvolutivo

# ==========================================
# DETECÇÃO DO SISTEMA OPERACIONAL
# ==========================================
ifeq ($(OS),Windows_NT)
    # Configurações para Windows
    EXT = .exe
    # Caminho do executável final DENTRO da pasta
    TARGET_INTERNAL = $(SRC_DIR)\main$(EXT)
    # Caminho do executável na raiz (cópia para execução)
    TARGET_ROOT = main$(EXT)
    
    # Comandos de limpeza
    CLEAN_CMD = if exist $(SRC_DIR)\*.o del /Q $(SRC_DIR)\*.o && if exist $(TARGET_INTERNAL) del /Q $(TARGET_INTERNAL) && if exist $(TARGET_ROOT) del /Q $(TARGET_ROOT)
    
    # Comando de cópia (Windows)
    COPY_CMD = copy /Y $(TARGET_INTERNAL) $(TARGET_ROOT)
    
    PYTHON_CMD = python
else
    # Configurações para Linux / Mac
    EXT = 
    TARGET_INTERNAL = $(SRC_DIR)/main
    TARGET_ROOT = main
    
    # Comandos de limpeza
    CLEAN_CMD = rm -f $(SRC_DIR)/*.o $(TARGET_INTERNAL) $(TARGET_ROOT)
    
    # Comando de cópia (Linux/Mac)
    COPY_CMD = cp $(TARGET_INTERNAL) $(TARGET_ROOT)
    
    PYTHON_CMD = python3
endif

# ==========================================
# CONFIGURAÇÕES DE COMPILAÇÃO
# ==========================================
CXX = g++
CXXFLAGS = -std=c++11

# Lista de objetos (agora usando a variável SRC_DIR para facilitar)
OBJS = $(SRC_DIR)/Config.o $(SRC_DIR)/Evolution.o $(SRC_DIR)/Robot.o $(SRC_DIR)/Utils.o $(SRC_DIR)/main.o

# ==========================================
# REGRAS (TARGETS)
# ==========================================

# Regra padrão: Compila, Copia para raiz e Limpa objetos intermediários
all: compile clean_objs

# Linkagem final: Gera o executável dentro da pasta e copia para a raiz
compile: $(OBJS)
	$(CXX) -o $(TARGET_INTERNAL) $(OBJS)
	@echo [INFO] Compilacao interna concluida: $(TARGET_INTERNAL)
	@$(COPY_CMD)
	@echo [INFO] Executavel copiado para raiz: $(TARGET_ROOT)

# Compilação dos objetos (.cpp -> .o)
$(SRC_DIR)/%.o: $(SRC_DIR)/%.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

# Limpeza Total (Objetos + Executáveis da pasta e da raiz)
clean:
	$(CLEAN_CMD)
	@echo [INFO] Limpeza completa realizada.

# Limpeza apenas dos objetos intermediários (mantém executáveis)
clean_objs:
ifeq ($(OS),Windows_NT)
	if exist $(SRC_DIR)\*.o del /Q $(SRC_DIR)\*.o
else
	rm -f $(SRC_DIR)/*.o
endif

# Rodar a simulação
run:
	$(PYTHON_CMD) simulation.py