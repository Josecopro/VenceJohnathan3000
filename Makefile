CXX := g++
CXXFLAGS := -std=c++17 -Iinclude -Isrc -O2 -Wall -Wextra
CXXFLAGS_SHARED := -std=c++17 -Iinclude -Isrc -O2 -Wall -Wextra -fPIC
BINDIR := bin
SRCDIR := src
OBJDIR := build
LIBDIR := lib

# Encuentra todos los archivos .cpp en src/
SRC := $(wildcard $(SRCDIR)/*.cpp)
# Excluye BoopGameMain.cpp de la librería core
CORE_SRC := $(filter-out $(SRCDIR)/BoopGameMain.cpp,$(SRC))
# Objetos de la librería core
CORE_OBJ := $(patsubst $(SRCDIR)/%.cpp,$(OBJDIR)/%.o,$(CORE_SRC))
# Objetos de la librería compartida (con -fPIC)
CORE_OBJ_SHARED := $(patsubst $(SRCDIR)/%.cpp,$(OBJDIR)/%-shared.o,$(CORE_SRC))
# Todos los objetos
OBJ := $(patsubst $(SRCDIR)/%.cpp,$(OBJDIR)/%.o,$(SRC))

# Target por defecto
all: dirs boop_game agent_demo libboop

# Crea los directorios necesarios
dirs:
	mkdir -p $(BINDIR) $(OBJDIR) $(LIBDIR)

# Compila los archivos objeto
$(OBJDIR)/%.o: $(SRCDIR)/%.cpp | dirs
	$(CXX) $(CXXFLAGS) -c $< -o $@

# Compila los archivos objeto para librería compartida
$(OBJDIR)/%-shared.o: $(SRCDIR)/%.cpp | dirs
	$(CXX) $(CXXFLAGS_SHARED) -c $< -o $@

# Compila el ejecutable del juego principal
boop_game: $(OBJ) | dirs
	$(CXX) $(CXXFLAGS) $(OBJ) -o $(BINDIR)/boop_game

# Compila el ejecutable del agent_demo
agent_demo: $(CORE_OBJ) agent_demo.cpp | dirs
	$(CXX) $(CXXFLAGS) agent_demo.cpp $(CORE_OBJ) -o $(BINDIR)/agent_demo

# Compila la librería compartida para Python
libboop: $(CORE_OBJ_SHARED) | dirs
	$(CXX) -shared $(CORE_OBJ_SHARED) -o $(LIBDIR)/libboop.so

# Limpia archivos generados
clean:
	rm -rf $(OBJDIR) $(BINDIR) $(LIBDIR)

.PHONY: all dirs clean boop_game agent_demo libboop
